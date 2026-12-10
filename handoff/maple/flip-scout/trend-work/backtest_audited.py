#!/usr/bin/env python3
"""AUDITED real-fill rerun of DIP_BUY, BUY_TO_HOLD and OLD_FLIP (cheap flip). dr eggbot, 2026-12-08. Read-only on market.db.
Fixes the leaks found in backtest_realfill.py (variants A/B) and backtest_full.py:
 1. No lookahead on the buy. Listings era: decision AND fill = 2nd-lowest live ask at t (the book at t, nothing later).
    Sales-proxy era (no listings exist): the decision ask = the LAST sale price before t; the fill = the FIRST sale price at or after t
    (within 6h), i.e. what the next real buyer paid, not the 2h min or 2h median that the old harness conditioned the decision on.
 2. Sell side: a unit counts as sold at target only if a sale >= target (any seller) happens at least 1h after t (we must buy, then relist;
    the old sell_sim counted sales from the instant of the buy). Sensitivity k2: needs 2 such sales (queue-priority haircut).
 3. Unsold units are marked to market, never dropped: p25 of the last day's sales of the window (after the lag), else p25 of the window,
    else dumped at 90% of the 24h median at t; all net of the 3% floored fee (store_net = g - floor(3% g); no other fee exists in the code).
    Only trades whose window runs past the end of the data are excluded, and they are counted.
 4. Slots and cash enforced: max 24 open positions (and 17, the free slots at the observed mean shop use of 7), one open position per item,
    and open cost <= 12M. Candidates are taken in decision-time order, DIP then HOLD then flips, best margin first.
Unconstrained (only one-open-per-item) numbers are printed next to the capped ones.
"""
import bisect, json, math, statistics, sys, time, sqlite3
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
FS = HERE.parent
sys.path.insert(0, str(FS)); sys.path.insert(0, str(FS.parent))
import research_rules as rr
import trend as T
import trend_calls as TC

DAY = 86400
LAG = 3600
DB = "file:/workspace/maple/market.db?mode=ro"
KINDS = ("DIP_BUY", "BUY_TO_HOLD", "OLD_FLIP")
PRI = {"DIP_BUY": 0, "BUY_TO_HOLD": 1, "OLD_FLIP": 2}
CASH = 12_000_000


