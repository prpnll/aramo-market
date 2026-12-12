"""Alert scout (spec docs/superpowers/specs/2026-12-12-alert-scout-design.md). One run every 30 min (aramo-scout.timer).

It looks through every scroll, star, piece of gear and resellable NX item for flips worth an alert (flip_scout.py) and at the recommended scroll
plays, then adds alerts for the ones that keep qualifying and removes ITS OWN alerts once they stop. Only in live mode
(ops/state/scout_mode = "live") does it change anything on mesos.watch; otherwise it only writes what it would do.
It never touches an alert it didn't make, or one whose limit was changed by hand, and never leaves an alert switched on:
switch.py turns alerts on only while Ryan's button is ON. State: ops/state/scout.json. Changes: alert_changes.jsonl.
"""
from __future__ import annotations
import sqlite3, time
from pathlib import Path

import alert_changes as AC
import flip_scout as F
import guard
import sale_stats
from common import DATA_TS, PATCH_TS, STATE, jload, jsave, log, mw
from guard_price import decide_play, matches
from sync import STAT_KEY, play_for

ST, MODE = STATE / "scout.json", STATE / "scout_mode"
MAX_TOTAL = 90         # of the plan's 100: leaves room for Ryan's own
MAX_FLIPS = 25         # scout flips at once (the backtest used 30; about 16 qualified at a time)
MAX_ADDS = 4           # per run
CAP_MAX = 3_000_000    # highest single buy
CONFIRM = 5400         # a flip must qualify on every scan for this long before it gets an alert
NX_LIST = Path(__file__).with_name("nx_resell.json")  # NX proven resellable, from Nexon's crate lists
RETIRE = 3 * 86400     # days without qualifying before the scout removes its alert
STALE = 900
BLOCK_ITEMS = {1472018}                   # Steel Slain: Ryan, Dec 5 2026, "take the steel slain off completely"
BLOCK_NAMES = ("Black Sack",)             # Ryan, Nov 26 2026


def key_of(item_id, rules) -> str:
    return f"{item_id}:" + ",".join(f"{k}={v.get('min', 0)}-{v.get('max', '')}" for k, v in sorted((rules or {}).items()))


def example(rules: dict) -> dict:
    """The exact copy a pinned rule set admits."""
    return {k: v.get("min", 0) for k, v in (rules or {}).items() if v.get("min")}


def covered(item_id, rules, alerts) -> bool:
    """True when an alert on the account already catches this exact copy."""
    ex = example(rules)
    return any(a.get("item_id") == item_id and matches(ex, ex.get("slots", 0 if rules else None), a.get("rules")) for a in alerts)


def blocked(item_id, name) -> bool:
    return not name or item_id in BLOCK_ITEMS or any(name.startswith(b) for b in BLOCK_NAMES)


def flips(con, now: int) -> dict:
    start = max(DATA_TS, now - F.WINDOW)
    gear = {r[0] for r in con.execute("SELECT game_item_id FROM equip_rolls WHERE game_item_id IS NOT NULL")}
    nx = F.resellable_nx(con.execute("SELECT item_id, name, subcategory, is_nx FROM items").fetchall(), jload(NX_LIST, {}) or {})
    allowed = gear | nx
    names = dict(con.execute("SELECT item_id, name FROM items"))
    base = sale_stats.basis(con, PATCH_TS, STATE / "crit_items.json")
    out = {}
    for i, name in names.items():
        if not F.flippable(i, allowed) or blocked(i, name):
            continue
        sales = load(con, i, start)
        if len(sales) < F.MIN_N:
            continue
        need = sale_stats.needed(i, [s["stats"] for s in sales], base)
        for rules, ms in F.markets([s for s in sales if sale_stats.complete(s["stats"], need)]):
            j = F.judge(ms, now, start, CAP_MAX)
            if j and (i not in nx or F.nx_ok(ms, j, now)):
                out[key_of(i, rules)] = {"item_id": i, "name": name, "rules": rules, **j}
    return out


