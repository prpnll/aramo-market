"""API-DOCS-1206: new-format values never crash and are never a price / slot count."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import mwlib as M
con = M.connect(tempfile.mkdtemp() + "/t.db"); M.init_db(con)
M.upsert_price(con, {"item_id": 1, "name": "A", "typical": "too few sales (2)", "sales": 2,
                     "copy": {"stats": {"slots": "?"}, "typical": None, "sales": 2, "days": 30}}, 30, 1, False, asked="slots:0")
M.upsert_price(con, {"item_id": 2, "name": "B", "typical": {"typical": 1234, "range": [1000, 1500]}}, 30, 2, False)
r = con.execute("select typical, typical_flag from price_summaries where item_id=1").fetchone()
assert r[0] is None and r[1].startswith("too few"), tuple(r)
r = con.execute("select typical, roll_min, roll_max from price_summaries where item_id=2").fetchone()
assert tuple(r) == (1234, 1000, 1500), tuple(r)
r = con.execute("select typical, too_few, slots_unknown, sales from price_copy where item_id=1").fetchone()
assert tuple(r) == (None, 1, 1, 2), tuple(r)
M.upsert_sale(con, 9, {"sold_at": 5, "unit_price": 100, "stats": {"slots": "?", "watk": 3}}, {})
M.upsert_listing(con, {"seq": 1, "item_id": 9, "shop_id": "s", "unit_price": 10, "per_bundle": 1, "bundles": 1, "listed_at": 1, "stats": {"slots": "? slots"}})
assert tuple(con.execute("select slots, slots_unknown from sales").fetchone()) == (None, 1)
assert tuple(con.execute("select slots, slots_unknown from listings").fetchone()) == (None, 1)
# AM-30: a numeric copy.typical with sales < 3 is stored as no price (never issued).
M.upsert_price(con, {"item_id": 3, "name": "C", "typical": 5000,
                     "copy": {"stats": {"watk": 67, "slots": 7}, "typical": 5000, "sales": 2, "days": 30}},
               30, 3, False, asked="watk:67,slots:7")
r = con.execute("select typical, too_few, sales, asked from price_copy where item_id=3").fetchone()
assert tuple(r) == (None, 1, 2, "slots:7,watk:67"), tuple(r)
# Different shown stats (hp / wdef / crit) must not share a copy key; slots 7 vs 0 must not either.
assert M.copy_key({"watk": 67, "slots": 7}) != M.copy_key({"watk": 67, "slots": 7, "hp": 15})
assert M.copy_key({"watk": 67, "slots": 7}) != M.copy_key({"watk": 67, "slots": 0})
print("ALL API-DOCS-1206 TESTS PASSED")
