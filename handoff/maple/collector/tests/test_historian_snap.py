#!/usr/bin/env python3
"""Offline tests for the Historian hourly listings-snapshot trial."""
import zlib
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
COL = HERE.parent
sys.path.insert(0, str(COL))
sys.path.insert(0, str(HERE))

if "MW_DB" not in os.environ:
    TMP = Path(tempfile.mkdtemp(prefix="mwsnap-"))
    os.environ["MW_DB"] = str(TMP / "market.db")
    os.environ.setdefault("MW_BASE_URL", "http://127.0.0.1:0")
    os.environ.setdefault("MESOS_WATCH_TOKEN", "test-token-not-real")

import mwlib as M  # noqa: E402
import historian_snap as HS  # noqa: E402


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


class FakeApi:
    def note_rows(self, n):
        pass


class FakeDaemon:
    def __init__(self, con, listings_by_item, remaining=8000, pages_needed=1):
        self.con = con
        self.api = FakeApi()
        self.listings_by_item = listings_by_item
        self.pages_needed = pages_needed
        self.remaining = remaining
        self.calls = 0
        self.log_fn = lambda *a: None
        self._cursors = {}

    def budget(self):
        return {"q": {"remaining": self.remaining, "day": M.quota_day()}, "reserve": 1500}

    def call(self, path, params, purpose):
        self.calls += 1
        # count as a market call so snap_calls_today works
        day = M.quota_day()
        self.con.execute(
            """INSERT INTO api_calls(ts,quota_day,endpoint,params,purpose,status,market,duration_ms)
               VALUES(?,?,?,?,?,?,1,1)""",
            (M.now(), day, path, str(params), purpose, 200),
        )
        # increment quota_daily historian_snap_calls if the column exists
        try:
            self.con.execute(
                "INSERT INTO quota_daily(quota_day, historian_snap_calls) VALUES(?,1) "
                "ON CONFLICT(quota_day) DO UPDATE SET historian_snap_calls=historian_snap_calls+1",
                (day,),
            )
        except Exception:
            pass
        iid = int(path.split("/")[3])
        all_rows = list(self.listings_by_item.get(iid, []))
        # emulate after cursor as an integer page index
        page = int(params.get("after") or 0)
        start = page * 150
        chunk = all_rows[start:start + 150]
        nxt = str(page + 1) if start + 150 < len(all_rows) else None
        return {"listings": chunk, "next_after": nxt, "world": "windia"}


def _con():
    path = os.environ["MW_DB"]
    # unique db per helper if the caller wants isolation — use connect on MW_DB
    con = M.connect(path)
    M.init_db(con)
    return con


def _price(con, item_id, name, sales, is_nx=0, category=None, fetched_at=None):
    t = fetched_at or M.now()
    con.execute(
        "INSERT OR IGNORE INTO items(item_id,name,first_seen,last_seen,is_nx,category) VALUES(?,?,?,?,?,?)",
        (item_id, name, t, t, is_nx, category),
    )
    con.execute("UPDATE items SET is_nx=?, category=?, name=? WHERE item_id=?", (is_nx, category, name, item_id))
    con.execute(
        """INSERT INTO price_summaries(world,item_id,name,days,generated_at,typical,sales,listings,fetched_at)
           VALUES('windia',?,?,7,?,?,?,0,?)""",
        (item_id, name, t, 1.0, sales, t),
    )


def _L(shop, item_id, price, listed_at, name="x"):
    return {
        "shop_id": shop, "item_id": item_id, "name": name, "unit_price": price, "price": price,
        "per_bundle": 1, "bundles": 1, "listed_at": listed_at, "seen_at": listed_at + 10,
        "seq": listed_at * 10**6 + zlib.crc32(f"{shop}|{item_id}|{price}".encode()) % 10**6,  # real API seq is unique per listing
        "channel": 1, "room": 1, "owner": "o", "title": "t", "stats": None,
    }


