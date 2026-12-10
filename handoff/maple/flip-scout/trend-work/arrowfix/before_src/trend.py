#!/usr/bin/env python3
"""Trend layer for list price and hold advice (dr eggbot 2026-12-07, after the ring miss).

Ryan 2026-12-07 18:1x: the bots priced the Thought Bubble Ring at 2,999,999 off the spot 24h median while it had
been climbing ~5%/day for a week; he listed 3,499,999 and it now clears near 4M. This module looks at where an
item's price is heading, not only where it is now.

Pure helper: callers pass the exact-copy sales they already use ((t, p, seller) rows; research_rules
wash-collapse + typo filter are applied here, so the existing guards carry over). Only rows with t < now are
used, so the same call is honest in a backtest. market.db is never opened here except by supply(), read-only.

Output of trend_call() (one dict per pricing call; every field is logged by log_prediction):
  med24 / med7d / med30d      clean median sale price per window
  slope7 / slope30            per-day log slope of daily medians (0.05 = +5%/day)
  momentum                    med24 / med7d - 1
  spd7, n24                   sales per day (7d), sales in 24h
  sellers24 / sellers7        distinct sellers
  p75_24 / p90_24             recent top-quartile clearing prices (supported: >=3 sellers, no majority)
  supply                      live listings now / 24h ago / change / distinct live sellers (if a db is given)
  events                      patch / maintenance and limited-source flags (patch_dates.json, limited_sources.json)
  ev                          hold-vs-sell expected value: now, hold3, hold7, slot cost per day, best
  list_price, action          SELL | HOLD/RAISE | CUT, with reason and thin flag
"""
from __future__ import annotations

import json
import math
import statistics
import time
from datetime import datetime
from pathlib import Path

import research_rules as rr

HERE = Path(__file__).resolve().parent
DAY = 86400
PRED_LOG = HERE / "predictions.jsonl"
LIMITED_FILE = HERE / "limited_sources.json"

SLOPE_CAP = 0.10        # |per-day slope| used for projection is capped at 10%/day
UPLIFT_CAP = 0.15       # projected list never more than +-15% from the supported recent clearing level
RISE = 0.015            # slope7 >= +1.5%/day (and momentum agrees) = rising
FALL = -0.015           # slope7 <= -1.5%/day (and momentum agrees) = falling
HORIZON_D = 1.5         # list for a sale within ~24-48h: project to the middle, 36h
PERSIST = 0.5           # a trend is assumed to keep half its strength over the hold window (mean reversion)
SLOT_COST_PER_DAY = 40_000   # default net mesos a free shop slot earns per day (Ryan's Nov 23-Dec 7 flips ~ this scale)
PATCH_HAIRCUT = 0.10    # hold EV across a known patch is cut 10% (Dec 9 risk)
W_MOMENTUM = 1.0        # weights of the two signals in the list projection (set from backtest_trend.py signal test)
W_REVERSION = 0.0
HOLD_MARGIN = 0.03      # hold must beat sell-now EV by 3% to be called
MIN_N7 = 5              # below 5 clean sales in 7d the item is THIN: no trend, fall back to the existing price


def _clean(sales, now, days):
    rows, _ = rr.collapse_wash_sales(sales)
    rows = [r for r in rows if now - days * DAY <= r[0] < now and r[1] > 0]   # 0-meso rows would break log()
    return rr.typo_filter_sales(rows)


def _median(rows):
    return int(statistics.median([p for _, p, _ in rows])) if rows else None


def _supported_pct(rows, q):
    """q-percentile of prices walked down to a level backed by >=3 sellers and no single-seller majority."""
    if len(rows) < 5:
        return None
    raw = rr.percentile([p for _, p, _ in rows], q)
    for p in sorted({p for _, p, _ in rows if p <= raw}, reverse=True):
        if rr.level_supported([r for r in rows if r[1] >= p]):
            return int(p)
    return None


def _slope(rows, now, days):
    """Per-day log slope of daily medians (buckets of 24h ending at now), >=3 buckets with >=2 sales."""
    pts = []
    for d in range(days):
        b = [p for t, p, _ in rows if now - (d + 1) * DAY <= t < now - d * DAY]
        if len(b) >= 2:
            pts.append((-d - 0.5, math.log(statistics.median(b))))
    if len(pts) < 3:
        return None
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)
    den = sum((x - mx) ** 2 for x, _ in pts)
    return None if den == 0 else round(sum((x - mx) * (y - my) for x, y in pts) / den, 4)


