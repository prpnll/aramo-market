"""Alert guard (spec docs/superpowers/specs/2026-12-10-alert-guard-design.md). One run every 5 min (aramo-guard.timer).

For every mesos.watch alert it sets a price limit from post-patch sales of comparable copies, and holds the alert when there
is too little evidence, when Ryan already holds 2+ days of that market's sales, or when the market fell below half the
alert's original limit. It writes ops/state/guard.json. Only in live mode (ops/state/guard_mode = "live") does it edit
max_price on mesos.watch (PATCH, no credits), logged to guard_edits.jsonl; `--rollback --since ISO` undoes them.
It never enables, disables, creates or deletes an alert: switch.py does the on/off, and obeys guard.json only in live mode.
"""
from __future__ import annotations
import calendar, fcntl, json, sqlite3, sys, time
from pathlib import Path

import alert_changes as AC
from common import DATA_TS, MAPLE, PATCH_TS, STATE, jload, jsave, log, mw
from guard_price import STEP, comparable, decide, decide_play, price_rules

GUARD = STATE / "guard.json"
MODE = STATE / "guard_mode"
CEIL = STATE / "guard_ceilings.json"
EDITS = STATE / "guard_edits.jsonl"
CAPS_OK = STATE / "caps_ok.json"
SNAP = "alert_snapshot.json"          # next to guard.json: the limits as last seen, to notice changes made elsewhere
CHANGES = "alert_changes.jsonl"      # next to guard.json: the log the site shows (alert_changes.py)
LIVE = STATE / "alerts_live.json"
LABELS = MAPLE / "alerts" / "labels.json"
PLAYS = MAPLE / "site-feeds" / "plays.json"
LUCKY = MAPLE / "analysis" / "lucky-roll-alerts.json"
DB = MAPLE / "data" / "market.db"
WINDOW = 7 * 86400
MIN_MOVE = 0.03
EDIT_GAP = 1800
MAX_EDITS = 20
FRESH = 120


def mode(path: Path = None) -> str:
    try:
        return "live" if Path(path or MODE).read_text().strip() == "live" else "watch"
    except FileNotFoundError:
        return "watch"


def _label(labels: dict, i):
    return labels.get(i) or labels.get(str(i)) or {}


def update_ceilings(alerts: list, ceilings: dict, labels: dict, last_edit: dict) -> dict:
    out = dict(ceilings)
    for a in alerts:
        k, live = str(a["id"]), int(a.get("max_price") or 0)
        lab = int(_label(labels, a["id"]).get("cap_ceiling") or 0)
        top = min(lab, live) if lab and live else (lab or live)  # never above the limit that is set now
        if k not in out:
            out[k] = {"ceiling": top, "seen": live}
        elif live != last_edit.get(k, {}).get("new", out[k]["seen"]):  # changed by someone else (Ryan / plays): new ceiling
            out[k] = {"ceiling": top, "seen": live, "hand": True}
    return out


def last_edits(path: Path = None) -> dict:
    out = {}
    for e in _read_log(path or EDITS):
        out[str(e["id"])] = {"t": e["t"], "new": e["new"]}
    return out


def _read_log(path: Path) -> list:
    try:
        return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    except FileNotFoundError:
        return []


def feed_days(feed: dict) -> float:
    """Length of the plays feed's sales window in days."""
    try:
        a, b = (calendar.timegm(time.strptime(x, "%Y-%m-%d %H:%M")) for x in feed["window_utc"])
        return max(0.0, (b - a) / 86400)
    except (KeyError, TypeError, ValueError):
        return 0.0


def play_of(ref: dict, feed: dict):
    return next((p for p in feed.get("plays") or [] if all(p.get(k) == ref.get(k) for k in ("item_id", "stat", "start_roll"))), None)


