import sqlite3, sys, json, importlib.util
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
import os, shutil
B = "/workspace/maple/flip-scout/trend-work/arrowfix/before_src/"
sys.path.insert(0, B)
A = "/workspace/maple/flip-scout/"
rrb = load("rr_b", B + "research_rules.py"); sys.modules["research_rules"] = rrb
TB = load("trend_b", B + "trend.py")
rra = load("rr_a", A + "research_rules.py"); sys.modules["research_rules"] = rra
TA = load("trend_a", A + "trend.py")
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
now = json.load(open(A + "trend-work/arrowfix/sample.json"))["now"]
ids = [r[0] for r in con.execute("select item_id from sales_clean where sold_at>=? group by item_id", (now - 7 * 86400,))]
keys = ["median_24h", "median_7d", "median_30d", "trend_7d", "trend_30d", "momentum", "sales_24h", "sales_7d", "top_quartile_24h", "list_price", "action"]
changed = []
for iid in ids:
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?", (iid, now - 30 * 86400, now)).fetchall()
    sys.modules["research_rules"] = rrb; import trend as _t
    cb = TB.trend_call(rows, now, iid)
    ca = TA.trend_call(rows, now, iid)
    d = {}
    for k in keys:
        if cb.get(k) != ca.get(k): d[k] = (cb.get(k), ca.get(k))
    eb, ea = cb.get("ev") or {}, ca.get("ev") or {}
    for k in ("now", "hold3", "hold7", "best"):
        if eb.get(k) != ea.get(k): d["ev_" + k] = (eb.get(k), ea.get(k))
    if d:
        name = con.execute("select name from items where item_id=?", (iid,)).fetchone()
        changed.append((iid, name[0] if name else None, d))
print("items checked", len(ids), "changed", len(changed))
for c in changed: print(c)
