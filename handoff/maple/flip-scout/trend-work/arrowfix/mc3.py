import sqlite3, sys, json, math
sys.path.insert(0,'/workspace/maple/flip-scout')
import trend
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
now = json.load(open("/workspace/maple/flip-scout/trend-work/arrowfix/sample.json"))["now"]
ids = [r[0] for r in con.execute("select item_id from sales_clean where sold_at>=? group by item_id", (now - 7 * 86400,))]
hits=[]
for iid in ids:
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?", (iid, now - 30 * 86400, now)).fetchall()
    s = trend.stats(rows, now)
    m24, m7 = s["median_24h"], s["median_7d"]
    if m24 and m7 and m24 > trend.CLUSTER_GAP * m7:
        name = con.execute("select name from items where item_id=?", (iid,)).fetchone()
        hits.append((iid, name[0] if name else None, s["sales_24h"], s["sales_7d"], m24, m7, s["median_30d"]))
print(len(hits))
for h in hits: print(h)