def _daily(rows, now, days):
    """Daily medians, oldest first: list of (day_index_back, median) for 24h buckets with >=2 sales."""
    out = []
    for d in range(days - 1, -1, -1):
        b = [p for t, p, _ in rows if now - (d + 1) * DAY <= t < now - d * DAY]
        if len(b) >= 2:
            out.append((d, statistics.median(b)))
    return out


def _reversion_beta(daily):
    """Do spikes revert? OLS beta of next-day log return on today's log distance from the trailing
    median of the prior days (up to 14). beta < 0 = deviations revert; ~0 = random walk; > 0 = trends persist."""
    xs, ys = [], []
    for i in range(3, len(daily) - 1):
        prior = [m for _, m in daily[max(0, i - 14):i]]
        xs.append(math.log(daily[i][1] / statistics.median(prior)))
        ys.append(math.log(daily[i + 1][1] / daily[i][1]))
    if len(xs) < 6:
        return None
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return None if den == 0 else round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3)


def stats(sales, now):
    r30 = _clean(sales, now, 30)
    r7 = [r for r in r30 if r[0] >= now - 7 * DAY]
    r24 = rr.typo_filter_sales([r for r in r30 if r[0] >= now - DAY])
    med24, med7, med30 = _median(r24), _median(r7), _median(r30)
    top = r24 if len(r24) >= 5 else [r for r in r30 if r[0] >= now - 3 * DAY]
    mom = round(med24 / med7 - 1, 4) if med24 and med7 else None
    return dict(
        median_24h=med24, median_7d=med7, median_30d=med30,
        trend_7d=_slope(r7, now, 7), trend_30d=_slope(r30, now, 30),
        momentum=mom,
        momentum_rate=round(math.log(1 + mom) / 3.5, 4) if mom is not None and mom > -1 else None,
        dist_from_30d=round(math.log(med24 / med30), 4) if med24 and med30 else None,
        reversion_beta=_reversion_beta(_daily(r30, now, 30)),
        sales_per_day_7d=round(len(r7) / 7.0, 2), sales_24h=len(r24), sales_7d=len(r7),
        sellers_24h=len(rr.distinct_sellers(r24)), sellers_7d=len(rr.distinct_sellers(r7)),
        top_quartile_24h=_supported_pct(top, 0.75), p90_24h=_supported_pct(top, 0.90),
        _r7=r7,
    )


def supply(con, iid, now, match=None, exclude_owner=rr.OUR_IGN, sales_24h=None):
    """Supply side from listings_clean (read-only con): live listings now and 24h ago, new listings in the
    last 24h vs the 24h before (new supply drying up), distinct live sellers, and 24h sell-through.
    match(slots, stats_json) -> bool keeps only the exact copy."""
    rows = con.execute(
        "select owner, slots, stats, first_seen, last_seen from listings_clean where item_id=? and last_seen>=? and first_seen<=?",
        (iid, now - 2 * DAY - 1800, now)).fetchall()
    rows = [r for r in rows if (r[0] or "") != exclude_owner and (match is None or match(r[1], r[2]))]
    live = lambda ts: [r for r in rows if r[3] <= ts and r[4] >= ts - 1800]
    a, b = live(now), live(now - DAY)
    new24 = sum(1 for r in rows if now - DAY <= r[3] <= now)
    new_prev = sum(1 for r in rows if now - 2 * DAY <= r[3] < now - DAY)
    out = dict(listings_live=len(a), listings_24h_ago=len(b), listings_change_24h=len(a) - len(b),
               new_listings_24h=new24, new_listings_prev_24h=new_prev,
               supply_drying=bool(new_prev >= 3 and new24 < 0.7 * new_prev),
               sellers_live=len({r[0] for r in a}))
    if sales_24h is not None:
        out["sell_through_24h"] = round(sales_24h / (sales_24h + len(a)), 3) if (sales_24h + len(a)) else None
    return out


def _load_limited():
    try:
        return json.loads(LIMITED_FILE.read_text()).get("items", {})
    except Exception:
        return {}


