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
    """True when the copy meets every rule. A stat the copy doesn't show counts as 0, as on mesos.watch (Dec 12 2026)."""
    for key, lim in (rules or {}).items():
        v = (stats or {}).get(key)
        if v is None and key == "slots":
            v = slots
        if v is None and key == "slots":
            return False
        v = v or 0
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


def decide(sales: list, held: int, ceiling: int, now: int, start: int, floor: bool = True) -> dict:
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
    if cap < STEP:
        d["hold"] = "too cheap to leave a profit after the fee"
        return d
    if floor and cap < ceiling * FALL:
        d["hold"] = "market fell below half the original limit"
        return d
    d["cap"] = cap
    return d


PLAY_PROFIT = 0.05   # what a play must still make on all the mesos put in when the result sells at its low (p25) price
PLAY_AGE = 86400


def decide_play(play, built_at: int, days: float, held: int, hand_limit, now: int) -> dict:
    """Price limit for an alert that buys the starting copy of a scroll play. The copy isn't resold as it is, so its own
    resale doesn't matter: the limit is what leaves PLAY_PROFIT after scrolls and the fee if the result sells low.
    It follows the plays feed up and down; `hand_limit` is a limit Ryan or Claude set by hand, never exceeded."""
    d = {"cap": None, "hold": None, "n7": 0, "rate": 0.0, "median": None, "held": held, "days": None, "ceiling": 0,
         "drop": None, "ref": None, "assumed": False, "why": None}
    if not play or play.get("label") != "RECOMMEND" or play.get("basis") != "post-patch":
        d["hold"] = "its scroll play is not recommended right now"
        return d
    if now - int(built_at or 0) > PLAY_AGE:
        d["hold"] = "play prices are over a day old"
        return d
    per_wk = float((play.get("end") or {}).get("per_wk") or 0)
    rate = per_wk / 7
    n = round(rate * days)
    d.update(n7=n, rate=round(rate, 3), ceiling=int(play.get("max_buy") or 0))
    if n < MIN_SALES:
        d["hold"] = f"UNKNOWN: the scrolled result has only {n} post-patch sales (< {MIN_SALES})"
        return d
    if not play.get("max_buy") or not play.get("buy"):
        d["hold"] = "no profit if the result sells low"
        return d
    stock = held / rate
    d["days"] = round(stock, 3)
    if stock >= PAUSE_DAYS:
        d["hold"] = f"holding {held} unsold, results sell ~{rate:.1f}/day: paused until stock is under 2 days"
        return d
    spend = play["cash"] - play["buy"]
    raw = ((play["max_buy"] + spend) / (1 + PLAY_PROFIT) - spend) * (1 - MAX_CUT * stock / PAUSE_DAYS)
    if hand_limit:
        raw = min(raw, hand_limit)
    step = STEP if raw >= 50000 else 100
    cap = int(raw // step * step)
    if cap < step:
        d["hold"] = f"too thin: {spend:,} of scrolls leaves under {PLAY_PROFIT:.0%} profit if the result sells low"
        return d
    d["cap"] = cap
    d["why"] = (f"For the play \"{play.get('path')}\": scrolls cost about {spend:,}, and this limit still makes about {PLAY_PROFIT:.0%} if the "
                f"result sells low ({n} post-patch sales of the result). Clean copies go for about {play['buy']:,}."
                + (f" Lowered because you hold {held}." if held else ""))
    return d
