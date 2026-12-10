#!/usr/bin/env python3
"""One-off (2026-12-03): after migrate_listing_id.py, re-apply two stored API payloads (fetched earlier today with
single calls) so shop 91e97941 'Love' gets its real rows, and mark the freshly split Ryan-shop sales as already
logged BEFORE they become visible (one transaction, so scan_sales.py never sees them unseeded).
  /tmp/probe_listings.json : GET /v1/listings since=7870390 before=7870404 (seq 7870392..7870402, all shop Love)
  /tmp/probe_sales.json    : GET /v1/items/1332016/sales days=1 limit=150
Never prints a token (none is used here)."""
import json, os, sys, time
sys.path.insert(0, "/workspace/maple/discord")
import mwlib as M
import feeds, scan_sales
from pathlib import Path

LOVE = "91e97941-b661-4480-a84b-fa64c69391d5"
LEDGER_IDX = [259, 261, 263]          # hand-logged by the Chief; 257 is 1875111 (auto-logged)
con = M.connect()
assert M._new_schema(con), "run migrate_listing_id.py first"
lj = json.load(open("/tmp/probe_listings.json"))["listings"]
sj = json.load(open("/tmp/probe_sales.json"))["sales"]
ctx = feeds.Ctx(Path("/workspace/maple"), feeds.DEFAULT_STATE, 10)
done_path = Path("/workspace/maple/flip-scout/state/confirmed_sales_done.json")

def atomic(path, obj, **kw):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, **kw), encoding="utf-8"); os.replace(tmp, path)

con.execute("BEGIN IMMEDIATE")
try:
    max_id = con.execute("SELECT MAX(id) FROM sales").fetchone()[0]
    new_l = sum(1 for l in lj if M.upsert_listing(con, l, source="feed", observed_at=l.get("seen_at")))
    batch = {}
    new_s = sum(1 for x in sj if M.upsert_sale(con, 1332016, x, batch))
    rows = con.execute("SELECT id,item_id,sold_at,unit_price,quantity,shop_id,variant,owner FROM sales WHERE id>? AND (owner=? OR shop_id=?) ORDER BY id",
                       (max_id, scan_sales.SELLER, LOVE)).fetchall()
    print("new listings", new_l, "new sales", new_s, "new Ryan-shop sale rows", [tuple(r) for r in rows])
    assert len(rows) == 3 and all(r["shop_id"] == LOVE and r["sold_at"] == 1796328633 for r in rows), "unexpected Ryan-shop rows"
    # seed scan_sales.json (gate that hands sales to the logger) under its trades lock
    for _ in range(60):
        try:
            lock = feeds.Lock(ctx, "trades"); lock.__enter__(); break
        except SystemExit:
            time.sleep(2)
    else:
        raise RuntimeError("trades lock busy")
    st = scan_sales.load(ctx)
    for r, li in zip(rows, LEDGER_IDX):
        k = str(r["id"])
        assert k not in st["seen"]
        st["seen"][k] = {"status": "ledger", "ledger_idx": li, "at": feeds.iso(feeds.now_utc()), "item": "Sai", "item_id": r["item_id"],
                         "qty": r["quantity"], "unit_price": r["unit_price"], "sold_at": r["sold_at"], "shop_id": r["shop_id"],
                         "variant": r["variant"], "note": "seeded 2026-12-03 listing-id fix: hand-logged by Chief via ledger_add.py"}
    scan_sales.save(ctx, st)
    done = json.loads(done_path.read_text())
    for r, li in zip(rows, LEDGER_IDX):
        done["listing_ids"][str(r["id"])] = {"status": "already_logged", "item": "Sai", "unit_price": r["unit_price"], "qty": r["quantity"],
            "ledger_idx": li, "ledger_idxs": [li], "listing_id": str(r["id"]), "sale_date": "2026-12-03 21:10",
            "sold_at_berlin": "2026-12-03 21:10 CET", "logged_at": time.strftime("%F %T %Z"),
            "note": "seeded 2026-12-03 listing-id fix: hand-logged by Chief via ledger_add.py"}
    atomic(done_path, done, indent=1, sort_keys=True)
    con.execute("COMMIT")
    lock.__exit__(None, None, None)
except BaseException:
    con.execute("ROLLBACK"); raise
print("seeded sales ids", [r["id"] for r in rows])