def plan(alerts, sales_by_item, rows, shop_by_item, names, ceilings, now, labels=None, feed=None) -> dict:
    from guard_hold import held_units
    start = max(DATA_TS, now - WINDOW)
    out = {}
    for a in alerts:
        k = str(a["id"])
        ceiling = int(ceilings.get(k, {}).get("ceiling") or 0)
        name = names.get(k)
        base = {"cap": None, "n7": 0, "rate": 0.0, "median": None, "held": 0, "days": None, "ceiling": ceiling, "name": name}
        if not a.get("item_id"):
            out[k] = {**base, "hold": "UNKNOWN: no item id"}; continue
        if name is None:
            out[k] = {**base, "hold": "UNKNOWN: alert has no item name"}; continue
        ref = _label(labels or {}, a["id"]).get("play_ref")
        if ref:  # made for a scroll play: priced from the plays feed, not from the clean copy's own resale
            held = held_units(a, name, rows, shop_by_item.get(a["item_id"], []), now)
            hand = ceiling if ceilings.get(k, {}).get("hand") else None
            f = feed or {}
            out[k] = {**decide_play(play_of(ref, f), f.get("built_at"), feed_days(f), held, hand, now), "name": name}
            continue
        if ceiling <= 0:
            out[k] = {**base, "hold": "UNKNOWN: alert has no price limit to guard"}; continue
        sales = comparable([s for s in sales_by_item.get(a["item_id"], []) if start <= s["t"] <= now], price_rules(a.get("rules")))
        held = held_units(a, name, rows, shop_by_item.get(a["item_id"], []), now)
        lab = _label(labels or {}, a["id"])
        if lab.get("auto") and not ceilings.get(k, {}).get("hand"):  # the scout's own flip alerts follow the market up as well
            out[k] = {**decide(sales, held, int(lab.get("cap_max") or ceiling), now, start, floor=False), "name": name}
            continue
        out[k] = {**decide(sales, held, ceiling, now, start), "name": name}
    return out


def edits_due(decisions: dict, alerts: list, last_edit: dict, now: int) -> list:
    due = []
    for a in alerts:
        k, old = str(a["id"]), int(a.get("max_price") or 0)
        new = (decisions.get(k) or {}).get("cap")
        if new is None or old <= 0 or abs(new - old) / old < MIN_MOVE:
            continue
        if k in last_edit and now - last_edit[k]["t"] < EDIT_GAP:
            continue
        due.append({"id": a["id"], "old": old, "new": new})
    due.sort(key=lambda e: abs(e["new"] - e["old"]) / e["old"], reverse=True)
    return due[:MAX_EDITS]