def test_schema_and_config():
    con = _con()
    if M.SCHEMA_VERSION != 5:
        fail(f"SCHEMA_VERSION={M.SCHEMA_VERSION}")
    until = M.cfg(con, "historian_snap_until_ts")
    if until != 1796947200:
        fail(f"until_ts={until}")
    if M.cfg(con, "historian_snap_until") != "2026-12-11 01:00 CET":
        fail(f"until label={M.cfg(con, 'historian_snap_until')}")
    if M.cfg(con, "historian_snap_daily_cap") != 1600:
        fail("daily cap")
    if M.cfg(con, "historian_snap_max_pages") != 4:
        fail("max pages")
    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for t in ("historian_listing_passes", "historian_listing_snapshots", "historian_listing_presence",
              "historian_listing_roster", "historian_listing_rank_log"):
        if t not in tables:
            fail(f"missing table {t}")
    cols = [r[1] for r in con.execute("PRAGMA table_info(historian_listing_snapshots)")]
    for c in ("pass_id", "pass_seen_at", "item_id", "shop_id", "listed_at", "api_seen_at"):
        if c not in cols:
            fail(f"missing snapshot col {c}")
    print("ok schema_and_config")
    return con


def test_rank_and_membership(con):
    # 25 scrolls, 25 nx; top 20 by sales
    for i in range(25):
        _price(con, 2040000 + i, f"Scroll {i}", sales=1000 - i, category="scrolls")
        _price(con, 1007000 + i, f"NX {i}", sales=500 - i, is_nx=1, category="equip")
    # an older 7d window must not win over the latest fetched_at
    _price(con, 2040000, "Scroll 0", sales=1, category="scrolls", fetched_at=M.now() - 86400)

    top_s = HS.top_items(con, "scrolls", 20)
    top_n = HS.top_items(con, "nx", 20)
    if len(top_s) != 20 or top_s[0]["item_id"] != 2040000 or top_s[0]["sales_7d"] != 1000:
        fail(f"scrolls top {top_s[:3]}")
    if top_s[-1]["item_id"] != 2040019:
        fail(f"scrolls last {top_s[-1]}")
    if len(top_n) != 20 or top_n[0]["item_id"] != 1007000 or top_n[-1]["item_id"] != 1007019:
        fail(f"nx top {top_n[0]} {top_n[-1]}")

    # first rank: no membership events
    s, n, day, ev = HS.ensure_roster(con, 20, ts=1_700_000_000)
    if ev:
        fail(f"first rank should be quiet, got {ev}")
    if len(s) != 20 or len(n) != 20:
        fail("roster size")

    # next Berlin day, swap ranks: 2040019 sales jump, 2040000 drop out of top 20
    tomorrow = 1_700_000_000 + 86400
    # bump 2040020 (was 21st) above 2040019 and drop 2040000 by inserting a newer 7d
    t = M.now() + 10
    _price(con, 2040020, "Scroll 20", sales=2000, category="scrolls", fetched_at=t)
    _price(con, 2040000, "Scroll 0", sales=0, category="scrolls", fetched_at=t)
    s2, n2, day2, ev2 = HS.ensure_roster(con, 20, ts=tomorrow)
    changes = {(e["change"], e["item_id"]) for e in ev2}
    if ("added", 2040020) not in changes:
        fail(f"expected added 2040020 in {ev2}")
    if ("removed", 2040000) not in changes:
        fail(f"expected removed 2040000 in {ev2}")
    log_n = con.execute("SELECT COUNT(*) FROM historian_listing_rank_log").fetchone()[0]
    if log_n < 2:
        fail(f"rank log {log_n}")
    print("ok rank_and_membership", day, "->", day2, "events", len(ev2))


