#!/usr/bin/env python3
"""One-shot, idempotent, in-place migration (2026-12-03): keep one row per real listing / sale.

listings: drop UNIQUE(world,shop_id,item_id,variant,unit_price,per_bundle,listed_at). The API's own id is the feed
          `seq`; uniqueness is now the partial unique index ux_listings_world_seq(world, seq) WHERE seq IS NOT NULL.
          Old rows keep their ids and seq (seq is already unique across stored rows); seq-less rows stay NULL.
sales:    the sales API exposes no sale id. Add dup_idx (rank among identical rows in the newest-first response) and
          make UNIQUE(world,item_id,sold_at,shop_id,unit_price,quantity,variant,dup_idx). Old rows get dup_idx 0.
Rebuilds both tables in ONE transaction (ids preserved, views shop_state / seller_sales recreated), so readers see
either the old or the new schema. Usage: migrate_listing_id.py [db_path]   (default data/market.db)
Never touches the API or the token.
"""
import os
import re
import sqlite3
import sys
import time

DB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "market.db")
con = sqlite3.connect(DB, timeout=120, isolation_level=None)
con.execute("PRAGMA busy_timeout=120000")
t0 = time.time()


def cols(table):
    return [r[1] for r in con.execute(f"PRAGMA table_info({table})")]


def sql_of(name):
    return con.execute("SELECT sql FROM sqlite_master WHERE name=?", (name,)).fetchone()[0]


have_idx = any(r[1] == "ux_listings_world_seq" for r in con.execute("PRAGMA index_list(listings)"))
if "dup_idx" in cols("sales") and have_idx:
    print("already migrated"); sys.exit(0)

L_old, S_old = cols("listings"), cols("sales")
assert "dup_idx" not in S_old
l_sql = re.sub(r",(\s*--[^\n]*)?\s*UNIQUE\s*\([^)]*\)", r"\1\n", sql_of("listings"), count=1)
assert "UNIQUE" not in l_sql, l_sql
l_sql = l_sql.replace("CREATE TABLE listings", "CREATE TABLE listings_new", 1)
s_sql = sql_of("sales")
m = re.search(r"UNIQUE\s*\(([^)]*)\)", s_sql)
assert m and "dup_idx" not in m.group(1)
s_sql = s_sql.replace(m.group(0), "UNIQUE (" + m.group(1).strip() + ", dup_idx)", 1)
s_sql = s_sql.replace("UNIQUE (", "dup_idx INTEGER NOT NULL DEFAULT 0,\n  UNIQUE (", 1)
s_sql = s_sql.replace("CREATE TABLE sales", "CREATE TABLE sales_new", 1)
views = [(n, s) for n, s in con.execute("SELECT name, sql FROM sqlite_master WHERE type='view'") if re.search(r"\b(listings|sales)\b", s or "")]
assert not con.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND (sql LIKE '%listings%' OR sql LIKE '%sales%')").fetchone()

con.execute("BEGIN IMMEDIATE")
try:
    n_l0 = con.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
    n_s0 = con.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    for n, _ in views:
        con.execute(f"DROP VIEW {n}")
    con.execute("DROP TABLE IF EXISTS listings_new"); con.execute("DROP TABLE IF EXISTS sales_new")
    con.execute(l_sql); con.execute(s_sql)
    lc = ",".join(L_old)
    con.execute(f"INSERT INTO listings_new({lc}) SELECT {lc} FROM listings")
    sc = ",".join(S_old)
    con.execute(f"INSERT INTO sales_new({sc},dup_idx) SELECT {sc},0 FROM sales")
    assert con.execute("SELECT COUNT(*) FROM listings_new").fetchone()[0] == n_l0
    assert con.execute("SELECT COUNT(*) FROM sales_new").fetchone()[0] == n_s0
    con.execute("DROP TABLE listings"); con.execute("DROP TABLE sales")
    con.execute("ALTER TABLE listings_new RENAME TO listings"); con.execute("ALTER TABLE sales_new RENAME TO sales")
    for stmt in (
        "CREATE UNIQUE INDEX ux_listings_world_seq ON listings(world, seq) WHERE seq IS NOT NULL",
        "CREATE INDEX ix_listings_natkey ON listings(world, shop_id, item_id, variant, unit_price, per_bundle, listed_at)",
        "CREATE INDEX ix_listings_item ON listings(item_id, last_seen)",
        "CREATE INDEX ix_listings_seq ON listings(seq)",
        "CREATE INDEX ix_listings_lastseen ON listings(last_seen)",
        "CREATE INDEX ix_sales_item_time ON sales(item_id, sold_at)",
    ):
        con.execute(stmt)
    for _, s in views:
        con.execute(s)
    con.execute("COMMIT")
except BaseException:
    con.execute("ROLLBACK"); raise
con.execute("INSERT OR REPLACE INTO meta VALUES('listing_id_migration', ?)", (time.strftime("%F %T %Z"),))
print(f"migrated listings={n_l0} sales={n_s0} in {time.time()-t0:.1f}s; views recreated: {[n for n,_ in views]}")
