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


def comparable(sales: list, rules) -> list:
    """Sales that match the rules, without outliers (> 5x or < 1/5 of the median of the other sales)."""
    m = [s for s in sales if matches(s.get("stats") or {}, s.get("slots"), rules) and (s.get("price") or 0) > 0]
    if len(m) < 3:
        return m
    out = []
    for i, s in enumerate(m):
        med = statistics.median([x["price"] for j, x in enumerate(m) if j != i])
        if med / OUTLIER <= s["price"] <= med * OUTLIER:
            out.append(s)
    return out


def decide(sales: list, held: int, ceiling: int, now: int, start: int) -> dict:
    n = len(sales)
    units = sum(s.get("qty") or 1 for s in sales)
    rate = units / max(1.0, (now - start) / 86400)
    d = {"cap": None, "hold": None, "n7": n, "rate": round(rate, 3), "median": None, "held": held, "days": None, "ceiling": ceiling}
    if n < MIN_SALES:
        d["hold"] = f"UNKNOWN: {n} comparable post-patch sales (< {MIN_SALES})"
        return d
    med = int(statistics.median(s["price"] for s in sales))
    d["median"] = med
    base = med * FEE - max(med * MARGIN_PCT, MARGIN_MIN)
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
