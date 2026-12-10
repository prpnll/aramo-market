# Alert Guard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A server job that sets each mesos.watch alert's price limit from post-patch sales and pauses an alert once Ryan holds more than 2 days of that market's sales, proven on the 10-Sai history and running watch-only first.

**Architecture:**
- **What runs where.** `server/ops/guard.py` runs every 5 minutes as a systemd oneshot. It holds no pricing or matching logic of its own: it reads its inputs, calls two pure modules (`guard_price.py` for the numbers, `guard_hold.py` for matching holdings), writes `ops/state/guard.json`, and in live mode edits `max_price` on mesos.watch.
- **Watch mode leaves the switch alone.** `switch.py` obeys `guard.json` only when `ops/state/guard_mode` says `live`; in watch mode it behaves exactly as today.
- **Showing the result.** `sync.py` passes the guard's limit, reason and mode to the site, and a small Worker patch (v46) shows them on the Alerts tab.

**Tech Stack:** Python 3 stdlib (sqlite3, json, unittest), systemd, Cloudflare Worker patch scripts (`site/patch_vNN.py` pattern).

**Spec:** `docs/superpowers/specs/2026-12-10-alert-guard-design.md`

## Global Constraints

- **Code style:** Python 3 stdlib only, the same style as `server/ops/*.py`. Network calls go only through `common.mw()` (mesos.watch) and `common.site()`.
- **Read-only inputs:** `market.db` is opened read-only (`file:...?mode=ro`). The guard never writes `ledger.csv`.
- **Pre-patch data:** only `sold_at > common.PATCH_TS` counts, except in `--replay`.
- **Constants (exact):**
  - fee factor 0.97
  - margin = max(10% of median, 20,000)
  - evidence floor 5 comparable sales in 7 days
  - pause at 2.0 days of stock
  - limit cut up to 25% linear in days/2
  - round down to 1,000
  - hold if limit < 50% of ceiling
  - outlier: > 5× or < 1/5 of the median of the other sales
- **Edits:** only when the change is ≥ 3% and ≥ 30 min have passed since the last edit to that alert, at most 20 edits a run, and only `PATCH /v1/alerts/{id}` with `{"max_price": n}`. The guard never calls enable, disable, create or delete.
- **Limits:** a limit never goes above the alert's ceiling.
- **Mode:** `ops/state/guard_mode` is `watch` or `live`; missing means `watch`. Deploy writes `watch`.
- **Hold reasons (exact copy):**
  - `UNKNOWN: {n} comparable post-patch sales (< 5)`
  - `holding {held} unsold, market sells ~{rate:.1f}/day: paused until stock is under 2 days`
  - `market fell below half the original limit`
  - `guard not reporting`
- **Secrets:** none in the repo or logs. No real money involved.

## Review Focus

1. **An alert whose item has no name in alerts_live or labels.json** must be held with an UNKNOWN reason, never matched to every ledger row. Pinned in Task 2 (`test_no_alert_name_matches_only_by_id`).
2. **Just after the patch the window is shorter than a day,** so 5 sales in an hour would read as 120/day. The rate window must be at least 1 day. Pinned in Task 1 (`test_rate_window_at_least_one_day`).
3. **A guard.json written in watch mode must never be obeyed** if the mode file later flips to live before the next guard run. The switch only obeys a guard.json whose own `mode` is `live`. Pinned in Task 5 (`test_live_mode_ignores_watch_written_guard_json`).
4. **A mesos.watch PATCH that fails** (non-200, or `ok` false) must not be logged as an edit, and must not move the 30-minute clock. Pinned in Task 3 (`test_failed_patch_not_logged`).
5. **Rollback after Ryan changed a limit by hand** must restore the guard's "old" value only for alerts whose live limit still equals the guard's last edit. Pinned in Task 3 (`test_rollback_skips_alerts_changed_since`).

---

### Task 1: Pricing rules (`guard_price.py`)

**Files:**
- Create: `server/ops/guard_price.py`
- Test: `server/ops/test_guard_price.py`

