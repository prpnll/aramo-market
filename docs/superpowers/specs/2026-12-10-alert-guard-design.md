# Alert guard: post-patch price limits and a holdings brake

Date: 2026-12-10. Status: live since 2026-12-11 21:26 UTC (see "Dec 11 change" below).
Closes intent-audit gap 3 (rows S043, S056, S058).

## Why

Ryan's own words: if an alert fires repeatedly for the same item as exposure grows, the bots should adjust or pause it, "even if each individual listing still looks profitable": "Yes absolutely" (transcript L244-253). The 10-Sai loss (Nov 30 to Dec 1) is the case to prevent. Ten copies of a 67-attack, 7-slot Sai were bought in 50 minutes at 200k-246k each. All ten later sold at 148,887, a loss of about 772k. Every buy looked fine on its own; together they were more than the market would take back at that price.

Today:
- **Price limits never change.** All 54 mesos.watch price limits (`max_price`) were set before the Dec 9 patch, and no job updates them. `sync.py` only reads them.
- **The switch ignores what Ryan owns.** `server/ops/switch.py` holds alerts for pre-patch lucky-roll limits and for fewer than 3 sales in 24 h, and never looks at his holdings.

Trust needs (goals.md L40): testing on historical data, a trial that does not affect live alerts, rollback, and no more bad calls like the Sai.

## Goals

