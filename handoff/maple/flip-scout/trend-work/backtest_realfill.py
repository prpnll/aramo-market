#!/usr/bin/env python3
"""Real-fill rerun of DIP_BUY and BUY_TO_HOLD at thin cutoffs 10 and 20/day (dr eggbot, 2026-12-08; read-only on market.db).
Same history, universe, decisions (09:00/21:00 from Oct 31), call logic, sell sim and 3% floored fee as backtest_full.py.
Only the BUY FILL changes, using the backtest_loose.py 'realistic fill' method:
  listings era (from 2026-11-25 23:51): 2nd-lowest live non-Aramo ask (>=40% of 24h median). If only 1 live ask: the single ask (flagged single_ask).
  sales-proxy era (before listings): median price of sales in the 2h after the decision (full_backtest used the MIN sale, which is hindsight).
Variant A (same entries): the call is made at the min fill like backtest_full, profit measured at the realistic fill (loose-retest method). Also OLD_FLIP (cheap-flip rule: store_net(p75 ceiling) > ask, 2-day hold).
Variant B (re-decided): the call is re-made with the realistic fill as the ask, so a trade that stops clearing the rules drops out.
Slot cost: flat 40k/day x days held (what net_after_slot means in full-backtest) AND 0 (full_only: shop never observed at 24/24).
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
from backtest_buys import sell_sim

DAY = 86400
DB = "file:/workspace/maple/market.db?mode=ro"
KINDS = ("DIP_BUY", "BUY_TO_HOLD", "OLD_FLIP")


def work(args):
    iid, name, start, end, lst0 = args
    con = sqlite3.connect(DB, uri=True)
    sales = sorted((t, p, o) for t, p, o in con.execute("select sold_at, unit_price, owner from sales_clean where item_id=?", (iid,))
                   if (o or "") != rr.OUR_IGN and p is not None and 0 < p <= rr.MAX_UNIT_PRICE)
    st = [x[0] for x in sales]; sp = [x[1] for x in sales]
    lst = [(p, f, l, o) for p, f, l, o in con.execute("select unit_price, first_seen, last_seen, owner from listings_clean where item_id=?", (iid,))
           if (o or "") != rr.OUR_IGN]
    out = []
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
            live = [p for p, f, l, _o in lst if f <= t <= l + 1800 and p >= 0.4 * med]
            ask, period = (min(live) if live else None), "listings"
            sup = None
            if live:
                sup = dict(listings_live=len(live), new_listings_24h=sum(1 for _p, f, _l, _o in lst if t - DAY <= f <= t),
                           new_listings_prev_24h=sum(1 for _p, f, _l, _o in lst if t - 2 * DAY <= f < t - DAY),
                           sellers_live=len({o for p, f, l, o in lst if f <= t <= l + 1800}))
                sup["supply_drying"] = bool(sup["new_listings_prev_24h"] >= 3 and sup["new_listings_24h"] < 0.7 * sup["new_listings_prev_24h"])
            ask_real = sorted(live)[1] if len(live) >= 2 else ask
            single = len(live) == 1
        else:
            nxt = [p for p in sp[i1:bisect.bisect_right(st, t + 7200)] if p >= 0.4 * med]
            ask, period, sup = (min(nxt) if nxt else None), "sales-proxy", {}
            ask_real = int(statistics.median(nxt)) if nxt else None
        if ask is None or ask_real is None:
            t += DAY / 2; continue
        ev = T.events(iid, t)
        c = TC.buy_call(hist, t, ask, iid=iid, rates={}, supply_override=sup or {}, events_override=ev)
        c2 = c if ask_real == ask else TC.buy_call(hist, t, ask_real, iid=iid, rates={}, supply_override=sup or {}, events_override=ev)
        spd0 = s["sales_per_day_7d"]
        oldc = rr.sales_ceiling(hist, t)
        old_lp = (oldc or {}).get("lucky") or rr.lucky_list(med)
        for variant, cc in (("A", c), ("B", c2)):
            ask_dec = ask if variant == "A" else ask_real
            todo = []
            if cc["call"] in ("DIP_BUY", "BUY_TO_HOLD"):
                todo.append((cc["call"], cc["days_held"], cc["target_price"]))
            if rr.store_net(old_lp) - ask_dec > 0:
                todo.append(("OLD_FLIP", 2, old_lp))
            for kind, d, target in todo:
                if t + d * DAY > end:
                    continue
                proceeds, filled = sell_sim(st, sp, t, d, target)
                if proceeds is None:
                    continue
                out.append(dict(variant=variant, kind=kind, iid=iid, name=name, t=t, days=d, ask_min=ask, ask_real=ask_real,
                                target=target, filled=filled, profit_min=proceeds - ask, profit=proceeds - ask_real,
                                slot_net=proceeds - ask_real - d * T.SLOT_COST_PER_DAY,
                                spd=cc.get("sales_per_day_7d") or spd0, period=period, single_ask=single))
        t += DAY / 2
    return out


def summarize(cands, thr, variant):
    xs, open_until = [], {}
    for c in sorted((c for c in cands if c["variant"] == variant), key=lambda c: c["t"]):
        if (c["spd"] or 0) < thr:
            continue
        k = (c["iid"], c["kind"])
        if c["t"] < open_until.get(k, 0):
            continue
        open_until[k] = c["t"] + c["days"] * DAY
        xs.append(c)
    res = {}
    for kind in KINDS:
        for per in ("sales-proxy", "listings", "all"):
            ys = [c for c in xs if c["kind"] == kind and (per == "all" or c["period"] == per)]
            n = len(ys)
            wins = sum(c["profit"] > 0 for c in ys)
            net = int(sum(c["profit"] for c in ys))
            byitem = {}
            for c in ys:
                byitem[c["name"]] = byitem.get(c["name"], 0) + c["profit"]
            worst = min(ys, key=lambda c: c["profit"]) if ys else None
            res.setdefault(kind, {})[per] = dict(
                n=n, wins=wins, hit=round(wins / n, 3) if n else None, net=net,
                net_flat40k_slot=int(sum(c["slot_net"] for c in ys)),
                net_at_min_fill=int(sum(c["profit_min"] for c in ys)),
                per_trade=int(net / n) if n else None,
                items=len(byitem),
                top_item=(max(byitem.items(), key=lambda kv: kv[1])[0] if byitem else None),
                top_item_net=int(max(byitem.values())) if byitem else None,
                net_without_top_item=int(net - max(byitem.values())) if byitem else None,
                worst=(dict(name=worst["name"], net=int(worst["profit"])) if worst else None),
                single_ask_entries=sum(1 for c in ys if c["single_ask"]),
                too_small=bool(n < 10))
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
    cands = [c for r in res for c in r]
    out = dict(items=len(items), history_to=time.strftime("%Y-%m-%d %H:%M", time.localtime(end)),
               listings_from=time.strftime("%Y-%m-%d %H:%M", time.localtime(lst0)),
               method="2nd-lowest live ask (listings era) / median next-2h sale (sales-proxy era); see docstring",
               variants={v: {str(thr): summarize(cands, thr, v) for thr in (10, 20)} for v in ("A", "B")})
    (HERE / "realfill-dip-hold.json").write_text(json.dumps(dict(out, trades=cands), default=str))
    lines = [f"REAL-FILL rerun DIP_BUY / BUY_TO_HOLD (dr eggbot, 2026-12-08). {out['items']} items, history to {out['history_to']}, listings from {out['listings_from']}.",
             "Fill: listings era = 2nd-lowest live ask; sales-proxy era = median sale of the next 2h (full-backtest used the MIN, hindsight). 3% floored fee.",
             "A = same entries as full-backtest, profit at the realistic fill (loose-retest method). B = call re-decided at the realistic fill.",
             "net = no slot cost (shop never seen at 24/24); flat40k = minus 40k/day held; min-fill = what full-backtest printed for the same entries."]
    for v in ("A", "B"):
        for thr in ("10", "20"):
            lines.append(f"== variant {v}, thin cutoff {thr}/day")
            for kind, per in out["variants"][v][thr].items():
                for p, x in per.items():
                    lines.append(f"  {kind:11s} {p:11s} n={x['n']:3d} wins={x['wins']:3d} hit={x['hit']} net={x['net']:+,} flat40k={x['net_flat40k_slot']:+,} min-fill={x['net_at_min_fill']:+,} "
                                 f"items={x['items']} top={x['top_item']}({x['top_item_net']}) ex-top={x['net_without_top_item']} worst={x['worst']} single-ask={x['single_ask_entries']}{' TOO-SMALL(n<10)' if x['too_small'] else ''}")
    (HERE / "realfill-dip-hold.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
