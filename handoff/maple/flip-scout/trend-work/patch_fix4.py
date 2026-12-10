p='/workspace/maple/flip-scout/plan_build.py'; s=open(p).read()
old='''        n_paper = 0
        for c in t_calls:
            if c["call"] == "DIP_BUY":
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=True), source="plan_build_paper_dip")
                n_paper += 1
            elif trend_buys and c["call"] in TC.TYPES:
                _T.log_prediction(dict(c, list_price=c.get("target_price")), source="plan_build_buys")
        print(f"paper DIP_BUY calls logged: {n_paper} (thin filter {'on' if rr.THIN_FILTER else 'off'}; "
              f"{sum(1 for c in t_calls if c.get('thin_filtered') == 'DIP_BUY')} dip calls dropped as thin)")
'''
assert old in s
s=s.replace(old,'')
old2='''    Path(out).write_text("\\n".join(L) + "\\n")
'''
assert old2 in s
s=s.replace(old2, old2+'''    # log trend buy calls only after the plan is written, so a crash leaves no orphan rows
    try:
        n_paper = 0
        for c in t_calls:
            if c["call"] == "DIP_BUY":
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=True), source="plan_build_paper_dip")
                n_paper += 1
            elif trend_buys and c["call"] in TC.TYPES:
                _T.log_prediction(dict(c, list_price=c.get("target_price")), source="plan_build_buys")
        print(f"paper DIP_BUY calls logged: {n_paper} (thin filter {'on' if rr.THIN_FILTER else 'off'}; "
              f"{sum(1 for c in t_calls if c.get('thin_filtered') == 'DIP_BUY')} dip calls dropped as thin)")
    except NameError:
        pass   # trend scan failed above; nothing to log
''',1)
s=s.replace('''    try:
        import trend_calls as TC
        import trend as _T
        t_picks, t_calls = TC.scan_buys''','''    t_calls = []
    try:
        import trend_calls as TC
        import trend as _T
        t_picks, t_calls = TC.scan_buys''')
open(p,'w').write(s); print('ok')