**Interfaces:**
- Produces:
  - **Sale dict:** `{"t": int, "price": int, "qty": int, "stats": dict, "slots": int|None, "owner": str}`.
  - `matches(stats: dict, slots: int|None, rules: dict|None) -> bool`. Rules look like `{"watk": {"min": 67}, "slots": {"min": 7, "max": 7}}`. `slots` checks the column if `stats` lacks it. A rule key the copy doesn't have means no match.
  - `comparable(sales: list[dict], rules: dict|None) -> list[dict]`. Keeps the sales that match, then drops outliers.
  - `decide(sales: list[dict], held: int, ceiling: int, now: int, start: int) -> dict`. `sales` are already comparable and inside `[start, now]`. It returns `{"cap": int|None, "hold": str|None, "n7": int, "rate": float, "median": int|None, "held": int, "days": float|None, "ceiling": int}`, with `hold` None exactly when `cap` is an int.
  - Constants `FEE=0.97, MIN_SALES=5, PAUSE_DAYS=2.0, MAX_CUT=0.25, MARGIN_PCT=0.10, MARGIN_MIN=20000, FALL=0.5, STEP=1000`.
- **Rate:** units per day, where units = sum of `qty` (default 1) and days = `max(1.0, (now - start) / 86400)`.

- [ ] **Step 1: Write the failing tests** in `server/ops/test_guard_price.py`, using unittest and a helper `S(price, t=..., qty=1, stats=None)`:

```python
def test_base_limit(self):            # 5 sales at 300,000 over 7 days, nothing held, ceiling 400,000
    d = decide([S(300000)]*5, 0, 400000, NOW, NOW-7*86400)
    self.assertEqual(d["cap"], 261000); self.assertIsNone(d["hold"])
def test_cut_as_stock_grows(self):    # 7 sales in 7 days = 1.0/day; held 1 -> days 1.0 -> 261000*(1-0.125)=228375 -> 228000
    d = decide([S(300000)]*7, 1, 400000, NOW, NOW-7*86400)
    self.assertEqual(d["cap"], 228000)
def test_pause_at_two_days(self):
    d = decide([S(300000)]*7, 2, 400000, NOW, NOW-7*86400)
    self.assertIsNone(d["cap"]); self.assertEqual(d["hold"], "holding 2 unsold, market sells ~1.0/day: paused until stock is under 2 days")
def test_evidence_floor(self):
    self.assertEqual(decide([S(300000)]*4, 0, 400000, NOW, NOW-7*86400)["hold"], "UNKNOWN: 4 comparable post-patch sales (< 5)")
def test_ceiling_clamp(self):
    self.assertEqual(decide([S(300000)]*5, 0, 200000, NOW, NOW-7*86400)["cap"], 200000)
def test_half_ceiling_hold(self):
    self.assertEqual(decide([S(300000)]*5, 0, 600000, NOW, NOW-7*86400)["hold"], "market fell below half the original limit")
def test_margin_floor_20k(self):      # median 100,000 -> 97,000 - 20,000 = 77,000 (ceiling 150,000 keeps it above half)
    self.assertEqual(decide([S(100000)]*5, 0, 150000, NOW, NOW-7*86400)["cap"], 77000)
def test_rate_window_at_least_one_day(self):   # 5 sales in the last hour -> rate 5.0/day, not 120
    self.assertAlmostEqual(decide([S(300000)]*5, 0, 400000, NOW, NOW-3600)["rate"], 5.0)
def test_matches_rules(self):
    self.assertTrue(matches({"watk": 67, "slots": 7}, 7, {"watk": {"min": 67}, "slots": {"min": 7}}))
    self.assertFalse(matches({"watk": 66}, 7, {"watk": {"min": 67}}))
    self.assertFalse(matches({}, None, {"luk": {"min": 4}}))
    self.assertTrue(matches({}, 5, {"slots": {"min": 5, "max": 5}}))
def test_outliers_dropped(self):
    out = comparable([S(300000)]*5 + [S(1999999), S(40000)], None)
    self.assertEqual(sorted(x["price"] for x in out), [300000]*5)
```