1. **Price limits follow the post-patch market.** Each alert's limit comes from recent post-patch sales of comparable copies, so a buy at the limit still leaves profit after the 3% fee.
2. **The holdings brake (Ryan's pick: copies vs sell speed).** When Ryan's unsold copies of what an alert buys exceed about 2 days of that market's sales, the alert pauses. Below that point, the limit drops as his stack grows. When copies sell, the alert recovers on its own.
3. **Every decision is explained.** Each held or lowered alert shows a plain reason on the Alerts tab ("holding 4 unsold, market sells ~1.5/day: paused until 1 sells").
4. **Proven before it is live.** It is replayed against the Sai history and shown to stop the buying early, then runs watch-only before it may change anything.

## Non-goals

- Making new alerts, or deleting alerts. The guard only edits price limits and pause decisions.
- Choosing what to buy (that's the plays / batch-plan track).
- Changing the on/off switch's meaning: OFF and the global hold still beat everything.

## Anti-goals (a failure even if it "works")

- **Raising a limit above what Ryan or the plays set.** A limit may go down or come back up to its ceiling, never above it.
- **Pricing from pre-patch data, or from too few sales.** Alerts with too little evidence stay paused with "UNKNOWN: n sales", never a guessed price.
- **Spending credits or hitting the 60-calls-a-minute API limit.** Edits only when the limit changes meaningfully.
- **Silent changes.** Every edit has a before/after record and can be rolled back.
- **The guard breaking the switch.** If the guard stops or its file goes stale, the switch keeps alerts paused rather than running without the brake.

## Approach (Ryan picked 1)

1. **Separate guard job (picked).** `server/ops/guard.py` runs every 5 minutes on a systemd timer, like the watcher. It writes `ops/state/guard.json`: per alert, a price limit and either "ok" or a hold reason. In live mode it also edits limits on mesos.watch. `switch.py` reads guard.json and holds any alert the guard holds. Picked because it can be replayed on the Sai history and run watch-only first, and a fault in it can't take down the on/off switch.
2. **Inside switch.py.** No lag, but a bug in the new rules could stop on/off, and there's no clean watch-only mode for a job whose purpose is changing live alerts.
3. **On the site (Cloudflare Worker).** Dropped: market.db and the ledger live on the server.

## Design

### Inputs
- **Alerts:** `ops/state/alerts_live.json`, the switch's last list, with id, item_id, rules, max_price, active and paused. No extra API call is needed.
- **Sales:** `market.db` `sales` (item_id, sold_at, unit_price, stats JSON, slots), post-patch only (`sold_at > PATCH_TS`).
- **Holdings:** `ledger.py`'s `payload()` rows with tag flip, status held or listed.
- **Ceilings:** a per-alert `cap_ceiling`: from `alerts/labels.json` if set, otherwise the alert's `max_price` the first time the guard sees it, recorded in `ops/state/guard_ceilings.json`. If the live `max_price` later differs from the guard's last recorded edit (or from the first-seen value, if the guard never edited it), someone else changed it, either Ryan or the plays track. That value becomes the new ceiling and is noted in the edit log. A rollback restores the ceiling with the limit. *(Claude's call.)*

### Comparable copies
- **Alerts without stat rules:** every post-patch sale of that item_id.
- **Alerts with stat rules** (e.g. `watk >= 67`, `slots >= 7`): sales whose `stats` JSON meets every rule, plus `slots`.
- Outliers: a sale more than 5× or less than 1/5 of the median of the rest is dropped. The `sales` table stores no dirty/typo flag, so no other filter is applied. *(Builder-check answer.)*

### Pricing level (added Dec 10 after the Sai replay, approved by Ryan)
- **Copies are priced at the alert's own level.** For pricing, a rule with only a minimum (e.g. `watk >= 67`, `slots >= 7`) is read as exactly that value (67 attack, 7 slots), because higher copies sell for much more. 68- and 69-attack Sais sold at 2-4x the price of a 67. Holdings matching still uses the alert's own rules.

### Falling-market rule (added Dec 10 after the Sai replay, approved by Ryan)
- **Why:** the replay showed the Sai loss was a falling market, not too much stock. Exact 67/7 Sais fell from 421k (Nov 23) to 239k (Nov 30, buy day) to 156k (Dec 4), about 8% a day, while 40-74 sold daily.
- **Trend:** `m24` = median of comparable sales in the last 24 h (needs at least 3), and `m7` = median over the window. `gap` = days between the mean sale time of the window and that of the last 24 h. If `gap >= 1`, `drop = 1 - (m24 / m7) ** (1 / gap)` per day; otherwise the trend is unknown and treated as 0. A rise is treated as 0 too, since the guard never counts on prices going up.
- **Hold** when `drop > 3%` a day: `market falling ~{drop%:.0f}%/day`.
- **Otherwise the limit is based on recent prices:**
  - `ref = m24` if there are at least 3 recent sales, else `m7`.
  - `resell_days = max(0.5, (held + 1) / rate)`.
  - `expected = ref * (1 - drop) ** resell_days`.
  - The base limit uses `expected` in place of the median: `expected × 0.97 − max(10% of expected, 20,000)`.
- The stock brake and everything else below is unchanged.

### Matching holdings to an alert
- The ledger's `alert id` column is filled on only 47 of 230 item rows, and the Sai rows have none. So matching is: rows with that alert id, **plus** rows with no alert id whose normalised item name equals the alert's item name and whose variant note meets the alert's rules where it can be read (e.g. "67 att, 7 slots").
- A row that can't be placed under one alert counts toward every alert on that item. Over-counting holds sooner; that is the safe side.
- **Copies that sold but aren't logged yet.** Ryan's shop sales are in `market.db` (`sales.owner = ledger.SHOP_OWNER`). A matched held or listed row counts as sold once there is a shop sale of a comparable copy after that row's buy date that no ledger SOLD row accounts for. This takes oldest first, one sale per row. So the brake lifts when a copy actually sells, without waiting for Ryan's bookkeeping. `not_in_shop` alone does not count as sold, since Ryan may simply have taken it down. *(Claude's call, from the builder check.)*
- **Units.** `held` counts units (ledger qty), and `rate` counts units sold per day (sales.quantity, defaulting to 1), so stackable items compare like with like. *(Claude's call.)*

### The numbers, per alert
- `n7` = comparable post-patch sales in the last 7 days (or since the patch, if shorter). `rate` = sales per day over that window.
- `median` = median comparable sale price over the same window.
- `held` = matched unsold copies.
- **Evidence floor:** `n7 < 5` → hold, reason `UNKNOWN: n7 comparable post-patch sales (< 5)`. This replaces the switch's "< 3 in 24 h" rule for alerts the guard covers.
- **Base limit** = `median × 0.97 − margin`, where `margin = max(10% of median, 20,000)`. A buy at the limit therefore nets at least about 10% after the 3% fee if it resells at the median.
- **Days of stock** `d = held / rate`.
  - `d >= 2.0` → hold: `holding {held} unsold, market sells ~{rate}/day: paused until stock is under 2 days`.
  - Otherwise, limit = base × (1 − 0.25 × d / 2): up to 25% lower as stock approaches 2 days.
- **Final limit** = min(that, ceiling), rounded down to 1,000. If it falls below 50% of the ceiling, hold with "market fell below half the original limit", which is a sign the item is falling, as stars did.

### Edits on mesos.watch (live mode only)
- `PATCH /v1/alerts/{id}` with `{"max_price": new}` only when the new limit differs from the live one by ≥ 3% and the last edit to that alert was ≥ 30 minutes ago. At most 20 edits a run, under the 60/minute limit. Editing costs no credits.
- Each edit appends a line to `ops/state/guard_edits.jsonl`: alert, old, new, reason, time, and mesos.watch's echoed alert. `guard.py --rollback [--since T]` restores the old limits from that file.
- **Lucky-roll alerts** (the 9 in `analysis/lucky-roll-alerts.json`): once the guard sets a post-patch limit for one, it adds the id to `caps_ok.json`, which lifts the switch's existing pre-patch hold.

### Switch integration
- In **live** mode, `switch.py` policy adds: if `guard.json` is older than 15 minutes or missing, hold every alert with "guard not reporting". Otherwise hold the alerts guard.json holds, with its reason. For alerts the guard covers, this replaces the switch's "< 3 sales in 24 h" rule.
- In **watch** mode, or when `guard_mode` is missing, the switch behaves exactly as today. It keeps its own rules, ignores guard.json, and the stale rule does not apply, so a guard crash during the trial can't pause live alerts. *(Claude's call, from the builder check.)*
- The switch alone still enables and disables. The guard never calls enable or disable.

### Modes
- `GUARD_MODE` in `ops/state/guard_mode` is `watch` or `live`, and starts as `watch`.
- **watch:** writes guard.json with what it *would* do, marked `"mode": "watch"`. The switch ignores its holds, the reasons still appear on the site, and nothing is edited.
- **live:** guard.json holds are enforced and limits are edited.
- **Turning live on is Claude's call, made once:** after the replay passes, and after at least 24 h of watch-only on post-patch data with no decision Claude can't explain. Ryan is told at that moment, per CLAUDE.md.

### Site
- `sync.py` already sends `guard_cap_now`, `plan_cap` and `cap_ceiling` fields that are null today. It fills `guard_cap_now` from guard.json, along with the reason and mode, so the Alerts tab shows the limit, the ceiling, the reason, and "watch-only" while in watch mode. Any site change needed to display the reason is in scope; the Worker stays read-only for this.

### Proof: the Sai replay
- `guard.py --replay 2026-11-29T00:00 2026-12-02T00:00 --alert-rules '{"watk":{"min":67},"slots":{"min":7}}' --item Sai` re-runs the rules at each of Ryan's Sai buys. The buy times come from the ledger's variant note ("bought ~23:27", CET) on the row's date. It uses only sales before that moment (pre-patch is allowed in replay only) and holdings from the ledger rows dated before it.
- **Pass:** the replay holds the alert, or sets a limit below the price Ryan paid that is not just the ceiling clamp, at or before the 5th buy. The report shows the numbers at each buy. If it doesn't stop the Sai, the thresholds are wrong; fix them before going any further.
- The replay output is committed to `reports/2026-12-10-guard-sai-replay.md` and shown to Ryan.

## Tests (unit, stdlib unittest, like `audit/`)
- **Pricing:** limit maths, the ceiling clamp, rounding, the evidence floor, and the half-ceiling hold.
- **Comparable copies:** stat-rule matching on `stats` JSON, and outlier drop.
- **Holdings match:** by alert id, by name and variant note, and the unplaceable-row rule.
- **Edit throttle and rollback:** both round-trip on a fake mw().
- **Switch behaviour:** the switch holds everything when guard.json is stale, and ignores holds in watch mode.

## Constraints
- **Runtime:** Python 3 stdlib on the server, like the other `server/ops/*.py`, using `common.mw()` and `common.site()`. A systemd service and timer go in `server/systemd/`, every 5 minutes.
- **Market data:** `market.db` is opened read-only.
- **The ledger:** the guard never writes to the ledger.
- **Secrets:** no secrets in repo or logs, and no real money involved.

## Left to the builder
- File layout inside `guard.py`, which can be split into pricing and holdings modules.
- How the replay report is formatted.
- Parsing of the ledger variant notes; when unparsable, use the unplaceable-row rule.

## Calls Claude made (Ryan can change any)
- **Builder check:** a fresh builder check raised 6 questions. All were answered from the project or settled as Claude's calls (marked above); none needed Ryan.
- **The threshold** is 2 days of sales.
- **Limit cut and margin:** the limit falls by up to 25% as stock grows, with a margin of max(10%, 20k).
- **Evidence floor:** 5 comparable sales in 7 days.
- **Edit thresholds:** limits change only on a move of 3% or more, with at least 30 minutes between edits.
- **Falling-market hold:** an alert holds if its limit would drop below half its ceiling.
- **Going live:** Claude makes that call after the replay and 24 h of watch-only, and tells Ryan the moment it happens.
- **Audit correction:** the audit's "583 vs 228" ledger gap is mostly BANKROLL cash rows (353), which the site skips by design. The 127-vs-180 sold count still needs explaining; it is not part of this work.

## Dec 11 change: live, with an assumed fall until the trend is known (Ryan)

Ryan, Dec 11 2026: alerts must be managed, not only suggested, and he must not overpay. So:
- **Before 3 days of post-patch sales**, when the trend can't be measured, the guard no longer holds. It prices as if the
  market falls 3% a day (the most it tolerates before holding), so caps sit lower than with a flat market.
  `decide()` marks these with `"assumed": true`. After 3 days the measured trend takes over, as before.
- **Live from 2026-12-11 21:26 UTC**, ahead of the 24 h watch-only trial, at Ryan's direction. First run: 35 priced,
  19 held (too few comparable sales), 20 edits; the rest follow on later runs (20 per run).
- **Tracks:** each alert in `alerts/labels.json` has `track`: `flip` (45, the [profit] alerts) or `scroll play`
  (the 9 lucky-roll alerts).
- Undo: `python3 guard.py --rollback --since 2026-12-11T21:25` (as user aramo), which also puts the guard back to watch.

## Dec 12: change log

- `server/ops/alert_changes.py` writes `ops/state/alert_changes.jsonl`: one line per change with its reason. The guard logs limit
  edits, pauses / clears (only when the kind of reason changes, not its numbers), rollbacks, and changes made outside it (against
  `alert_snapshot.json`). switch.py logs the hold and the On/Off button. sync.py sends the newest 150 to the Alerts tab.
- Logging doesn't change any pricing or hold decision. Entries before Dec 12 11:04 UTC were filled in by
  `backfill_alert_changes.py`: 48 of 49 limit reasons recomputed (within 3% of the limit really set); old hold reasons weren't saved.

## Dec 12: alerts made for a scroll play

- Alerts 12039-12045 were made at Ryan's request for the RECOMMEND plays that had none. Their labels carry `play_ref`
  (item_id, stat, start_roll). The guard prices them with `guard_price.decide_play`, not from the clean copy's own resale.
- Limit = what still makes 5% on all the mesos put in (copy + scrolls) when the result sells at its low (p25) price, after the fee.
  It is lowered for unsold stock, and follows the plays feed up and down. A limit set by hand (changed outside the guard) is never exceeded.
- Held when the play is no longer RECOMMEND or not post-patch, the feed is over a day old, the result has under 5 post-patch
  sales, stock is 2+ days, or the scrolls leave too little room.
- A stat a copy doesn't show now counts as 0 in `matches`, as on mesos.watch. This un-held Pan Lid 11050-11052 (rule "acc max 0").
- guard.py loads the fresh alert list before it looks up names and sales, so a new alert is priced on its first run.