def events(iid, now, hold_days=7):
    """Patch / maintenance and limited-source flags. Returns (flags list, patch_in_days or None)."""
    fl, patch_in = [], None
    ps = rr.patch_status(now)
    if ps.get("since_h") is not None and not ps.get("stable"):
        fl.append(f"POST-PATCH: {ps['since_h']:.0f}h since {ps['last']['what'][:40]}, prices settling")
    for ts, u in ps.get("upcoming") or []:
        d = (ts - now) / DAY
        if -1 <= d <= hold_days:
            patch_in = max(0.0, d)
            fl.append(f"PATCH in {max(0.0, d):.1f}d: {u['what'][:40]}")
            break
    src = _load_limited().get(str(iid))
    if src:
        ends = datetime.fromisoformat(src["ends_at"]).timestamp() if src.get("ends_at") else None
        if ends and ends <= now:
            fl.append(f"SUPPLY FIXED: {src['source']} ended")
        elif ends and ends - now <= 14 * DAY:
            fl.append(f"SOURCE ENDS in {(ends - now) / DAY:.1f}d: {src['source']}")
        else:
            fl.append(f"SOURCE OPEN: {src['source']}" + (f" until {src['ends_at'][:10]}" if src.get("ends_at") else ""))
    return fl, patch_in


def _p_clear(rows7, price, factor, days):
    """Chance a unit at `price` clears within `days`: share of the last 7 days' sales at or above the
    price deflated to today's level (price / factor), times sales per day, as a Poisson arrival."""
    if not rows7:
        return 0.0
    rate = sum(1 for _, p, _ in rows7 if p * factor >= price) / 7.0
    return 1 - math.exp(-rate * days)


def momentum_forecast_rate(s):
    """Per-day log rate from momentum: mean of trend_7d, trend_30d and momentum_rate when they agree on
    direction (else 0), capped at SLOPE_CAP."""
    rates = [x for x in (s.get("trend_7d"), s.get("trend_30d"), s.get("momentum_rate")) if x is not None]
    if not rates or min(rates) < 0 < max(rates):
        return 0.0
    return max(-SLOPE_CAP, min(SLOPE_CAP, sum(rates) / len(rates)))


def reversion_forecast(s, days):
    """Expected log change over `days` from mean reversion: per-day beta (only if < 0, i.e. this item's
    spikes have reverted) times today's distance from the 30d median, compounded, capped at full reversion."""
    b, d = s.get("reversion_beta"), s.get("dist_from_30d")
    if b is None or d is None or b >= 0:
        return 0.0
    b = max(-1.0, b)
    return -d * (1 - (1 + b) ** days)