The `held` values in the cut and pause tests rely on a rate of exactly 1.0/day. Build those tests with 7 sales of qty 1 over a 7-day window.

- [ ] **Step 2: Run and watch them fail**

Run: `cd server/ops && python3 -m unittest test_guard_price -v`
Expected: ERROR `ModuleNotFoundError: No module named 'guard_price'`

- [ ] **Step 3: Implement `guard_price.py`** with the signatures and constants above. Compute in this order: evidence floor, median, base, days, pause, cut, ceiling clamp, round down, half-ceiling hold. For the outlier rule, compare each sale with the median of all the *other* sales.

- [ ] **Step 4: Run the tests and watch them pass**

Run: `cd server/ops && python3 -m unittest test_guard_price -v`
Expected: `OK`, 10 tests

- [ ] **Step 5: Commit**

`git add server/ops/guard_price.py server/ops/test_guard_price.py && git commit -m "Alert guard: pricing rules"`

---

### Task 2: Holdings matching (`guard_hold.py`)

**Files:**
- Create: `server/ops/guard_hold.py`
- Test: `server/ops/test_guard_hold.py`

**Interfaces:**
- Consumes:
  - `guard_price.matches`
  - `ledger.norm_item(s) -> str`
  - **Ledger rows,** as `ledger.payload()["rows"]` gives them: dicts with `line, date ("YYYY-MM-DD"), item, note, qty, status ("held"|"listed"|"sold"|...), tag, alert_id (int|None), sale_date (str|None)`.
- Produces:
  - `parse_note(note: str) -> dict`. `"67 att, 7 slots; bought ~23:27"` → `{"watk": 67, "slots": 7}`. It recognises `N att` → watk, `N matk` → matk, `N slots` → slots, `N luk|str|dex|int` → that stat, and returns `{}` when nothing matches.
  - `buy_time(date: str, note: str) -> int`. Unix seconds. It reads `~HH:MM` from the note as CET (UTC+1); without one it uses 12:00 CET on that date.
  - `held_units(alert: dict, name: str|None, rows: list[dict], shop_sales: list[dict], now: int) -> int`. `alert` has `id, item_id, rules`. `shop_sales` are Sale dicts (Task 1 shape) of Ryan's own shop (`owner == ledger.SHOP_OWNER`) for this item_id.
  - `held_at(rows: list[dict], t: int, name: str, rules: dict|None) -> int`. Used by the replay: units bought before `t` that had not sold by `t`, where a row's sale time is `sale_date` parsed as `YYYY-MM-DD HH:MM`.
- **Matching rule:**
  - Take rows with `tag == "flip"` and `status in ("held", "listed")`.
  - A row is matched if `alert_id == alert["id"]`.
  - It is also matched if `alert_id is None`, `name` is not None, `norm_item(item) == norm_item(name)`, and either `matches(parse_note(note), parse_note(note).get("slots"), rules)` is true or the note lacks a rule key. A note missing a rule key is unplaceable, and unplaceable rows count, which is the safe side.
- **Sold-but-not-logged:**
  - Shop sales are comparable when they match `rules`.
  - Shop sales after the earliest matched row's buy time, minus ledger rows of the same item with status `sold` and a `sale_date` after that time, give the count of unlogged sales.
  - Subtract that count from the matched units, oldest rows first, never below 0.

- [ ] **Step 1: Write the failing tests**

