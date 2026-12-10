#!/usr/bin/env python3
"""Analysis only: re-evaluate the 100-alert roster against the new buy rules. Reads market.db read-only and local files; writes only
trend-work/alert-reeval.json. Changes nothing in alerts/."""
import json, sys, time, math, sqlite3, statistics
sys.path[:0] = ["/workspace/maple/flip-scout", "/workspace/maple"]
import os
import research_rules as rr, trend as T, trend_calls as TC
DAY = 86400
con = sqlite3.connect("file:/workspace/maple/market.db?mode=ro", uri=True)
now = con.execute("select max(sold_at) from sales_clean").fetchone()[0]
ros = json.load(open("trend-work/alert-roster-current.json"))
snap = {a["id"]: a for a in json.load(open("/workspace/maple/alerts/backups_20261207/alerts-live-pre-am32-swap.json"))["alerts"]}
rates = TC.load_hit_rates()
EV = ([], None)
SLOT = 0 if os.environ.get("SLOT0") else T.SLOT_COST_PER_DAY
OUTF = "trend-work/alert-reeval-slot0.json" if os.environ.get("SLOT0") else "trend-work/alert-reeval.json"


def norm(stj):
    try: st = json.loads(stj) if stj else {}
    except Exception: st = {}
    return frozenset((k, v) for k, v in st.items() if k != "slots" and isinstance(v, (int, float)) and v != 0)


def sales_for(a):
    iid = a["item_id"]; rules = a.get("rules") or {}
    rows = con.execute("select sold_at, unit_price, owner, slots, stats from sales_clean where item_id=? and sold_at>?", (iid, now - 31 * DAY)).fetchall()
    rows = [r for r in rows if (r[2] or "") != rr.OUR_IGN and r[1] and r[1] > 0]
    if rules:
        want = frozenset((k, (v.get("min") if "min" in v else v.get("max"))) for k, v in rules.items() if k != "slots" and (v.get("min") or v.get("max")))
        sl = (rules.get("slots") or {}).get("min")
        rows = [r for r in rows if norm(r[4]) == want and (sl is None or r[3] == sl)]
    else:
        rows = [r for r in rows if not norm(r[4])]
    return sorted((t, p, o) for t, p, o, *_ in rows)


def call_at(sales, ask, iid):
    return TC.buy_call(sales, now, ask, iid=iid, rates={**rates, "BUY_TO_HOLD": rates.get("BUY_TO_HOLD", {}), "DIP_BUY": rates.get("DIP_BUY", {})}, events_override=EV, slot_cost_per_day=SLOT)


out = []
for a in ros:
    cap = (snap.get(a["id"]) or {}).get("max_price") or a["cap"]
    rec = dict(id=a["id"], item_id=a["item_id"], name=a["name"], label=a["label"], program=a["program"], cap=cap, rules=a.get("rules"))
    if a["label"] in ("[personal]",):
        rec.update(verdict="KEEP", why="Ryan's personal buy; not a profit alert, not in the buy-call rules")
        out.append(rec); continue
    s = sales_for(a)
    if len(s) < T.MIN_N7:
        rec.update(verdict="DROP", why=f"only {len(s)} same-roll sales in 30d; thin, not forecastable", spd=0)
        out.append(rec); continue
    c = call_at(s, cap, a["item_id"])
    st = T.stats(s, now); st.pop("_r7", None)
    spd = st.get("sales_per_day_7d") or 0
    rec.update(spd=round(spd, 1), med24=st.get("median_24h"), med7=st.get("median_7d"), n24=st.get("sales_24h"),
               rate_wk=c.get("half_momentum_rate") and round(c["half_momentum_rate"] * 7, 3), call_at_cap=c.get("call"))
    if rr.is_thin(spd):
        rec.update(verdict="DROP", why=f"thin: {spd:.0f} same-roll sales/day (<{rr.THIN_MIN_SALES_PER_DAY}); not forecastable and thin items are excluded from buy lists")
    elif c["call"] == "SKIP_FALLING":
        rec.update(verdict="DROP", why=f"falling ({(c.get('half_momentum_rate') or 0) * 7:+.0%}/wk); falling books are skipped; momentum direction is right ~66% for 1-3 days")
    elif c["call"] in ("DIP_BUY", "BUY_TO_HOLD") and (c.get("ev") or 0) > 0:
        rec.update(verdict="KEEP", why=f"cap sits inside a {c['call']} zone (EV {c['ev']:+,} after fee, {spd:.0f}/day, {(c.get('half_momentum_rate') or 0) * 7:+.0%}/wk)")
    else:
        # find the highest cap that would be a DIP_BUY / BUY_TO_HOLD
        new = None
        for k in range(1, 61):
            p = int(cap * (1 - k / 100))
            if p <= 0: break
            cc = call_at(s, p, a["item_id"])
            if cc["call"] in ("DIP_BUY", "BUY_TO_HOLD") and (cc.get("ev") or 0) > 0:
                new = (p, cc["call"], cc["ev"]); break
        if new:
            rec.update(verdict="CHANGE", new_cap=new[0], why=f"cap is a plain flip price ({c['call']} at cap); lower to {new[0]:,} (a {new[1]} entry, EV {new[2]:+,}); {spd:.0f}/day, {(c.get('half_momentum_rate') or 0) * 7:+.0%}/wk")
        else:
            rec.update(verdict="DROP", why=f"no cap within 60% of current gives a dip or hold buy ({c['call']} at cap); nothing to catch")
    out.append(rec)
json.dump(dict(now=now, alerts=out), open(OUTF, "w"), indent=1)
import collections
print(collections.Counter(r["verdict"] for r in out))
print(collections.Counter((r["program"] or r["label"], r["verdict"]) for r in out))