def load(con, item_id, since) -> list:
    import json
    q = "SELECT sold_at, unit_price, quantity, stats, slots, owner, shop_id, time_to_sell FROM sales WHERE item_id=? AND sold_at>? AND unit_price>=20000 AND COALESCE(slots_unknown,0)=0"
    return [{"t": t, "price": p, "qty": n or 1, "stats": json.loads(s) if s else {}, "slots": sl, "owner": o, "shop": sh, "tts": w}
            for t, p, n, s, sl, o, sh, w in con.execute(q, (item_id, since))]


def plays(feed: dict, now: int) -> dict:
    """Recommended plays the guard would give a limit right now."""
    out = {}
    for p in feed.get("plays") or []:
        k = STAT_KEY.get(p.get("stat"))
        d = decide_play(p, feed.get("built_at"), guard.feed_days(feed), 0, None, now)
        if not k or d["cap"] is None or blocked(p.get("item_id"), p.get("item")):
            continue
        roll = p["start_roll"]
        pins = {x: {"min": v, "max": v} if v else {"max": 0} for x, v in (p.get("pins") or {}).items()}
        rules = {**pins, k: {"min": roll, "max": roll} if roll else {"max": 0}, "slots": {"min": p["slots"], "max": p["slots"]}}
        ref = {x: p[x] for x in ("item_id", "stat", "start_roll")}
        out[f"play:{p['item_id']}:{p['stat']}:{roll}"] = {"item_id": p["item_id"], "name": p["item"], "rules": rules, "cap": d["cap"], "play_ref": ref, "play": p}
    return out


def step(st: dict, fl: dict, pl: dict, built_at: int, alerts: list, labels: dict, hand: set, now: int, gap_ok: bool = True) -> tuple:
    """(adds, removals). Updates st: `seen` = candidates waiting for confirmation, `good` = last time each own alert qualified."""
    seen, good = st.setdefault("seen", {}), st.setdefault("good", {})
    for k in list(seen):
        if k not in fl and k not in pl:
            del seen[k]
    for k in fl:
        seen.setdefault(k, {"t": now})
    for k in pl:  # a play has to survive two rebuilds of the plays
        seen.setdefault(k, {"t": now, "built": built_at})
    own = [a for a in alerts if labels.get(a["id"], {}).get("auto")]
    rm = []
    for a in own:
        k = labels[a["id"]].get("scout_key")
        if k in fl or k in pl or str(a["id"]) not in good:
            good[str(a["id"])] = now
        elif not gap_ok:          # no usable data this run: the clock doesn't run
            good[str(a["id"])] += now - st.get("at", now)
        elif now - good[str(a["id"])] > RETIRE and str(a["id"]) not in hand:
            rm.append({"id": a["id"], "name": labels[a["id"]].get("name"), "cap": a.get("max_price"), "play": bool(labels[a["id"]].get("play_ref"))})
    for k in [k for k in good if int(k) not in {a["id"] for a in own}]:
        del good[k]
    ready = [(k, c) for k, c in pl.items() if seen[k].get("built") != built_at and not any(play_for(a, [c["play"]]) for a in alerts)]
    n_flips = sum(1 for a in own if not labels[a["id"]].get("play_ref"))
    fr = sorted(((k, c) for k, c in fl.items() if now - seen[k]["t"] >= CONFIRM and not covered(c["item_id"], c["rules"], alerts)), key=lambda x: -x[1]["score"])
    ready += fr[:max(0, MAX_FLIPS - n_flips)]
    room = max(0, MAX_TOTAL - (len(alerts) - len(rm)))
    return [{"key": k, **c} for k, c in ready][:min(MAX_ADDS, room)], rm


def why_add(c: dict) -> str:
    if c.get("play"):
        return f"Found automatically: the play \"{c['play']['path']}\" was recommended in two rebuilds in a row."
    return (f"Found automatically: sells ~{c['rate']:g}/day around {c['ref']:,}. {c['deals']} copies sold at or under this limit after sitting 5+ min. "
            f"Expected profit about {c['gain']:,} each after the fee, even reselling at the low price ({c['low']:,}).")