```python
def test_parse_note(self):
    self.assertEqual(parse_note("67 att, 7 slots; bought ~23:27"), {"watk": 67, "slots": 7})
    self.assertEqual(parse_note("bought ~23:27"), {})
def test_buy_time_cet(self):
    self.assertEqual(buy_time("2026-11-30", "67 att; bought ~23:27"), 1796077620)  # 22:27 UTC
def test_match_by_alert_id(self):            # row with alert_id 11517 counts for alert 11517 even if name differs
def test_match_by_name_and_note(self):      # 3 Sai rows "67 att, 7 slots", alert rules watk>=67 slots>=7, name "Sai" -> 3
def test_note_failing_rules_excluded(self): # "60 att, 7 slots" with watk>=67 -> 0
def test_unplaceable_counts(self):          # note "bought ~23:27" (no att) with watk>=67 -> counts
def test_units_use_qty(self):               # one row qty 4 -> 4
def test_unlogged_shop_sale_subtracts(self):# 3 held rows + 1 comparable Aramo shop sale after them, no SOLD row -> 2
def test_logged_sale_not_double_counted(self): # 2 held + 1 SOLD row (sale_date after) + 1 shop sale -> 2
def test_no_alert_name_matches_only_by_id(self):  # name None: only alert_id rows count
def test_held_at_replay(self):              # rows bought at t1<t2<t3, sold at t4; held_at(t3+60) == 3, held_at(t4+60) == 0
```

- [ ] **Step 2: Run and watch them fail**

Run: `cd server/ops && python3 -m unittest test_guard_hold -v`
Expected: ERROR `No module named 'guard_hold'`

- [ ] **Step 3: Implement `guard_hold.py`** with the signatures above. It imports `norm_item` and `SHOP_OWNER` from `ledger`. That import pulls in `common`, which is safe at import time.

- [ ] **Step 4: Run the tests and watch them pass**

Run: `cd server/ops && python3 -m unittest test_guard_price test_guard_hold -v`
Expected: `OK`

- [ ] **Step 5: Commit**

`git add server/ops/guard_hold.py server/ops/test_guard_hold.py && git commit -m "Alert guard: holdings matching"`

---

### Task 3: The guard job (`guard.py`): decisions, ceilings, edits, rollback

**Files:**
- Create: `server/ops/guard.py`
- Test: `server/ops/test_guard.py`

**Interfaces:**
- Consumes: Tasks 1-2, plus `common.STATE, MAPLE, PATCH_TS, jload, jsave, log, mw`.
- Produces:
  - **State files:** `GUARD = STATE/"guard.json"`, `MODE = STATE/"guard_mode"`, `CEIL = STATE/"guard_ceilings.json"`, `EDITS = STATE/"guard_edits.jsonl"`, `CAPS_OK = STATE/"caps_ok.json"`.
  - `mode() -> str`. Returns `"live"` only if MODE's stripped text is `live`; otherwise `"watch"`.
  - `update_ceilings(alerts: list[dict], ceilings: dict, labels: dict, last_edit: dict) -> dict`. Keys are alert ids as strings. The value is `{"ceiling": int, "seen": int}`.
    - The ceiling comes from labels `cap_ceiling` if set, otherwise from the first-seen `max_price`.
    - If the live `max_price` differs from `last_edit.get(id, seen)`, set both ceiling and seen to the live value.
  - `last_edits(path) -> dict`. Maps alert id (str) to `{"t": int, "new": int}` from the jsonl.
  - `plan(alerts, sales_by_item, rows, shop_by_item, names, ceilings, now) -> dict`. Returns `{str(id): decide(...) + {"name": str|None}}`. Alerts without `item_id` are held with `UNKNOWN: no item id`, and alerts whose `name` is None with `UNKNOWN: alert has no item name`.
  - `edits_due(decisions, alerts, last_edit, now) -> list[dict]`. Each entry is `{"id", "old", "new"}`. Due means the cap is not None, `abs(new - old) / old >= 0.03`, and `now - last_edit.t >= 1800`. The list has at most 20 entries, biggest relative change first.
  - `apply_edits(due, now, mw_call=mw, path=EDITS) -> list[dict]`. It PATCHes each entry. Only on `status == 200 and j.get("ok")` does it append `{"t", "id", "old", "new", "echo": j.get("alert")}` and include the entry in the return.
  - `rollback(since: int, live_alerts: list[dict], mw_call=mw, path=EDITS) -> int`. Per alert it takes the earliest edit since `since` and restores its `old` value. It does this only when the alert's live `max_price` equals the alert's latest logged `new`, and appends the rollback to the log as an edit.
  - `main(argv)`. `python3 guard.py` runs once and writes GUARD as `{"at": now, "mode": mode(), "alerts": plan}`. In live mode it then applies the due edits, and adds to `CAPS_OK["ids"]` any lucky-roll id (from `MAPLE/"analysis"/"lucky-roll-alerts.json"`) that was edited. `python3 guard.py --rollback --since ISO` runs a rollback; `--replay` comes in Task 4.
  - **Inputs for `main`:**
    - alerts: `STATE/"alerts_live.json"["alerts"]`
    - names: alert `name`, else `MAPLE/"alerts"/"labels.json"` name by id
    - sales: `market.db` read-only, `SELECT sold_at, unit_price, quantity, stats, slots, owner FROM sales WHERE item_id=? AND sold_at>?`, from `start = max(PATCH_TS, now - 7*86400)`
    - rows: `ledger.payload()["rows"]`
    - shop sales: the same query filtered on `owner = SHOP_OWNER`