def test_thin_and_skip(con):
    if HS.pass_size(5000, con) != (20, 0, None):
        fail(f"full {HS.pass_size(5000, con)}")
    n, th, _ = HS.pass_size(2999, con)
    if n != 10 or th != 1:
        fail(f"thin {n, th}")
    n, th, reason = HS.pass_size(1500, con)
    if n != 0 or th != 2 or "1500" not in (reason or ""):
        fail(f"skip at 1500: {n, th, reason}")
    n, th, reason = HS.pass_size(1499, con)
    if th != 2:
        fail(f"skip at 1499: {n, th, reason}")
    print("ok thin_and_skip")


def test_expire_flag(con):
    # still in the future
    if HS.maybe_expire(con):
        fail("should be active")
    row = con.execute("SELECT active FROM flags WHERE name='historian_snap_expired'").fetchone()
    if row and row["active"]:
        fail("flag should be off")
    # move end into the past
    con.execute("UPDATE config SET value='1' WHERE key='historian_snap_until_ts'")
    logs = []
    expired = HS.maybe_expire(con, logs.append)
    if not expired:
        fail("should have expired")
    if not any("EXPIRED" in str(x) for x in logs):
        fail(f"no EXPIRED log: {logs}")
    row = con.execute("SELECT active, detail FROM flags WHERE name='historian_snap_expired'").fetchone()
    if not row or not row["active"]:
        fail("flag not set")
    # second call must not log again
    logs2 = []
    HS.maybe_expire(con, logs2.append)
    if any("EXPIRED" in str(x) for x in logs2):
        fail("expired logged twice")
    # restore for later tests
    con.execute("UPDATE config SET value='1796947200' WHERE key='historian_snap_until_ts'")
    if HS.maybe_expire(con):
        fail("should be active again")
    print("ok expire_flag")


def test_pass_and_disappear(con):
    # Use a fresh suffix of items already ranked, plus listings
    listings = {
        2040001: [_L("s1", 2040001, 100, 1000, "A"), _L("s2", 2040001, 200, 1001, "A")],
        1007000: [_L("n1", 1007000, 50, 2000, "N")],
    }
    # only pull those two by shrinking top_n and thinning? easier: run_pass with remaining high
    # but roster for today may already exist from test_rank (20+20). That's fine; we only
    # need disappear logic on items we fetch. To keep the test cheap, set top_n=1 and rebuild? 
    # Today's roster already exists, ensure_roster will reuse it (20+20). So cap pages and
    # provide listings only for a couple; others return empty.
    d = FakeDaemon(con, listings, remaining=8000)
    # provide empty lists for other roster items so the pass completes
    for r in con.execute("SELECT item_id FROM historian_listing_roster"):
        d.listings_by_item.setdefault(r["item_id"], [])
    res = HS.run_pass(d)
    if res["status"] != "ok":
        fail(f"pass1 {res}")
    if res["calls"] != d.calls or res["calls"] < 2:
        fail(f"calls {res['calls']} vs {d.calls}")
    nsnap = con.execute("SELECT COUNT(*) FROM historian_listing_snapshots WHERE pass_id=?", (res["pass_id"],)).fetchone()[0]
    if nsnap != 3:
        fail(f"expected 3 snapshots, got {nsnap}")
    # second pass: s2 listing gone, s3 appears
    listings2 = {
        2040001: [_L("s1", 2040001, 100, 1000, "A"), _L("s3", 2040001, 300, 1002, "A")],
        1007000: [_L("n1", 1007000, 50, 2000, "N")],
    }
    for r in con.execute("SELECT item_id FROM historian_listing_roster"):
        listings2.setdefault(r["item_id"], [])
    d2 = FakeDaemon(con, listings2, remaining=8000)
    res2 = HS.run_pass(d2)
    if res2["n_disappeared"] < 1:
        fail(f"expected a disappearance, got {res2}")
    gone = con.execute(
        """SELECT shop_id, disappeared_at FROM historian_listing_presence
           WHERE item_id=2040001 AND shop_id='s2'"""
    ).fetchone()
    if not gone or not gone["disappeared_at"]:
        fail(f"s2 not marked disappeared: {gone}")
    tts = con.execute(
        "SELECT time_to_sell_listed, time_to_sell_observed FROM historian_time_to_sell WHERE shop_id='s2'"
    ).fetchone()
    if not tts:
        fail("view historian_time_to_sell missed s2")
    # s1 still present
    still = con.execute(
        "SELECT disappeared_at FROM historian_listing_presence WHERE shop_id='s1' AND item_id=2040001"
    ).fetchone()
    if still["disappeared_at"] is not None:
        fail("s1 should still be present")
    print("ok pass_and_disappear", "pass1", res["pass_no"], "pass2", res2["pass_no"], "gone", res2["n_disappeared"])


