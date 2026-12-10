import sqlite3, sys, json, importlib.util, ast
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
B = "/workspace/maple/flip-scout/trend-work/arrowfix/before_src/"
A = "/workspace/maple/flip-scout/"
sys.path.insert(0, B)
rrb = load("rr_b", B + "research_rules.py"); sys.modules["research_rules"] = rrb
TB = load("trend_b", B + "trend.py")
rra = load("rr_a", A + "research_rules.py"); sys.modules["research_rules"] = rra
TA = load("trend_a", A + "trend.py")
con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True)
now = json.load(open(A + "trend-work/arrowfix/sample.json"))["now"]
ids = [r[0] for r in con.execute("select item_id from sales_clean where sold_at>=? group by item_id", (now - 7 * 86400,))]
keys = ["median_24h", "median_7d", "median_30d", "trend_7d", "trend_30d", "momentum", "sales_24h", "sales_7d", "top_quartile_24h", "list_price", "action"]
out=[]
for iid in ids:
    rows = con.execute("select sold_at, unit_price, owner from sales_clean where item_id=? and sold_at>=? and sold_at<?", (iid, now - 30 * 86400, now)).fetchall()
    cb = TB.trend_call(rows, now, iid); ca = TA.trend_call(rows, now, iid)
    d = {k: (cb.get(k), ca.get(k)) for k in keys if cb.get(k) != ca.get(k)}
    eb, ea = cb.get("ev") or {}, ca.get("ev") or {}
    for k in ("now", "hold3", "hold7", "best"):
        if eb.get(k) != ea.get(k): d["ev_" + k] = (eb.get(k), ea.get(k))
    if d:
        name = con.execute("select name from items where item_id=?", (iid,)).fetchone()
        out.append((iid, name[0] if name else None, d))
json.dump(out, open(A+"trend-work/arrowfix/market_diff.json","w"), indent=0)
def material(d):
    fl=[]
    for k,(b,a) in d.items():
        if k in ("action","ev_best"): fl.append(k); continue
        if b is None or a is None: fl.append(k); continue
        if abs(a-b) <= 0.5 + 1e-9: continue
        if b and abs(a-b)/abs(b) < 0.001: continue
        fl.append(k)
    return fl
mat=[o for o in out if material(o[2])]
print("items", len(ids), "any diff", len(out), "material", len(mat))
for o in mat: print(o)