def trend_call(sales, now=None, iid=None, qty=1, cost=0, base_price=None, con=None, match=None,
               slot_cost_per_day=SLOT_COST_PER_DAY, name=None, floor_price=None):
    """One trend-aware pricing call. base_price = the existing pipeline's price (used when THIN);
    floor_price = a price HOLD/RAISE never goes under (the live sheet passes its current price)."""
    now = now or time.time()
    s = stats(sales, now)
    r7 = s.pop("_r7")
    ev_flags, patch_in = events(iid, now) if iid is not None else ([], None)
    sup = None
    if con is not None and iid is not None:
        try:
            sup = supply(con, iid, now, match, sales_24h=s["sales_24h"])
        except Exception as e:  # supply is advisory
            sup = dict(error=str(e))
    out = dict(item_id=iid, name=name, ts=int(now), qty=qty, **s, supply=sup, events=ev_flags)
    be = rr.break_even(cost)
    thin = s["sales_7d"] < MIN_N7 or s["median_24h"] is None and s["median_7d"] is None
    if thin:
        lp = max(int(base_price or 0), be) or None
        out.update(list_price=lp, action="SELL", thin=True, ev=None,
                   reason=f"THIN: {s['sales_7d']} clean sales in 7d, no trend; existing price kept")
        return out
    sl = s["trend_7d"] if s["trend_7d"] is not None else 0.0
    mo = s["momentum"] or 0.0
    sl_eff = momentum_forecast_rate(s)
    rev = reversion_forecast(s, HORIZON_D)   # log change expected from mean reversion (0 unless spikes revert)
    out["forecast_momentum_36h"] = round(sl_eff * HORIZON_D, 4)
    out["forecast_reversion_36h"] = round(rev, 4)
    base = s["top_quartile_24h"] or s["median_24h"] or s["median_7d"]
    f = math.exp(sl_eff * HORIZON_D * W_MOMENTUM + rev * W_REVERSION)
    f = max(1 - UPLIFT_CAP, min(1 + UPLIFT_CAP, f))
    if sl_eff <= FALL:
        action = "CUT"
        lp = (s["median_24h"] or base) * f      # falling: list at the projected median, not the top quartile
    else:
        action = "SELL"
        lp = base * max(1.0, f) if sl_eff >= RISE else base
    lp = max(rr.lucky_list(lp), be)
    # hold-vs-sell EV (net of 3% fee, minus the slot the copy ties up)
    ref = base

    def exp_price(d):
        return ref * math.exp(sl_eff * PERSIST * d)
    ev_now = rr.store_net(lp) * _p_clear(r7, lp, f, 2.0)

    def ev_hold(d):
        px = exp_price(d)
        v = rr.store_net(int(px)) * _p_clear(r7, px, math.exp(sl_eff * PERSIST * d), 2.0) - slot_cost_per_day * d
        if patch_in is not None and patch_in < d:
            v *= (1 - PATCH_HAIRCUT)
        return v
    h3, h7 = ev_hold(3), ev_hold(7)
    best = max((ev_now, "now"), (h3, "hold3"), (h7, "hold7"))
    out["ev"] = dict(now=int(ev_now), hold3=int(h3), hold7=int(h7), exp_price_3d=int(exp_price(3)),
                     exp_price_7d=int(exp_price(7)), p_clear_now_48h=round(_p_clear(r7, lp, f, 2.0), 3),
                     slot_cost_per_day=slot_cost_per_day, best=best[1])
    if action != "CUT" and best[1] != "now" and best[0] > ev_now * (1 + HOLD_MARGIN):
        action = "HOLD/RAISE"
        # list higher instead of sitting idle: the projected price at the best hold horizon
        lp = max(lp, rr.lucky_list(exp_price(3 if best[1] == "hold3" else 7)))
    if action == "HOLD/RAISE" and floor_price:
        lp = max(lp, int(floor_price))
    elif action == "SELL" and sl_eff >= RISE:
        action = "HOLD/RAISE" if s["sales_per_day_7d"] < 6 or (sup or {}).get("supply_drying") else "SELL"
    out.update(list_price=int(lp), action=action, thin=False, slope_used=round(sl_eff, 4),
               reason=(f"{action}: base {int(base):,} ({'top quartile 24h' if s['top_quartile_24h'] else 'median'}), "
                       f"slope7 {sl:+.1%}/d, momentum {mo:+.1%}, trend used {sl_eff:+.1%}/d, dist from 30d median {s['dist_from_30d'] or 0:+.0%}, reversion beta {s['reversion_beta']}, x{f:.3f} over {HORIZON_D * 24:.0f}h"
                       + (f"; events: {'; '.join(ev_flags)}" if ev_flags else "")))
    return out


SELL_BACKTEST = HERE / "trend-work" / "backtest-trend-20261207.json"
_HITS = None


def backtest_hit(action):
    """Backtested hit rate for a sell-side call type (backtest_trend.py: share of Ryan's last-14d sales where
    the call did at least as well as he did). Returns (hit_rate or None, n); None = untested."""
    global _HITS
    if _HITS is None:
        _HITS = {}
        try:
            for r in json.loads(SELL_BACKTEST.read_text())["sales"]:
                if r["verdict"] != "THIN":
                    o = _HITS.setdefault(r["action"], [0, 0])
                    o[0] += 1; o[1] += r["delta"] >= 0
        except Exception:
            pass
    n, w = _HITS.get(action, [0, 0])
    return (round(w / n, 3) if n else None), n


def hit_text(action):
    h, n = backtest_hit(action)
    return f"backtest hit {h:.0%} (n={n})" if h is not None else "backtest hit untested (n=0)"


def log_prediction(call, path=PRED_LOG, key=None, slots=None, source="relist"):
    """Append one pricing call to predictions.jsonl (append-only; scored by score_predictions.py)."""
    rec = {k: v for k, v in call.items() if not k.startswith("_")}
    rec.update(logged_at=int(time.time()), key=sorted((key or {}).items()) if isinstance(key, dict) else key,
               slots=slots, source=source)
    with open(path, "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    return rec


if __name__ == "__main__":
    import argparse
    import sqlite3
    ap = argparse.ArgumentParser(description="Trend call for one item id (flat item-level sales).")
    ap.add_argument("iid", type=int)
    ap.add_argument("--at", type=float, default=None, help="unix ts to evaluate at (backtest)")
    a = ap.parse_args()
    con = sqlite3.connect("file:/workspace/maple/market.db?mode=ro", uri=True)
    now = a.at or time.time()
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?",
                       (a.iid, now - 30 * DAY, now)).fetchall()
    print(json.dumps(trend_call(rows, now, a.iid, con=con), indent=1, default=str))
