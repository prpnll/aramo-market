import re
d='/workspace/maple/flip-scout/'
p=d+'research_rules.py'; s=open(p).read()
s=s.replace('''FEE_PCT = 3''','''FEE_PCT = 3
THIN_MIN_SALES_PER_DAY = 20   # one threshold for "thin": under 20 sales/day (CoS / Ryan 2026-12-07)
THIN_FILTER = os.environ.get("THIN_FILTER", "1") != "0"   # default ON: buy lists drop thin items; THIN_FILTER=0 turns it off


def is_thin(per_day) -> bool:
    return per_day is None or per_day < THIN_MIN_SALES_PER_DAY''',1)
assert 'import os' in s or 'os.environ' in s
open(p,'w').write(s)

p=d+'trend_calls.py'; s=open(p).read()
s=s.replace('''THIN_SPD = 20           # < 20 sales/day = thin market (Ryan / CoS)''','''THIN_SPD = rr.THIN_MIN_SALES_PER_DAY   # < 20 sales/day = thin market (single constant in research_rules)''')
old='''    buys = [c for c in calls if c["call"] in TYPES and c.get("ev") and c["ev"] > 0]'''
assert old in s
s=s.replace(old,'''    if thin_filter is None:
        thin_filter = rr.THIN_FILTER
    for c in calls:
        if thin_filter and c["call"] in TYPES and rr.is_thin(c.get("sales_per_day_7d")):
            c["thin_filtered"] = c["call"]
            c["call"] = "SKIP_THIN"
    buys = [c for c in calls if c["call"] in TYPES and c.get("ev") and c["ev"] > 0]''')
s=s.replace('''def scan_buys(mk, cash, ps=None, excluded=(), no_buy_re=None, limit=15, rates=None):''','''def scan_buys(mk, cash, ps=None, excluded=(), no_buy_re=None, limit=15, rates=None, thin_filter=None):''')
s=s.replace('''TYPES = ("DIP_BUY",''','''# SKIP_THIN: a buy call on an item under 20 sales/day while THIN_FILTER is on (research_rules)
TYPES = ("DIP_BUY",''')
open(p,'w').write(s)

p=d+'plan_build.py'; s=open(p).read()
old='''            per_day = rr.sells_per_day(info.get("n24", 0), info.get("n72", 0), info.get("n_hist", 0), info.get("hist_days"))
            cap = rr.stock_cap(per_day)'''
assert old in s
s=s.replace(old,'''            per_day = rr.sells_per_day(info.get("n24", 0), info.get("n72", 0), info.get("n_hist", 0), info.get("hist_days"))
            if rr.THIN_FILTER and rr.is_thin(per_day):
                skipped.append(dict(iid=iid, name=it["name"], equip=equip, gk=gk, ask=a0, per_day=per_day, source="FS",
                                    why=f"THIN_FILTER: {per_day:.1f} sales/day < {rr.THIN_MIN_SALES_PER_DAY}"))
                continue
            cap = rr.stock_cap(per_day)''')
old='''    if trend_buys:
        try:
            import trend_calls as TC
            import trend as _T
            t_picks, t_calls = TC.scan_buys(mk, left, ps, excluded=EXCLUDED_ITEM_IDS, no_buy_re=NO_BUY_NAME)
            L.extend(TC.section(t_picks, t_calls, res["rows"]))
            for c in t_calls:
                if c["call"] in TC.TYPES:
                    _T.log_prediction(dict(c, list_price=c.get("target_price")), source="plan_build_buys")
        except Exception as e:
            w(f"## (t) Trend calls: error {e}")
        w("")'''
assert old in s
s=s.replace(old,'''    # Trend buy calls are scanned every run: DIP_BUY calls are always logged as paper calls (paper=true, no buy-list
    # change; Ryan 18:47 "when will it have 10?"); the section and live logging only with TREND_BUYS=1 / --trend-buys.
    try:
        import trend_calls as TC
        import trend as _T
        t_picks, t_calls = TC.scan_buys(mk, left, ps, excluded=EXCLUDED_ITEM_IDS, no_buy_re=NO_BUY_NAME)
        n_paper = 0
        for c in t_calls:
            if c["call"] == "DIP_BUY":
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=True), source="plan_build_paper_dip")
                n_paper += 1
            elif trend_buys and c["call"] in TC.TYPES:
                _T.log_prediction(dict(c, list_price=c.get("target_price")), source="plan_build_buys")
        print(f"paper DIP_BUY calls logged: {n_paper} (thin filter {'on' if rr.THIN_FILTER else 'off'}; "
              f"{sum(1 for c in t_calls if c.get('thin_filtered') == 'DIP_BUY')} dip calls dropped as thin)")
        if trend_buys:
            L.extend(TC.section(t_picks, t_calls, res["rows"]))
            w("")
    except Exception as e:
        if trend_buys:
            w(f"## (t) Trend calls: error {e}")
            w("")
        print(f"trend buy scan error: {e}")''')
open(p,'w').write(s)
print("ok")
