import sqlite3, sys, json, math, statistics
sys.path.insert(0,'/workspace/maple/flip-scout')
import trend
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
now = json.load(open("/workspace/maple/flip-scout/trend-work/arrowfix/sample.json"))["now"]
ids = [r[0] for r in con.execute("select item_id from sales_clean where sold_at>=? group by item_id", (now - 7 * 86400,))]
hits=[]
for iid in ids:
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?", (iid, now - 30 * 86400, now)).fetchall()
    info={}
    r30 = trend._clean(rows, now, 30, info)
    r7 = [r for r in r30 if r[0] >= now - 7 * trend.DAY]
    r24 = [r for r in r30 if r[0] >= now - trend.DAY]
    r3 = [r for r in r30 if r[0] >= now - 3 * trend.DAY]
    if len(r24) <= 5 and len(r24) < len(r3) and r7 and r24:
        m24 = statistics.median([p for _,p,_ in r24]); m3 = statistics.median([p for _,p,_ in r3]); m7 = statistics.median([p for _,p,_ in r7])
        if m24 > trend.CLUSTER_GAP * m3:
            name = con.execute("select name from items where item_id=?", (iid,)).fetchone()
            hits.append((iid, name[0] if name else None, "n24",len(r24),"n3",len(r3), "m24",m24,"m3",round(m3,4),"m7",m7))
print(len(hits))
for h in hits: print(h)