- [ ] **Step 1: Write the failing tests.** Use a fake `mw_call` that records its calls and returns `(200, {"ok": True, "alert": {...}})`, or a scripted failure. Use temporary paths.

```python
def test_mode_defaults_to_watch(self):        # missing file and "garbage" -> "watch"; "live\n" -> "live"
def test_ceiling_first_seen_then_follows_hand_change(self):
    c = update_ceilings([{"id": 1, "max_price": 500000}], {}, {}, {})          # -> ceiling 500000
    c = update_ceilings([{"id": 1, "max_price": 450000}], c, {}, {"1": {"t": 0, "new": 400000}})  # hand change -> 450000
    c2 = update_ceilings([{"id": 1, "max_price": 400000}], c, {}, {"1": {"t": 0, "new": 400000}}) # own edit -> unchanged
def test_label_ceiling_wins(self):
def test_edits_due_threshold_and_throttle(self):  # 2% change -> none; 5% -> one; edited 10 min ago -> none
def test_edits_capped_at_20(self):
def test_failed_patch_not_logged(self):           # mw_call returns (500, {}) -> no line in EDITS, return []
def test_rollback_restores_old(self):
def test_rollback_skips_alerts_changed_since(self):  # live max_price != last logged new -> not touched
def test_watch_mode_makes_no_mw_calls(self):      # main() with mode watch and a due edit -> fake mw never called, guard.json mode "watch"
def test_plan_holds_alert_without_item_id(self):
```

- [ ] **Step 2: Run and watch them fail**

Run: `cd server/ops && python3 -m unittest test_guard -v`
Expected: ERROR `No module named 'guard'`

- [ ] **Step 3: Implement `guard.py`.** `main` takes injectable `now` and `mw_call` keyword arguments so the tests can call it. Every run logs one line: `guard {mode}: {n} alerts, {ok} ok, {held} held, {edits} edits`.

- [ ] **Step 4: Run the tests and watch them pass**

Run: `cd server/ops && python3 -m unittest test_guard_price test_guard_hold test_guard -v`
Expected: `OK`

- [ ] **Step 5: Commit**

`git add server/ops/guard.py server/ops/test_guard.py && git commit -m "Alert guard: job, ceilings, edits, rollback"`

---

### Task 4: The Sai replay: the proof gate

**Files:**
- Modify: `server/ops/guard.py` (add `replay`)
- Test: `server/ops/test_guard.py` (add replay tests)
- Create: `reports/2026-12-10-guard-sai-replay.md` (generated on the server, copied back)

**Interfaces:**
- Produces: `replay(item: str, rules: dict, start: int, end: int, sales: list[dict], rows: list[dict]) -> list[dict]`.
  - Run it once for each ledger buy of `item` (`norm_item` match, `tag == "flip"`, matching the note, or unplaceable) with `start <= buy_time < end`, in time order.
  - Each buy gives `{"t", "paid", "n7", "rate", "median", "held", "cap", "hold", "stopped": bool}`.
    - At that moment, `sales` are comparable sales in `[t - 7d, t)`. Pre-patch sales are allowed here.
    - `held = held_at(rows, t, item, rules)`.
    - `ceiling` = the highest price paid among all buys in the window. This stands in for the alert's limit then; the report states it.
    - `stopped` is true when there is a hold, or when `cap < paid`.
  - CLI: `python3 guard.py --replay --item Sai --rules '{"watk":{"min":67},"slots":{"min":7}}' --from 2026-11-29T00:00Z --to 2026-12-02T00:00Z` prints a markdown table and a verdict line: `PASS: stopped by buy #k` or `FAIL: not stopped by buy #5`.

