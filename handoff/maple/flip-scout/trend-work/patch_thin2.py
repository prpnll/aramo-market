p='/workspace/maple/flip-scout/plan_build.py'; s=open(p).read()
old='''        per_day = rr.sells_per_day(info.get("n24", 0), info.get("n72", 0), info.get("n_hist", 0), info.get("hist_days"))
        cap = rr.stock_cap(per_day)
        have = held_units.get((iid, gk), 0)
        pb = a.get("per_bundle") or 1'''
assert old in s
s=s.replace(old,'''        per_day = rr.sells_per_day(info.get("n24", 0), info.get("n72", 0), info.get("n_hist", 0), info.get("hist_days"))
        if rr.THIN_FILTER and rr.is_thin(per_day):
            drop(f"THIN_FILTER: {per_day:.1f} sales/day < {rr.THIN_MIN_SALES_PER_DAY}")
            continue
        cap = rr.stock_cap(per_day)
        have = held_units.get((iid, gk), 0)
        pb = a.get("per_bundle") or 1''')
open(p,'w').write(s); print("ok")
