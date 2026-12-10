import sqlite3, sys, json, math, statistics, collections
sys.path.insert(0,'/workspace/maple/flip-scout')
import trend, research_rules as rr
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
now = json.load(open("/workspace/maple/flip-scout/trend-work/arrowfix/sample.json"))["now"]
ids = [r[0] for r in con.execute("select item_id from sales_clean where sold_at>=? group by item_id", (now - 7 * 86400,))]
hits=[]
for iid in ids:
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?", (iid, now - 30 * 86400, now)).fetchall()
    r30 = trend._clean(rows, now, 30)
    r24=[r for r in r30 if r[0]>=now-trend.DAY]; r3=[r for r in r30 if r[0]>=now-3*trend.DAY]
    if not r24 or not r3 or len(r24) > 5 or len(r3) <= len(r24): continue
    m24 = statistics.median([p for _,p,_ in r24]); m3 = statistics.median([p for _,p,_ in r3])
    if m24 <= trend.CLUSTER_GAP * m3: continue
    hi24=[r for r in r24 if r[1] > trend.CLUSTER_GAP * m3]
    lo3=[r for r in r3 if r[1] <= trend.CLUSTER_GAP * m3]
    hs=len(rr.distinct_sellers(hi24)); ls=len(rr.distinct_sellers(lo3))
    name = con.execute("select name from items where item_id=?", (iid,)).fetchone()
    hits.append((iid, name[0] if name else None, "n24",len(r24),"m24",m24,"m3",round(m3,4),"hi24 sellers",hs,"lo3 sellers",ls, "passes seller test", ls>=3 and ls>=2*hs))
for h in hits: print(h)