- [ ] **Step 1: Write the failing tests**

```python
def test_replay_stops_when_stock_builds(self):   # synthetic: 7 sales/7d at 250,000, 6 buys 10 min apart at 220,000 -> some buy <= #5 stopped
def test_replay_uses_only_sales_before_each_buy(self):  # a sale 1 s after buy #1 is not in buy #1's n7
```

- [ ] **Step 2: Run and watch them fail**

Run: `cd server/ops && python3 -m unittest test_guard -v`
Expected: FAIL/ERROR naming `replay`

- [ ] **Step 3: Implement `replay` and the CLI flags.**

- [ ] **Step 4: Run the tests and watch them pass.**

Run: `cd server/ops && python3 -m unittest test_guard_price test_guard_hold test_guard -v`
Expected: `OK`

- [ ] **Step 5: Run the real replay on the server.** It is read-only. Copy the four files to a scratch directory, without touching the deployed ops folder yet:

```bash
ssh aramo 'mkdir -p /tmp/guardtest' && scp server/ops/{common,ledger,guard_price,guard_hold,guard}.py aramo:/tmp/guardtest/
ssh aramo 'cd /tmp/guardtest && python3 guard.py --replay --item Sai --rules "{\"watk\":{\"min\":67},\"slots\":{\"min\":7}}" --from 2026-11-29T00:00Z --to 2026-12-02T00:00Z' > reports/2026-12-10-guard-sai-replay.md
```

Expected: 10 rows, one per Sai buy, and the last line `PASS: stopped by buy #k` with k ≤ 5.
**If FAIL: stop.** The spec says the thresholds are wrong; that is Ryan's call. Report the table to him and do not deploy.

- [ ] **Step 6: Commit**

`git add server/ops/guard.py server/ops/test_guard.py reports/2026-12-10-guard-sai-replay.md && git commit -m "Alert guard: Sai replay (PASS at buy #k)"`

---

### Task 4b: Falling-market rule and pricing level (added after the Sai replay; spec "Pricing level" + "Falling-market rule")

**Files:** Modify `server/ops/guard_price.py`, `server/ops/guard.py` (plan and replay use `price_rules`; replay `stopped` excludes the ceiling clamp). Test: `server/ops/test_guard_price.py`, `server/ops/test_guard.py`.

**Interfaces:**
- Produces:
  - `price_rules(rules) -> dict|None`: a min-only key becomes `{"min": m, "max": m}`.
  - `trend(sales, now) -> float|None`: drop per day, with None when unknown.
  - `decide` gains the keys `"drop"` (float|None) and `"ref"` (int|None).
  - `FALL_HOLD = 0.03`.
- Hold copy (exact): `market falling ~{drop*100:.0f}%/day`.
- Replay: `stopped = bool(hold) or (cap is not None and cap < paid and cap < ceiling)`.

- [ ] **Step 1: Write the failing tests.**
  - `test_price_rules_band_min`
  - `test_falling_market_holds`: 5 sales at 330,000 three days ago and 5 at 240,000 in the last 12 h; hold starts `market falling ~`.
  - `test_slow_fall_lowers_limit`: about 2%/day gives a cap below the flat-market cap, with no hold.
  - `test_rise_not_counted`: older 200,000 and recent 300,000 give a cap of 261,000.
  - `test_replay_ceiling_clamp_is_not_a_stop`.
- [ ] **Step 2: Run them and watch them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the suite.** `cd server/ops && python3 -m unittest test_guard_price test_guard_hold test_guard` → OK.
- [ ] **Step 5: Rerun the real Sai replay** (Task 4 step 5) → `PASS: stopped by buy #k`, k ≤ 5, by a hold or a non-clamp limit. Commit the report.

