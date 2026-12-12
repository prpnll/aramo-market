"""Flip scout (spec docs/superpowers/specs/2026-12-12-alert-scout-design.md): finds exact copies worth an alert. Pure functions, no I/O.

One market = one item with the same stats and slots left. A market qualifies when it sells often enough to price, resells
above the guard's own limit, and copies at or under that limit stayed up long enough for Ryan to reach them.
A sale is {"t", "price", "qty", "stats", "slots", "owner", "shop", "tts"} (tts: seconds it was listed before it sold, or None).
"""
from __future__ import annotations
import json, statistics
from collections import defaultdict

from guard_price import DAY, FEE, comparable, decide

WINDOW = 2 * 86400     # sales looked at (chosen on Dec 1-4, checked on Dec 4-7 2026: see the spec)
REACH = 300            # a deal counts only if it stayed up this long: the alert has to arrive and Ryan has to walk there
MIN_N = 12             # sales of the exact copy in the window
MIN_SELLERS = 5        # different shops, so one shop can't make the price
MIN_PER_DAY = 4.0      # sales a day: it has to resell fast
MIN_DEALS = 2          # reachable deals seen in the window
MIN_GAIN = 25000       # profit per flip after the fee, at the low resale price
MAX_RULES = 6          # mesos.watch limit


def flippable(item_id: int, gear) -> bool:
    """Scrolls, throwing stars, and real gear (`gear`: ids in the equip_rolls table). NX is out: some of it trades only once."""
    return item_id // 10000 in (204, 205, 207) or item_id in gear


def rules_for(stats: dict, varying: set):
    """mesos.watch rules that admit only this exact copy: every stat that differs between copies of the item is pinned."""
    if not stats:
        return None
    r = {}
    for k in sorted(varying | {"slots"}):
        v = int(stats.get(k) or 0)
        r[k] = {"min": v, "max": v} if v else {"max": 0}
    return r if len(r) <= MAX_RULES else False


def p25(xs: list) -> float:
    xs = sorted(xs)
    return xs[(len(xs) - 1) // 4]


def markets(sales: list) -> list:
    """[(rules, sales of that exact copy)] for one item's sales."""
    by, seen = defaultdict(list), defaultdict(set)
    for s in sales:
        by[tuple(sorted((s.get("stats") or {}).items()))].append(s)
    for key in by:
        for k, v in key:
            seen[k].add(v)
    varying = {k for k, vs in seen.items() if len(vs) > 1 or any(k not in dict(key) for key in by)}
    out = []
    for key, ss in by.items():
        r = rules_for(dict(key), varying)
        if r is not False:
            out.append((r, ss))
    return out


def judge(sales: list, now: int, start: int, bankroll_cap: int):
    """A candidate dict when this market is worth an alert, else None."""
    if len(sales) < MIN_N:
        return None
    good = comparable(sales, None)
    if len(good) < MIN_N or len({s.get("shop") or s.get("owner") for s in good}) < MIN_SELLERS:
        return None
    days = max(1.0, (now - start) / DAY)
    if len(good) / days < MIN_PER_DAY:
        return None
    d = decide(good, 0, bankroll_cap, now, start, floor=False)
    if d["cap"] is None:
        return None
    low = p25([s["price"] for s in good])                      # resale if Ryan has to undercut
    deals = [s for s in good if s["price"] <= d["cap"] and (s.get("tts") or 0) >= REACH]
    if len(deals) < MIN_DEALS:
        return None
    paid = statistics.mean(s["price"] for s in deals)
    gain = low * FEE - paid
    if gain < MIN_GAIN or gain / paid < 0.05:
        return None
    per_day = len(deals) / days
    return {"cap": d["cap"], "ref": d["ref"], "low": int(low), "n": len(good), "rate": round(len(good) / days, 1), "deals": len(deals),
            "per_day": round(per_day, 2), "gain": int(gain), "paid": int(paid), "score": int(gain * min(per_day, len(good) / days / 4))}
