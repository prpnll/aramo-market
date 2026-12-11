"""Alert guard pricing rules (spec docs/superpowers/specs/2026-12-10-alert-guard-design.md). Pure functions, no I/O.

A sale is {"t", "price", "qty", "stats", "slots", "owner"}. decide() turns the comparable sales of one alert, Ryan's unsold
units and the alert's ceiling into a price limit or a hold reason.
"""
from __future__ import annotations
import statistics

FEE = 0.97
MIN_SALES = 5
PAUSE_DAYS = 2.0
MAX_CUT = 0.25
MARGIN_PCT = 0.10
MARGIN_MIN = 20000
FALL = 0.5
FALL_HOLD = 0.03
TREND_DAYS = 3.0
DAY = 86400
STEP = 1000
OUTLIER = 5


def matches(stats: dict, slots, rules) -> bool:
    """True when the copy meets every rule. A rule key the copy doesn't have means no match."""
    for key, lim in (rules or {}).items():
        v = (stats or {}).get(key)
        if v is None and key == "slots":
            v = slots
        if v is None:
            return False
        if "min" in lim and v < lim["min"]:
            return False
        if "max" in lim and v > lim["max"]:
            return False
    return True


def price_rules(rules):
    """For pricing, a rule with only a minimum is read as exactly that value: higher copies sell for much more."""
    if rules is None:
        return None
    return {k: ({"min": v["min"], "max": v["min"]} if "min" in v and "max" not in v else dict(v)) for k, v in rules.items()}


def trend(sales: list, now: int):
    """Price drop per day from the window median to the last-24h median, or None when there is too little history."""
    recent = [s for s in sales if s["t"] >= now - DAY]
    if len(recent) < 3 or not sales:
        return None
    gap = (sum(s["t"] for s in recent) / len(recent) - sum(s["t"] for s in sales) / len(sales)) / DAY
    if gap < 1:
        return None
    m24 = statistics.median(s["price"] for s in recent)
    m7 = statistics.median(s["price"] for s in sales)
    return 1 - (m24 / m7) ** (1 / gap)


def comparable(sales: list, rules) -> list:
    """Sales that match the rules, without outliers (> 5x or < 1/5 of the median of the other sales)."""
    m = [s for s in sales if matches(s.get("stats") or {}, s.get("slots"), rules) and (s.get("price") or 0) > 0]
    if len(m) < 3:
        return m
    out, whole = [], statistics.median(x["price"] for x in m)
    for i, s in enumerate(m):
        # leave-one-out median for small sets; with 20+ sales one sale barely moves the median, so use the whole median
        med = statistics.median([x["price"] for j, x in enumerate(m) if j != i]) if len(m) < 20 else whole
        if med / OUTLIER <= s["price"] <= med * OUTLIER:
            out.append(s)
    return out


def decide(sales: list, held: int, ceiling: int, now: int, start: int) -> dict:
    n = len(sales)
    units = sum(s.get("qty") or 1 for s in sales)
    rate = units / max(1.0, (now - start) / 86400)
    d = {"cap": None, "hold": None, "n7": n, "rate": round(rate, 3), "median": None, "held": held, "days": None, "ceiling": ceiling, "drop": None, "ref": None, "assumed": False}
    if n < MIN_SALES:
        d["hold"] = f"UNKNOWN: {n} comparable post-patch sales (< {MIN_SALES})"
        return d
    med = int(statistics.median(s["price"] for s in sales))
    d["median"] = med
    drop = trend(sales, now)
    d["drop"] = None if drop is None else round(drop, 4)
    span = (now - start) / DAY
    if drop is None and span < TREND_DAYS:  # trend not visible yet: price as if falling at the most the guard tolerates
        drop, d["drop"], d["assumed"] = FALL_HOLD, FALL_HOLD, True  # (Ryan, Dec 11 2026: alerts must be managed now)
    if drop is not None and drop > FALL_HOLD:
        d["hold"] = f"market falling ~{drop * 100:.0f}%/day"
        return d
    recent = [s["price"] for s in sales if s["t"] >= now - DAY]
    ref = statistics.median(recent) if len(recent) >= 3 else med
    d["ref"] = int(ref)
    resell = max(0.5, (held + 1) / rate) if rate > 0 else float("inf")
    expected = ref * (1 - max(0.0, drop or 0.0)) ** resell
    base = expected * FEE - max(expected * MARGIN_PCT, MARGIN_MIN)
    days = held / rate if rate > 0 else float("inf")
    d["days"] = round(days, 3)
    if days >= PAUSE_DAYS:
        d["hold"] = f"holding {held} unsold, market sells ~{rate:.1f}/day: paused until stock is under 2 days"
        return d
    cap = min(base * (1 - MAX_CUT * days / PAUSE_DAYS), ceiling)
    cap = int(cap // STEP * STEP)
    if cap < ceiling * FALL:
        d["hold"] = "market fell below half the original limit"
        return d
    d["cap"] = cap
    return d