### Task 5: The switch obeys the guard in live mode

**Files:**
- Modify: `server/ops/switch.py` (`policy`, plus a new `guard_view`)
- Test: `server/ops/test_switch_guard.py`

**Interfaces:**
- Consumes: `guard.GUARD, guard.MODE`, and guard.json's shape from Task 3.
- Produces: `guard_view(now: int, guard_path=GUARD, mode_path=MODE) -> dict|None`.
  - It returns None when the mode file is not `live`.
  - Otherwise it returns `{"stale": True}` if guard.json is missing, if `now - at > 900`, or if guard.json's own `mode != "live"`.
  - Otherwise it returns `{"stale": False, "alerts": {...}}`.
- `policy(alerts, hold, gv=None)` changes so that:
  - `gv is None` → exactly today's behaviour.
  - `gv["stale"]` → every alert is held with `guard not reporting`.
  - Otherwise:
    - An alert the guard holds is held with the guard's reason.
    - An alert the guard has with a cap is wanted, and skips the "< 3 in 24 h" rule.
    - An alert the guard doesn't list falls back to today's rules.
    - The lucky-roll and `caps_ok` check stays first in every case.
- `main` calls `guard_view(now)` and passes it to `policy`.

- [ ] **Step 1: Write the failing tests.** Patch `item_sales_24h` to return fixed counts, and use temporary guard and mode files.

```python
def test_watch_mode_unchanged(self):            # mode file "watch" -> same want/held as policy(alerts, hold)
def test_live_stale_holds_all(self):            # at = now-1000 -> all held "guard not reporting"
def test_live_missing_guard_holds_all(self):
def test_live_ignores_watch_written_guard_json(self):  # mode file live, guard.json mode "watch" -> stale -> all held
def test_live_guard_hold_reason_passed(self):
def test_live_guard_ok_skips_thin_rule(self):   # item_sales_24h -> 0, guard has cap -> wanted
def test_global_hold_still_wins(self):          # hold active -> nothing wanted even with guard ok
```

- [ ] **Step 2: Run and watch them fail**

Run: `cd server/ops && python3 -m unittest test_switch_guard -v`
Expected: FAIL/ERROR naming `guard_view`

- [ ] **Step 3: Implement the changes** in `switch.py`, and update its docstring's policy list.

- [ ] **Step 4: Run the whole suite and watch it pass**

Run: `cd server/ops && python3 -m unittest test_guard_price test_guard_hold test_guard test_switch_guard -v`
Expected: `OK`

- [ ] **Step 5: Commit**

`git add server/ops/switch.py server/ops/test_switch_guard.py && git commit -m "Alert guard: switch obeys guard in live mode"`

---

### Task 6: Show it on the Alerts tab (sync.py + Worker v46)

**Files:**
- Modify: `server/ops/sync.py` (`alerts_payload`)
- Test: `server/ops/test_sync_guard.py`
- Create: `site/patch_v46.py`, `site/worker/patch_v46.spec.json`, `site/worker/patch_v46.flat.json`
- Modify: `site/worker/index.js`, `site/README.md` (a v46 section)

**Interfaces:**
- Consumes: guard.json (Task 3), plus `guard.mode()`.
- Produces: each alert row in `alerts_payload()` gets three fields:
  - `guard_cap_now` (int|None)
  - `guard_reason` (str|None: the hold reason, or `"limit {cap:,} from {n7} sales, ~{rate:.1f}/day, holding {held}"`)
  - `guard_mode` (`"watch"`|`"live"`|None when guard.json is missing or older than 15 min)

  The payload's top level gets `guard_at`.
- **Worker v46.** In the Alerts tab row, next to `planTag`, add a badge `guard {fmt(guard_cap_now)}` (or `guard: held`), with `guard_reason` under it in the existing `.meta` style. When `guard_mode === "watch"`, add the text `watch-only: not applied`. Nothing else changes. Build it the way `patch_v45.py` builds v45: replacements against the committed v45, sha256 printed.

