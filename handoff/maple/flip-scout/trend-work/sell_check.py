import sys, json, sqlite3, time
sys.path[:0] = ['/workspace/maple/flip-scout', '/workspace/maple']
import research_rules as rr, trend as T
con = sqlite3.connect('file:/workspace/maple/market.db?mode=ro', uri=True)
npc = {x['game_item_id']: x['npc_price'] for x in json.load(open('/workspace/maple/meowdb/equips.json'))['equips']}
now = con.execute("select max(sold_at) from sales_clean").fetchone()[0]
ITEMS = [  # name, iid, slots, stats, cost, where
 ("Green Feather Hat", 1002043, 7, {"dex": 1, "hp": 5, "wdef": 18}, 0, "unlisted"),
 ("Dark Hunter's Pants", 1060037, 7, {"str": 3, "wdef": 29}, 0, "unlisted"),
 ("Green Woodsman Boots", 1072018, 5, {"hp": 5, "wdef": 12, "avoid": 1, "jump": 1}, 0, "unlisted"),
 ("Work Gloves (2nd pair)", 1082000, 5, {"wdef": 6, "crit_rate": 1}, 0, "unlisted"),
 ("Eloon", 1302006, 7, {"watk": 41}, 0, "unlisted"),
 ("Fairy Wand 69/48", 1372006, 7, {"matk": 69, "watk": 48}, 62388, "shop"),
 ("Fairy Wand 68/50", 1372006, 7, {"matk": 68, "watk": 50}, 62388, "shop"),
 ("Overall Armor DEX Scroll: Greater", 2040510, None, None, 25000, "shop"),
 ("Steel Avarice", 1472014, 7, {"watk": 28}, 0, "shop"),
]
def norm(st): return frozenset((k, v) for k, v in st.items() if k != "slots" and isinstance(v, (int, float)) and v)
for name, iid, sl, st, cost, where in ITEMS:
    rows = con.execute("select sold_at, unit_price, owner, slots, stats from sales_clean where item_id=? and sold_at>=?", (iid, now - 31 * 86400)).fetchall()
    match = None
    if st is not None:
        key = norm(st)
        rows = [r for r in rows if r[3] == sl and norm(json.loads(r[4] or "{}")) == key]
        match = lambda s2, j, sl=sl, key=key: s2 == sl and norm(json.loads(j or "{}")) == key
    c = T.trend_call([(t, p, o) for t, p, o, *_ in rows], now, iid, cost=cost, con=con, match=match, name=name)
    n = npc.get(iid)
    ev = c.get("ev") or {}
    lp = c.get("list_price")
    ev_list = ev.get("now") if ev else (rr.store_net(lp) if lp else 0)
    call = "NPC" if (n is not None and (not lp or (ev_list or 0) <= n)) else "LIST"
    action = c.get("action") or "—"
    print(json.dumps(dict(item=name, where=where, call=call, list=lp, npc=n, action=action, thin=c.get("thin"),
        ev_list=ev_list, p_clear=ev.get("p_clear_now_48h"), spd=c.get("sales_per_day_7d"), sales_7d=c.get("sales_7d"),
        momentum=c.get("momentum"), trend_wk=round((c.get("slope_used") or 0) * 7, 3), hit=T.hit_text(action if not c.get("thin") else "THIN"),
        reason=c.get("reason")[:90])))
