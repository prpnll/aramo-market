import sqlite3, time, json
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
now=time.time()
names = ["Arrows for Bows","Bronze Arrows for Bows","Iron Arrows for Bows","Kumbi Throwing Stars","Mokbi Throwing Stars","Blue Arten","Work Gloves"]
out=[]
for n in names:
    r=con.execute("select item_id,name from items where name=?",(n,)).fetchall(); out+=r
# top liquid items by 7d sales
top=con.execute("""select s.item_id, i.name, count(*) n from sales_clean s left join items i on i.item_id=s.item_id
  where s.sold_at>=? and s.unit_price>0 group by 1 order by n desc limit 40""",(now-7*86400,)).fetchall()
have={o[0] for o in out}
extra=[t for t in top if t[0] not in have][:16]
for t in extra: out.append((t[0],t[1]))
json.dump(dict(now=now, items=out), open("sample.json","w"), indent=1)
for o in out: print(o)
