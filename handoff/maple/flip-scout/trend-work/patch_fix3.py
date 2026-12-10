p='/workspace/maple/flip-scout/plan_build.py'; s=open(p).read()
old='''                skipped.append(dict(iid=iid, name=it["name"], equip=equip, gk=gk, ask=a0, per_day=per_day, source="FS",
                                    why=f"THIN_FILTER: {per_day:.1f} sales/day < {rr.THIN_MIN_SALES_PER_DAY}"))
                continue'''
assert old in s
s=s.replace(old,'''                THIN_DROPPED.append((it["name"], round(per_day, 1)))   # counted, not rendered as a skipped buy
                continue''')
s=s.replace('''TREND_BUYS = os.environ.get''','''THIN_DROPPED = []   # (name, sales/day) dropped from the cheap-flip scan by THIN_FILTER this run
TREND_BUYS = os.environ.get''',1)
s=s.replace('''    print(f"plan ready, {len(buys)} buys, {n_rel} relists")''','''    print(f"plan ready, {len(buys)} buys, {n_rel} relists; THIN_FILTER {'on' if rr.THIN_FILTER else 'off'}: "
          f"{len(THIN_DROPPED)} cheap-flip candidates under {rr.THIN_MIN_SALES_PER_DAY}/day dropped")''')
open(p,'w').write(s)
p='/workspace/maple/flip-scout/backtest_full.py'; s=open(p).read()
s=s.replace("TC.reversion_forecast(s, 2)","T.reversion_forecast(s, 2)")
open(p,'w').write(s); print('ok')
