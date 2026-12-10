import json, time
c = json.load(open('choose.json')); now = json.load(open('now.json'))['alerts']
from roster import roster
pre = {a['id']: a for a in json.load(open('/workspace/maple/alerts/backups_20261208/alerts-live-pre-am34.json'))['alerts']}
out = []
for a in roster():
    i = a['id']; o = c[str(i)]; b = o['best']; at = o['at_cap']; r = now[str(i)]
    personal = a['group'] == 'personal'
    live = a['applied']
    call = r.get('call_at_cap')
    falling = call == 'SKIP_FALLING'
    rec = dict(id=i, item_id=a['item_id'], name=a['name'], group=a['group'], rules=a['rules'],
               applied_dec8=a['applied_verdict'] if live else 'DROPPED', applied_cap=a['cap'] if live else None,
               pre_drop_cap=None if live else a['cap'], spd=r['spd'], today_flip_max_buy=o['mb'],
               realfill_at_applied_cap=at, realfill_at_chosen=b)
    if personal:
        rec.update(reaudit='KEEP', new_cap=a['cap'], reason="Ryan's personal buy; not judged by profit")
    elif live:
        if b and b['thr'] > a['cap'] * 1.02 and b['net'] - at['net'] >= 10000:
            hold = ' (old cap was a hold-buy entry; hold buys are OFF)' if i == 7703 else ''
            rec.update(reaudit='CHANGE', new_cap=b['thr'],
                       reason=f"Raise cap {a['cap']:,} -> {b['thr']:,}: real-fill plain-flip profit {at['net']:+,} (n={at['n']}) at the old cap vs {b['net']:+,} (n={b['n']}, +{b['h1']['net']:,}/{b['h2']['net']:,} by half) at the new one; new cap is under today's flip max buy {o['mb']:,}{hold}")
        elif b and b['thr'] < a['cap'] * 0.98 and b['net'] - at['net'] >= 10000:
            rec.update(reaudit='CHANGE', new_cap=b['thr'], reason=f"Lower cap to {b['thr']:,}: {b['net']:+,} vs {at['net']:+,}")
        else:
            if at['n'] > 0 and at['net'] > 0:
                why = f"Real-fill profit at this cap {at['net']:+,} (n={at['n']}); no better cap found"
            else:
                why = f"No real-fill trigger in the listings era (cap {a['cap']:,} is far under today's flip max buy {o['mb']:,}); costs nothing, earns nothing; no better cap passes the test"
            rec.update(reaudit='KEEP', new_cap=a['cap'], reason=why)
    else:
        if b and not falling and r['spd'] >= 20 and b['net'] >= 15000:
            rec.update(reaudit='ADD', new_cap=b['thr'],
                       reason=f"Dropped Dec 8 as '{a['old_why'][:45]}', but at real fill a plain-flip cap {b['thr']:,} made {b['net']:+,} (n={b['n']}, +{b['h1']['net']:,}/{b['h2']['net']:,} by half), {r['spd']:.0f}/day")
        else:
            why = 'thin' if r['spd'] < 20 else ('falling book' if falling else 'no cap passes the real-fill test (n>=3, both halves positive)')
            rec.update(reaudit='STAYS DROPPED', new_cap=None, reason=why)
    out.append(rec)
import collections
cnt = collections.Counter(x['reaudit'] for x in out)
print(cnt)
json.dump(out, open('reaudit_rows.json', 'w'), indent=1)
