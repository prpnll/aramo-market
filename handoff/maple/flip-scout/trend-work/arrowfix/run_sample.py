import sqlite3, json, sys
SRC = sys.argv[1]; OUT = sys.argv[2]
sys.path.insert(0, SRC)
import trend
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
S = json.load(open("/workspace/maple/flip-scout/trend-work/arrowfix/sample.json"))
now = S["now"]
res = {}
for iid, name in S["items"]:
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?",
                       (iid, now - 30 * trend.DAY, now)).fetchall()
    c = trend.trend_call(rows, now, iid, con=con)
    ev = c.get("ev") or {}
    res[str(iid)] = dict(name=name, median_24h=c.get("median_24h"), median_7d=c.get("median_7d"), median_30d=c.get("median_30d"),
        trend_7d=c.get("trend_7d"), trend_30d=c.get("trend_30d"), momentum=c.get("momentum"),
        sales_7d=c.get("sales_7d"), list_price=c.get("list_price"), action=c.get("action"), thin=c.get("thin"),
        ev_now=ev.get("now"), ev_hold3=ev.get("hold3"), ev_hold7=ev.get("hold7"), ev_best=ev.get("best"))
json.dump(res, open(OUT, "w"), indent=1)
for k, v in res.items():
    print(k, v["name"], "| med24", v["median_24h"], "med7", v["median_7d"], "| slope7", v["trend_7d"], "mom", v["momentum"],
          "| list", v["list_price"], v["action"], "| EV now", v["ev_now"], "h3", v["ev_hold3"], "h7", v["ev_hold7"])