def test_skip_below_reserve(con):
    d = FakeDaemon(con, {}, remaining=1500)
    res = HS.run_pass(d)
    if res["status"] != "skipped" or d.calls != 0:
        fail(f"should skip at 1500: {res} calls={d.calls}")
    d2 = FakeDaemon(con, {}, remaining=2999)
    # thins to 10+10; we don't care about listings
    for r in con.execute("SELECT item_id FROM historian_listing_roster"):
        d2.listings_by_item.setdefault(r["item_id"], [])
    res2 = HS.run_pass(d2)
    if res2.get("thinned") != 1 or res2["n_scrolls"] != 10 or res2["n_nx"] != 10:
        fail(f"thin pass {res2}")
    print("ok skip_below_reserve")


def test_purpose_not_under_recurring_cap(con):
    pb = M.purpose_budgets(con)
    if pb.get("historian_snap_cap") != 1600:
        fail(f"snap cap not reserved: {pb}")
    # leftover should already have subtracted 1600 vs a compute without it
    # backfill leftover is limit - reserve - feed - prices - snap
    if "historian_snap_cap" not in pb:
        fail("missing historian_snap_cap in purpose_budgets")
    print("ok purpose_not_under_recurring_cap", "snap_cap", pb["historian_snap_cap"], "backfill", pb["backfill_cap"])


def test_import_pass_zero(con):
    # seed 40 fake done listing requests and matching listings
    t0, t1 = 1_795_700_000, 1_795_700_100
    for i, iid in enumerate(range(2040100, 2040140)):
        rid = 641 + i
        con.execute(
            """INSERT OR REPLACE INTO requests(id,kind,item_id,params,requested_by,priority,status,created_at,started_at,done_at,calls)
               VALUES(?, 'listings', ?, '{}', 'historian', 5, 'done', ?, ?, ?, 2)""",
            (rid, iid, t0, t0, t1),
        )
        con.execute(
            "INSERT OR IGNORE INTO items(item_id,name,first_seen,last_seen,is_nx,category) VALUES(?,?,?,?,0,'scrolls')",
            (iid, f"X{iid}", t0, t1),
        )
        L = _L(f"p0{i}", iid, 9, t0, f"X{iid}")
        M.upsert_listing(con, L, item_id=iid, source="item_listings")
        # upsert_listing uses now() for last_seen, which is 'now', not t0..t1 — so import
        # window would miss them. Fix last_seen into the window.
        con.execute(
            "UPDATE listings SET last_seen=?, first_seen=?, source='item_listings' WHERE item_id=?",
            (t0 + 1, t0, iid),
        )
    res = HS.maybe_import_pass_zero(con)
    if not res or res["pass_no"] != 0 or res["n_items"] != 40:
        fail(f"import {res}")
    if res["n_listings"] != 40:
        fail(f"expected 40 listings, got {res}")
    # idempotent
    if HS.maybe_import_pass_zero(con) is not None:
        fail("second import should no-op")
    print("ok import_pass_zero", res)


def main():
    con = test_schema_and_config()
    test_rank_and_membership(con)
    test_thin_and_skip(con)
    test_expire_flag(con)
    test_pass_and_disappear(con)
    test_skip_below_reserve(con)
    test_purpose_not_under_recurring_cap(con)
    test_import_pass_zero(con)
    print("ALL HISTORIAN SNAP TESTS PASSED")


if __name__ == "__main__":
    main()
