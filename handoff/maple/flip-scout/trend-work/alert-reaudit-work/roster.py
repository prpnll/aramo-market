import json
P = {r['id']: r for r in json.load(open('/workspace/maple/alerts/am34/page_rows.json'))}
pre = json.load(open('/workspace/maple/alerts/backups_20261208/alerts-live-pre-am34.json'))
AL = {a['id']: a for a in pre['alerts']}

def roster():
    out = []
    for i, r in P.items():
        a = AL[i]
        applied = r['verdict'] != 'DROP'
        cap_now = int((r['new'] if r['verdict'] == 'CHANGE' else r['cap']).replace(',', ''))
        out.append(dict(id=i, item_id=a['item_id'], name=r['name'], group=r['group'], applied=applied,
                        applied_verdict=r['verdict'], cap=cap_now if applied else a['max_price'],
                        rules=a.get('rules') or {}, old_why=r['why']))
    return out

def match_fn(rules):
    conds = []
    for k, v in (rules or {}).items():
        if k == 'slots':
            continue
        if isinstance(v, dict):
            conds.append((k, v.get('min'), v.get('max')))
    sl = (rules or {}).get('slots') or {}
    slo, shi = sl.get('min'), sl.get('max')
    def f(stats_json, slots):
        try:
            st = json.loads(stats_json) if stats_json else {}
        except Exception:
            st = {}
        if slo is not None and slots != slo:
            return False
        if shi is not None and slots != shi:
            return False
        for k, lo, hi in conds:
            v = st.get(k, 0) or 0
            if lo is not None and v < lo:
                return False
            if hi is not None and v > hi:
                return False
        return True
    return f


def full_roster():
    base = roster()
    for i, c in enumerate(json.load(open('/workspace/maple/flip-scout/trend-work/alert-reaudit-work/new_candidates.json'))):
        base.append(dict(id=900000 + i, item_id=c['item_id'], name=c['name'], group='never alerted', applied=False,
                         applied_verdict='NEW', cap=None, rules={}, old_why='', plan_net=c['net']))
    return base
