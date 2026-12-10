#!/usr/bin/env python3
"""Alert re-audit simulation (dr eggbot 2026-12-08). Read-only on market.db and alerts/. Same audited real-fill method as
../backtest_audited.py, but for ONE alert (item + exact roll) and with the decision ask = the 2nd-lowest live ask at t (listings era,
from Nov 25 23:51). The buy pays min(alert cap, decision ask): an alert only fires at or under its cap, and the alert is what makes Ryan look.
Sell: 2-day hold, list at the cheap-flip ceiling (lucky of the p75 ceiling) if store_net(ceiling) > ask else lucky of the 24h median; sold at
target only if a sale >= target at least 1h after t; else marked to market (p25 of last day), else dumped at 90% of the 24h median. 3% floored fee.
Strict sell: two sales >= target needed (k2). One open position per alert."""
import bisect, json, statistics, sqlite3, sys, time
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
FS = HERE.parent.parent
sys.path.insert(0, str(FS)); sys.path.insert(0, str(FS.parent)); sys.path.insert(0, str(HERE))
import research_rules as rr
import trend as T
import trend_calls as TC
from roster import full_roster as roster, match_fn

DAY = 86400; LAG = 3600
DB = "file:/workspace/maple/market.db?mode=ro"
GRID = [1 - k / 100 for k in range(0, 81, 2)] + [0.15, 0.12, 0.1]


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


def work(a):
    con = sqlite3.connect(DB, uri=True)
    iid = a["item_id"]; mf = match_fn(a["rules"])
    sales = sorted((t, p, o) for t, p, o, stj, sl in con.execute("select sold_at, unit_price, owner, stats, slots from sales_clean where item_id=?", (iid,))
                   if (o or "") != rr.OUR_IGN and p is not None and 0 < p <= rr.MAX_UNIT_PRICE and mf(stj, sl))
    st = [x[0] for x in sales]; sp = [x[1] for x in sales]
    lst = [(p, f, l, o) for p, f, l, o, stj, sl in con.execute("select unit_price, first_seen, last_seen, owner, stats, slots from listings_clean where item_id=?", (iid,))
           if (o or "") != rr.OUR_IGN and mf(stj, sl)]
    end = a["_end"]; lst0 = a["_lst0"]
    start = time.mktime(time.strptime("2026-11-26 09:00", "%Y-%m-%d %H:%M"))
    dec = []
    ev = sorted(f for p, f, l, _o in lst if lst0 <= f <= end - 2 * DAY)
    last_t = None
    for t in ev:
        if last_t is not None and t - last_t < 3600:
            continue
        i0, i1 = bisect.bisect_left(st, t - DAY), bisect.bisect_left(st, t)
        if i1 - i0 < 5:
            continue
        hist = sales[bisect.bisect_left(st, t - 31 * DAY):i1]
        s = T.stats(hist, t); s.pop("_r7", None)
        med = s["median_24h"]
        if not med:
            continue
        live = sorted(p for p, f, l, _o in lst if f <= t <= l + 1800 and p >= 0.4 * med)
        if len(live) < 2:
            continue
        last_t = t
        ask2 = live[1]
        oldc = rr.sales_ceiling(hist, t)
        old_lp = (oldc or {}).get("lucky") or rr.lucky_list(med)
        target = old_lp if rr.store_net(old_lp) - ask2 > 0 else rr.lucky_list(med)
        n1, how1 = sell_real(st, sp, t, 2, target, med, 1)
        n2, _ = sell_real(st, sp, t, 2, target, med, 2)
        c = TC.buy_call(hist, t, ask2, iid=iid, rates={}, supply_override={}, events_override=T.events(iid, t))
        dec.append(dict(t=t, ask2=ask2, min_ask=live[0], target=target, tnet=rr.store_net(target), net1=n1, net2=n2, how=how1, call=c["call"], spd=s["sales_per_day_7d"]))
    return a["id"], dec


def grid_eval(dec, cap):
    out = {}
    for g in GRID:
        thr = cap * g
        open_until = 0; n = w = 0; net = net2 = 0; calls = {}
        for d in dec:
            if d["ask2"] > thr:
                continue
            if d["t"] < open_until:
                continue
            open_until = d["t"] + 2 * DAY
            fill = min(cap, d["ask2"]) if g >= 1 else min(thr, d["ask2"])
            p = d["net1"] - fill; p2 = d["net2"] - fill
            n += 1; w += p > 0; net += p; net2 += p2
            calls[d["call"]] = calls.get(d["call"], 0) + 1
        out[round(g, 2)] = dict(cap=int(thr), n=n, wins=w, net=int(net), net_k2=int(net2), per=int(net / n) if n else None, calls=calls)
    return out


def main():
    con = sqlite3.connect(DB, uri=True)
    end = con.execute("select max(sold_at) from sales_clean").fetchone()[0]
    lst0 = con.execute("select min(first_seen) from listings_clean").fetchone()[0]
    ros = roster()
    for a in ros:
        a["_end"] = end; a["_lst0"] = lst0
    with Pool(6) as pool:
        res = dict(pool.map(work, ros, chunksize=1))
    out = {}
    for a in ros:
        dec = res[a["id"]]
        out[a["id"]] = dict(decisions=len(dec), grid=grid_eval(dec, a["cap"] or statistics.median([d["ask2"] for d in dec] or [1])), dec=dec)
    json.dump(dict(end=end, lst0=lst0, alerts=out), open(HERE / "sim.json", "w"))
    print("done", len(out))


if __name__ == "__main__":
    main()