def create(c: dict, now: int, mw_call=mw):
    s, j = mw_call("POST", "/v1/alerts", {"item_id": c["item_id"], "max_price": c["cap"], "world": "windia", **({"rules": c["rules"]} if c["rules"] else {})})
    a = (j or {}).get("alert") or {}
    if s not in (200, 201) or not j.get("ok") or not a.get("id"):
        log(f"scout: create failed for {c['name']}: {s} {str((j or {}).get('error', ''))[:80]}")
        return None
    s, j = mw_call("POST", f"/v1/alerts/{a['id']}/disable")
    if s != 200 or not (j or {}).get("ok"):          # must never stay on by itself: take it back
        mw_call("DELETE", f"/v1/alerts/{a['id']}")
        log(f"scout: could not switch off new alert {a['id']}; deleted it")
        return None
    lab = {"id": a["id"], "name": c["name"], "item_id": c["item_id"], "rules": c["rules"], "label": "[scout]", "auto": True, "scout_key": c["key"],
           "track": "scroll play" if c.get("play") else "flip", "cap_max": CAP_MAX, "origin": "alert_scout.py", "created": time.strftime("%F %T UTC", time.gmtime(now))}
    if c.get("play_ref"):
        lab["play_ref"] = c["play_ref"]
    return lab


def main() -> None:
    now, st = int(time.time()), jload(ST, {}) or {}
    live = MODE.exists() and MODE.read_text().strip() == "live"
    con = sqlite3.connect(f"file:{guard.DB}?mode=ro", uri=True)
    newest = con.execute("SELECT MAX(seen_at) FROM listings WHERE id>(SELECT MAX(id)-20000 FROM listings)").fetchone()[0] or 0
    fresh = now - newest <= STALE and not (jload(STATE / "watcher.json", {}) or {}).get("stalled_at")
    if not fresh:
        log(f"scout: newest listing is {(now - newest) // 60} min old; nothing added or removed")
        for k in st.get("good", {}):
            st["good"][k] += now - st.get("at", now)
        st["at"] = now; jsave(ST, st)
        return
    fl = flips(con, now)                             # slow part, outside the lock
    guard.locked(lambda: act(st, fl, now, live))


def act(st: dict, fl: dict, now: int, live: bool) -> None:
    feed = jload(guard.PLAYS, {}) or {}
    pl = plays(feed, now)
    s, j = mw("GET", "/v1/alerts")
    if s != 200 or not isinstance(j.get("alerts"), list):
        log(f"scout: alert list failed ({s})"); return
    alerts, doc = j["alerts"], jload(guard.LABELS, None)
    if not doc or not doc.get("alerts"):
        log("scout: labels file unreadable; nothing changed"); return
    labels = {a["id"]: a for a in doc["alerts"] if "id" in a}
    hand = {k for k, v in (jload(guard.CEIL, {}) or {}).items() if v.get("hand")}
    adds, rm = step(st, fl, pl, feed.get("built_at"), alerts, labels, hand, now)
    snap, changes = jload(STATE / guard.SNAP, {}) or {}, []
    if live:
        for c in adds:
            lab = create(c, now)
            if not lab:
                continue
            doc["alerts"].append(lab); jsave(guard.LABELS, doc)
            snap[str(lab["id"])] = {"cap": c["cap"], "name": c["name"]}; st["good"][str(lab["id"])] = now
            changes.append(AC.rec(now, "added", why_add(c), lab["id"], c["name"], new=c["cap"], by="scout"))
        for r in rm:
            s, j = mw("DELETE", f"/v1/alerts/{r['id']}")
            if s != 200 or not (j or {}).get("ok"):
                log(f"scout: remove failed for {r['id']}: {s}"); continue
            labels[r["id"]].update(removed=time.strftime("%F %T UTC", time.gmtime(now))); jsave(guard.LABELS, doc)
            snap.pop(str(r["id"]), None); st["good"].pop(str(r["id"]), None)
            changes.append(AC.rec(now, "removed", f"Made automatically, and {'its play has not been recommended' if r['play'] else 'it has not been a good flip'} for 3 days.", r["id"], r["name"], old=r["cap"], by="scout"))
        if changes:
            jsave(STATE / guard.SNAP, snap); AC.add(changes)
    st.update(at=now, mode="live" if live else "watch", flips=fl, would_add=[{k: v for k, v in c.items() if k != "play"} for c in adds], would_remove=rm)
    jsave(ST, st)
    log(f"scout {'live' if live else 'watch'}: {len(fl)} flips qualify, {len(pl)} plays, {len(adds)} to add, {len(rm)} to remove, {len(changes)} done")


if __name__ == "__main__":
    main()