def _append(path: Path, rec: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def apply_edits(due: list, now: int, mw_call=None, path: Path = None) -> list:
    mw_call, path, done = mw_call or mw, path or EDITS, []
    for e in due:
        try:
            s, j = mw_call("PATCH", f"/v1/alerts/{e['id']}", {"max_price": e["new"]})
        except Exception as x:  # e.g. API pool low: stop editing this run, log nothing as done
            log(f"guard edits stopped: {type(x).__name__} {str(x)[:80]}")
            break
        if s == 200 and j.get("ok"):
            _append(path, {"t": now, "id": e["id"], "old": e["old"], "new": e["new"], "echo": j.get("alert")})
            done.append(e)
        else:
            log(f"guard edit failed: alert {e['id']} -> {s} {str(j.get('error', ''))[:60]}")
    return done


def rollback(since: int, live_alerts: list, mw_call=None, path: Path = None, now: int = None,
             mode_path: Path = None, caps_ok_path: Path = None, ceil_path: Path = None) -> int:
    """Undo the guard's edits since `since`. Sets the guard to watch first, so the next run doesn't redo them."""
    mw_call, path, now = mw_call or mw, path or EDITS, now or int(time.time())
    Path(mode_path or MODE).write_text("watch\n")
    ok_p, ceil_p = caps_ok_path or CAPS_OK, ceil_path or CEIL
    ok, ceilings = jload(ok_p, {}) or {}, jload(ceil_p, {}) or {}
    log_ = _read_log(path)
    live = {str(a["id"]): int(a.get("max_price") or 0) for a in live_alerts}
    n = 0
    for k in sorted({str(e["id"]) for e in log_ if e["t"] >= since}):
        first = min((e for e in log_ if str(e["id"]) == k and e["t"] >= since), key=lambda e: e["t"])
        latest = max((e for e in log_ if str(e["id"]) == k), key=lambda e: e["t"])
        if live.get(k) != latest["new"]:
            log(f"guard rollback: alert {k} skipped, live limit {live.get(k)} is not the guard's last edit {latest['new']}")
            continue
        if apply_edits([{"id": int(k), "old": live[k], "new": first["old"]}], now, mw_call, path):
            n += 1
            AC.add([AC.rec(now, "cap", "Guard's changes undone (rollback).", int(k), None, live[k], first["old"], by="rollback")], Path(path).parent / CHANGES)
            ok["ids"] = [i for i in ok.get("ids", []) if str(i) != k]
            ceilings[k] = {"ceiling": first["old"], "seen": first["old"]}
    jsave(ok_p, ok); jsave(ceil_p, ceilings)
    return n


def run(alerts, names, sales_by_item, rows, shop_by_item, now, mode_, mw_call=None, labels=None,
        ceil_path=CEIL, edits_path=EDITS, guard_path=GUARD, caps_ok_path=CAPS_OK, lucky=None, alerts_at=None, feed=None) -> dict:
    le = last_edits(edits_path)
    fresh = alerts_at is None or now - alerts_at <= FRESH
    ceilings = jload(ceil_path, {}) or {}
    if fresh:  # an old alert list would read the guard's own edits as hand changes
        ceilings = update_ceilings(alerts, ceilings, labels or {}, le)
        jsave(ceil_path, ceilings)
    dec = plan(alerts, sales_by_item, rows, shop_by_item, names, ceilings, now, labels, feed)
    prev, d_ = jload(guard_path, {}) or {}, Path(guard_path).parent
    changes, snap = [], None
    if fresh:
        changes, snap = AC.outside(jload(d_ / SNAP, {}) or {}, alerts, names, le, now)
    if mode_ == "live" and prev.get("mode") == "live":
        changes += AC.decisions(prev.get("alerts") or {}, dec, now)
    jsave(guard_path, {"at": now, "mode": mode_, "alerts": dec})
    done = []
    if mode_ == "live" and not fresh:
        log(f"guard: alert list is {now - alerts_at}s old; no edits this run")
    elif mode_ == "live":
        done = apply_edits(edits_due(dec, alerts, le, now), now, mw_call, edits_path)
        hit = sorted({e["id"] for e in done} & set(lucky or ()))
        if hit:
            ok = jload(caps_ok_path, {}) or {}
            ok["ids"] = sorted(set(ok.get("ids", [])) | set(hit))
            jsave(caps_ok_path, ok)
    for e in done:
        k = str(e["id"])
        changes.append(AC.rec(now, "cap", AC.cap_why(dec[k]), e["id"], names.get(k), e["old"], e["new"]))
        if snap and k in snap:
            snap[k]["cap"] = e["new"]
    if snap is not None:
        jsave(d_ / SNAP, snap)
    if changes:
        AC.add(changes, d_ / CHANGES)
    held = sum(1 for d in dec.values() if d.get("hold"))
    return {"n": len(dec), "ok": len(dec) - held, "held": held, "edits": len(done)}


def _sales(con, item_id, since, owner=None) -> list:
    q = "SELECT sold_at, unit_price, quantity, stats, slots, owner FROM sales WHERE item_id=? AND sold_at>?"
    args = [item_id, since]
    if owner:
        q += " AND owner=?"; args.append(owner)
    out = []
    for t, p, qty, st, sl, ow in con.execute(q, args):
        try:
            stats = json.loads(st) if st else {}
        except ValueError:
            stats = {}
        out.append({"t": t, "price": p or 0, "qty": qty or 1, "stats": stats, "slots": sl, "owner": ow})
    return out


def _iso(s: str) -> int:
    s = s.rstrip("Z")
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M"))


def locked(fn):
    """The guard and the scout both change alerts: one at a time."""
    with open(STATE / "alerts.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        return fn()


def main(argv=None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    alerts = (jload(LIVE, {}) or {}).get("alerts", [])
    if "--rollback" in argv:
        since = _iso(argv[argv.index("--since") + 1])
        log(f"guard rollback since {argv[argv.index('--since') + 1]}: {rollback(since, alerts)} restored")
        return
    if "--replay" in argv:
        return replay_cli(argv)
    import ledger as L
    from guard_hold import SHOP_OWNER
    now = int(time.time())
    m = mode()  # fresh list first: names and sales below must cover alerts made since the saved list
    alerts_at = (jload(LIVE, {}) or {}).get("fetched_at")
    if m == "live":
        s_, j = mw("GET", "/v1/alerts")
        if s_ == 200:
            alerts, alerts_at = j.get("alerts", alerts), now
    labels = {a["id"]: a for a in (jload(LABELS, {}) or {}).get("alerts", []) if "id" in a}
    names = {str(a["id"]): a.get("name") or _label(labels, a["id"]).get("name") for a in alerts}
    since = max(PATCH_TS, now - WINDOW)
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        items = {a["item_id"] for a in alerts if a.get("item_id")}
        sales = {i: _sales(con, i, since) for i in items}
        shop = {i: [s for s in sales[i] if s["owner"] == SHOP_OWNER] for i in items}
    finally:
        con.close()
    rows = L.payload()["rows"]
    lucky = {x["alert_id"] for x in (jload(LUCKY, []) or []) if x.get("alert_id")}
    r = run(alerts, names, sales, rows, shop, now, m, labels=labels, lucky=lucky, alerts_at=alerts_at, feed=jload(PLAYS, {}) or {})
    log(f"guard {m}: {r['n']} alerts, {r['ok']} ok, {r['held']} held, {r['edits']} edits")


def replay(item: str, rules, start: int, end: int, sales: list, rows: list) -> list:
    """Re-run the rules at each of Ryan's past buys of `item` (pre-patch data allowed here only). The ceiling stands in for
    the alert's limit then: the highest price Ryan paid in the window."""
    from guard_hold import _belongs, buy_time, held_at
    buys = sorted(((buy_time(r["date"], r.get("note")), r) for r in rows if _belongs({**r, "alert_id": None}, None, item, rules)),
                  key=lambda x: (x[0], x[1].get("line", 0)))
    buys = [(t, r) for t, r in buys if start <= t < end]
    ceiling = max((int(r.get("buy") or 0) for _, r in buys), default=0)
    out = []
    for t, r in buys:
        comp = comparable([x for x in sales if t - WINDOW <= x["t"] < t], price_rules(rules))
        d = decide(comp, held_at(rows, t, item, rules), ceiling, t, t - WINDOW)
        paid = int(r.get("buy") or 0)
        out.append({"t": t, "paid": paid, "n7": d["n7"], "rate": d["rate"], "median": d["median"], "held": d["held"],
                    "cap": d["cap"], "hold": d["hold"], "stopped": bool(d["hold"]) or (d["cap"] is not None and d["cap"] < paid and d["cap"] < ceiling // STEP * STEP),
                    "ceiling": ceiling, "drop": d.get("drop")})
    return out


def _f(n):
    return "-" if n is None else f"{n:,}"


def replay_cli(argv):
    import ledger as L
    item = argv[argv.index("--item") + 1]
    rules = json.loads(argv[argv.index("--rules") + 1])
    start, end = _iso(argv[argv.index("--from") + 1]), _iso(argv[argv.index("--to") + 1])
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        ids = [r[0] for r in con.execute("SELECT item_id FROM items WHERE lower(name)=lower(?)", (item,))]
        sales = [s for i in ids for s in _sales(con, i, start - WINDOW) if s["t"] < end]
    finally:
        con.close()
    out = replay(item, rules, start, end, sales, L.payload()["rows"])
    cet = lambda t: time.strftime("%b %d %H:%M", time.gmtime(t + 3600))
    print(f"# Guard replay: {item} {json.dumps(rules)}\n")
    print(f"Window {argv[argv.index('--from') + 1]} to {argv[argv.index('--to') + 1]}. Sales are the 7 days before each buy "
          f"(pre-patch allowed in replay only). Ceiling stand-in: {out[0]['ceiling'] if out else 0:,} (highest price paid).\n")
    print("| # | Buy (CET) | Paid | Sales 7d | ~/day | Median | Drop/day | Held | Guard limit | Hold | Stopped |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(out, 1):
        print(f"| {i} | {cet(r['t'])} | {r['paid']:,} | {r['n7']} | {r['rate']:.1f} | {_f(r['median'])} | {'-' if r['drop'] is None else format(r['drop'] * 100, '.1f') + '%'} | {r['held']} | {_f(r['cap'])} | {r['hold'] or ''} | {'yes' if r['stopped'] else 'no'} |"
              )
    k = next((i for i, r in enumerate(out, 1) if r["stopped"]), None)
    print()
    print(f"PASS: stopped by buy #{k}" if k and k <= 5 else "FAIL: not stopped by buy #5")


if __name__ == "__main__":
    locked(main)
