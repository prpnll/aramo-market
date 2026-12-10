import json, sqlite3, sys
sys.path[:0] = ["/workspace/maple/flip-scout", "/workspace/maple", "."]
import research_rules as rr, trend as T, trend_calls as TC
from roster import full_roster as roster, match_fn
con = sqlite3.connect("file:/workspace/maple/market.db?mode=ro", uri=True)
now = con.execute("select max(sold_at) from sales_clean").fetchone()[0]
out = {}
for a in roster():
    iid = a["item_id"]; mf = match_fn(a["rules"])
    sales = sorted((t, p, o) for t, p, o, stj, sl in con.execute("select sold_at, unit_price, owner, stats, slots from sales_clean where item_id=? and sold_at>?", (iid, now - 31 * 86400))
                   if (o or "") != rr.OUR_IGN and p and 0 < p <= rr.MAX_UNIT_PRICE and mf(stj, sl))
    lst = sorted(p for p, f, l, o, stj, sl in con.execute("select unit_price, first_seen, last_seen, owner, stats, slots from listings_clean where item_id=? and last_seen>=?", (iid, now - 1800))
                 if (o or "") != rr.OUR_IGN and mf(stj, sl))
    s = T.stats(sales, now); s.pop("_r7", None)
    med = s.get("median_24h"); spd = s.get("sales_per_day_7d") or 0
    oldc = rr.sales_ceiling(sales, now)
    ceil = (oldc or {}).get("lucky") or (rr.lucky_list(med) if med else None)
    rec = dict(spd=round(spd, 1), med24=med, n_sales=len(sales), live=len(lst), min_ask=lst[0] if lst else None, ask2=lst[1] if len(lst) >= 2 else None,
               list_price=ceil, list_net=rr.store_net(ceil) if ceil else None)
    # highest cap with plain-flip margin >= 3% and 2nd ask exists etc
    if ceil:
        maxbuy = int((rr.store_net(ceil) - 1) / 1.03)
        rec["flip_max_buy_0"] = maxbuy
        rec["flip_max_buy_3"] = int(rr.store_net(ceil) / 1.03 - 1)
    if len(sales) >= 5 and a["cap"]:
        c = TC.buy_call(sales, now, a["cap"], iid=iid, rates={}, supply_override={}, events_override=T.events(iid, now))
        rec["call_at_cap"] = c["call"]; rec["ev_at_cap"] = c.get("ev")
        # dip entry: highest ask that is a DIP_BUY (ask <= med*0.88) & rate>=0
        if med:
            dip_cap = int(med * (1 - TC.DIP))
            cd = TC.buy_call(sales, now, dip_cap, iid=iid, rates={}, supply_override={}, events_override=T.events(iid, now))
            rec["dip_cap"] = dip_cap; rec["call_at_dip_cap"] = cd["call"]
        # plain flip? store_net(ceiling) - cap
        if ceil:
            rec["flip_edge_at_cap"] = rr.store_net(ceil) - a["cap"]
    out[a["id"]] = rec
json.dump(dict(now=now, alerts=out), open("now.json", "w"), indent=1)
import time
print(time.strftime("%m-%d %H:%M", time.localtime(now)))