- [ ] **Step 1: Write the failing tests** in `test_sync_guard.py`. Point `L.MARKET_DB` and the live file at temporary fixtures.

```python
def test_guard_fields_present(self):         # guard.json fresh, alert 1 cap 228000 -> guard_cap_now 228000, guard_mode "watch"
def test_guard_hold_reason(self):
def test_guard_stale_gives_none(self):        # at = now-1000 -> guard_mode None, guard_cap_now None
```

- [ ] **Step 2: Run and watch them fail.**

Run: `cd server/ops && python3 -m unittest test_sync_guard -v`
Expected: FAIL (KeyError or None)

- [ ] **Step 3: Implement the `sync.py` change,** then run the tests.
Expected: `OK`

- [ ] **Step 4: Build v46 with `python3 site/patch_v46.py`.**
Expected: it prints the v46 sha256, and `site/worker/index.js` contains `watch-only: not applied`.

- [ ] **Step 5: Deploy v46.** Follow the route in `site/README.md`: check the live version is v45 `c700905d`, test on a throwaway Worker and D1 copy, upload with `keep_bindings`, record the new version id and v45 as the rollback in README. Then open `https://aramoflips.com` Alerts tab in the browser pane.
Expected: the page loads, and with no guard data yet, no guard badge shows and nothing errors in the console.

- [ ] **Step 6: Commit**

`git add server/ops/sync.py server/ops/test_sync_guard.py site/patch_v46.py site/worker site/README.md && git commit -m "Alert guard: Alerts tab shows guard limit and reason (v46)"`

---

### Task 7: Deploy watch-only and check it on the server

**Files:**
- Create: `server/systemd/aramo-guard.service`, `server/systemd/aramo-guard.timer`, copied from the watcher pair. Change: `ExecStart=/usr/bin/python3 -u guard.py`, log `ops/logs/guard.log`, `TimeoutStartSec=240`, timer `OnBootSec=3min` and `OnUnitActiveSec=5min`.
- Modify: `systems.md` (server/ops list: aramo-guard, its files, and the mode switch)

- [ ] **Step 1: Copy the files and set watch mode**

```bash
scp server/ops/{guard_price,guard_hold,guard,switch,sync}.py aramo:/workspace/maple/ops/
ssh aramo 'echo watch > /workspace/maple/ops/state/guard_mode'
```

Install the unit and timer the way the existing aramo-* units were installed: same owner and path. Then run `daemon-reload`, `enable --now aramo-guard.timer`, and `restart aramo-switch aramo-sync`.

- [ ] **Step 2: Run the guard once by hand and read what it wrote**

Run: `ssh aramo 'cd /workspace/maple/ops && python3 guard.py && python3 -c "import json;g=json.load(open(\"state/guard.json\"));print(g[\"mode\"],len(g[\"alerts\"]))"'`
Expected: `watch 54` (or the current alert count). With no post-patch data yet, every alert is held `UNKNOWN: 0 comparable post-patch sales (< 5)` or `UNKNOWN: no item id`.

- [ ] **Step 3: Check nothing live changed**

Run: `ssh aramo 'test ! -s /workspace/maple/ops/state/guard_edits.jsonl && echo no-edits; tail -3 /workspace/maple/ops/logs/switch.log; systemctl is-active aramo-switch aramo-sync; systemctl list-timers aramo-guard.timer --no-pager | head -3'`
Expected:
- `no-edits`
- the switch log is unchanged in kind
- both services `active`
- the timer listed

- [ ] **Step 4: Check the site** in the browser pane. Open the Alerts tab within 5 minutes of the next sync push.
Expected: each alert shows a `guard: held` badge with the UNKNOWN reason and `watch-only: not applied`.

- [ ] **Step 5: Commit**

`git add server/systemd/aramo-guard.* systems.md && git commit -m "Alert guard: deployed watch-only"`

**Not in this plan (by the spec):** switching to `live`. That is Claude's call, made after at least 24 h of watch-only on post-patch data, and it needs post-patch listings to exist first. Ryan is told the moment it happens.