def sell_real(st, sp, t, d, target, med, k=1):
    lo, hi = bisect.bisect_right(st, t + LAG), bisect.bisect_right(st, t + d * DAY)
    win = sp[lo:hi]
    if sum(1 for p in win if p >= target) >= k:
        return rr.store_net(target), "filled"
    lo2 = bisect.bisect_left(st, t + (d - 1) * DAY)
    last = sorted(sp[max(lo2, lo):hi]) or sorted(win)
    if last:
        return rr.store_net(last[len(last) // 4]), "marked"
    return rr.store_net(int(med * 0.9)), "dumped"


def work(args):
    iid, name, start, end, lst0 = args
    con = sqlite3.connect(DB, uri=True)
    sales = sorted((t, p, o) for t, p, o in con.execute("select sold_at, unit_price, owner from sales_clean where item_id=?", (iid,))
                   if (o or "") != rr.OUR_IGN and p is not None and 0 < p <= rr.MAX_UNIT_PRICE)
    st = [x[0] for x in sales]; sp = [x[1] for x in sales]
    lst = [(p, f, l, o) for p, f, l, o in con.execute("select unit_price, first_seen, last_seen, owner from listings_clean where item_id=?", (iid,))
           if (o or "") != rr.OUR_IGN]
    out, open_end = [], 0
    t = start
    while t < end - 2 * DAY:
        i0, i1 = bisect.bisect_left(st, t - DAY), bisect.bisect_left(st, t)
        if i1 - i0 < 5:
            t += DAY / 2; continue
        hist = sales[bisect.bisect_left(st, t - 31 * DAY):i1]
        s = T.stats(hist, t); s.pop("_r7", None)
        med = s["median_24h"]
        if not med:
            t += DAY / 2; continue
        single = False
        if t >= lst0:
            live = sorted(p for p, f, l, _o in lst if f <= t <= l + 1800 and p >= 0.4 * med)
            if not live:
                t += DAY / 2; continue
            ask = fill = live[1] if len(live) >= 2 else live[0]
            single = len(live) == 1
            period = "listings"
            sup = dict(listings_live=len(live), new_listings_24h=sum(1 for _p, f, _l, _o in lst if t - DAY <= f <= t),
                       new_listings_prev_24h=sum(1 for _p, f, _l, _o in lst if t - 2 * DAY <= f < t - DAY),
                       sellers_live=len({o for p, f, l, o in lst if f <= t <= l + 1800}))
            sup["supply_drying"] = bool(sup["new_listings_prev_24h"] >= 3 and sup["new_listings_24h"] < 0.7 * sup["new_listings_prev_24h"])
        else:
            ask = sp[i1 - 1]
            nx = [p for p in sp[i1:bisect.bisect_right(st, t + 6 * 3600)]]
            if ask < 0.4 * med or not nx:
                t += DAY / 2; continue
            fill = nx[0]
            period, sup = "sales-proxy", {}
        ev = T.events(iid, t)
        c = TC.buy_call(hist, t, ask, iid=iid, rates={}, supply_override=sup or {}, events_override=ev)
        todo = []
        if c["call"] in ("DIP_BUY", "BUY_TO_HOLD"):
            todo.append((c["call"], c["days_held"], c["target_price"]))
        oldc = rr.sales_ceiling(hist, t)
        old_lp = (oldc or {}).get("lucky") or rr.lucky_list(med)
        if rr.store_net(old_lp) - ask > 0:
            todo.append(("OLD_FLIP", 2, old_lp))
        for kind, d, target in todo:
            if t + d * DAY > end:
                open_end += 1
                continue
            n1, how1 = sell_real(st, sp, t, d, target, med, 1)
            n2, how2 = sell_real(st, sp, t, d, target, med, 2)
            out.append(dict(kind=kind, iid=iid, name=name, t=t, days=d, ask=ask, fill=fill, target=target, how=how1, how2=how2,
                            profit=n1 - fill, profit_k2=n2 - fill, margin=(rr.store_net(target) - fill) / fill,
                            spd=c.get("sales_per_day_7d") or s["sales_per_day_7d"], period=period, single_ask=single))
        t += DAY / 2
    return out, open_end


def select(cands, thr, cap, cash, margin_min=0.0):
    xs = [c for c in cands if (c["spd"] or 0) >= thr and c["margin"] >= (margin_min if c["kind"] == "OLD_FLIP" else -9)]
    xs.sort(key=lambda c: (c["t"], PRI[c["kind"]], -c["margin"]))
    opn, taken, peak = [], [], 0
    for c in xs:
        opn = [o for o in opn if o[0] > c["t"]]
        if any(o[1] == c["iid"] for o in opn):
            continue
        if cap is not None and len(opn) >= cap:
            continue
        if cash is not None and sum(o[2] for o in opn) + c["fill"] > cash:
            continue
        opn.append((c["t"] + c["days"] * DAY, c["iid"], c["fill"]))
        peak = max(peak, len(opn))
        taken.append(c)
    return taken, peak


def summ(taken, key="profit"):
    res = {}
    for kind in KINDS:
        for per in ("listings", "sales-proxy", "all"):
            ys = [c for c in taken if c["kind"] == kind and (per == "all" or c["period"] == per)]
            n = len(ys); net = int(sum(c[key] for c in ys)); wins = sum(c[key] > 0 for c in ys)
            by = {}
            for c in ys:
                by[c["name"]] = by.get(c["name"], 0) + c[key]
            top = max(by.items(), key=lambda kv: kv[1]) if by else (None, 0)
            res.setdefault(kind, {})[per] = dict(
                n=n, wins=wins, hit=round(wins / n, 3) if n else None, net=net, per_trade=int(net / n) if n else None,
                filled=sum(c["how"] == "filled" for c in ys), marked=sum(c["how"] == "marked" for c in ys), dumped=sum(c["how"] == "dumped" for c in ys),
                items=len(by), top_item=top[0], top_item_net=int(top[1]), net_ex_top=int(net - top[1]),
                worst=int(min((c[key] for c in ys), default=0)), single_ask=sum(c["single_ask"] for c in ys), n_lt10=bool(n < 10))
    return res


def main():
    con = sqlite3.connect(DB, uri=True)
    end = con.execute("select max(sold_at) from sales_clean").fetchone()[0]
    lst0 = con.execute("select min(first_seen) from listings_clean").fetchone()[0]
    start = time.mktime(time.strptime("2026-10-31 09:00", "%Y-%m-%d %H:%M"))
    items = con.execute("select s.item_id, i.name from sales_clean s join items i on i.item_id=s.item_id where i.category not in ('equips','weapons') "
                        "and ifnull(i.is_nx,0)=0 group by s.item_id having count(*) >= 300").fetchall()
    with Pool(6) as pool:
        res = pool.map(work, [(i, n, start, end, lst0) for i, n in items], chunksize=1)
    cands = [c for r in res for c in r[0]]
    open_end = sum(r[1] for r in res)
    out = dict(items=len(items), history_to=time.strftime("%Y-%m-%d %H:%M", time.localtime(end)),
               listings_from=time.strftime("%Y-%m-%d %H:%M", time.localtime(lst0)), excluded_open_at_data_end=open_end, runs={})
    modes = {"unconstrained": (None, None, 0.0), "cap24+12M": (24, CASH, 0.0), "cap17+12M": (17, CASH, 0.0), "cap24+12M, flips margin>=3%": (24, CASH, 0.03)}
    for thr in (10, 20):
        for mname, (cap, cash, mm) in modes.items():
            taken, peak = select(cands, thr, cap, cash, mm)
            out["runs"][f"{thr}|{mname}"] = dict(peak_open=peak, selected=len(taken), k1=summ(taken, "profit"), k2=summ(taken, "profit_k2"))
    (HERE / "realfill-dip-hold-audited.json").write_text(json.dumps(dict(out, trades=cands), default=str))
    L = [f"AUDITED REAL-FILL (dr eggbot, 2026-12-08). {out['items']} items, data to {out['history_to']}, listings from {out['listings_from']}. {open_end} calls excluded because their window runs past the data end.",
         "listings era: decision+fill = 2nd-lowest live ask at t. sales-proxy era: decision ask = last sale before t, fill = first sale after t. Sell needs a sale >= target >=1h after t (k1) or two (k2). Unsold marked to market (fee 3% floored).",
         "Slots: one open per item; cap = max open positions; cash cap 12M. peak = max open at once."]
    for key, r in out["runs"].items():
        L.append(f"== cutoff/mode {key}   selected={r['selected']} peak_open={r['peak_open']}")
        for kk in ("k1", "k2"):
            for kind, per in r[kk].items():
                for p, x in per.items():
                    if x["n"] == 0:
                        continue
                    L.append(f"  [{kk}] {kind:11s} {p:11s} n={x['n']:4d} wins={x['wins']:4d} hit={x['hit']} net={x['net']:+,} per={x['per_trade']:+,} ex-top={x['net_ex_top']:+,} "
                             f"({x['top_item']}) worst={x['worst']:+,} filled/marked/dumped={x['filled']}/{x['marked']}/{x['dumped']} items={x['items']}{' n<10' if x['n_lt10'] else ''}")
    (HERE / "realfill-dip-hold-audited.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
