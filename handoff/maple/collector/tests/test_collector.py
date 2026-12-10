#!/usr/bin/env python3
"""Offline tests for the collector (temp DB + mock API). No real token, no live market calls."""
import json, os, sqlite3, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
COL = HERE.parent
sys.path.insert(0, str(COL))
sys.path.insert(0, str(HERE))

# Isolate from the live DB / token before importing mwlib.
TMP = Path(tempfile.mkdtemp(prefix="mwtest-"))
os.environ["MW_DB"] = str(TMP / "market.db")
os.environ["MW_BASE_URL"] = "http://127.0.0.1:0"  # replaced once the mock listens
os.environ["MESOS_WATCH_TOKEN"] = "test-token-not-real"

import mwlib as M  # noqa: E402


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def test_sale_quantities():
    assert M.sale_quantities({"quantity": 0}) == (1, 0)
    assert M.sale_quantities({"quantity": 5}) == (5, 5)
    assert M.sale_quantities({"quantity": None}) == (1, None)
    assert M.sale_quantities({}) == (1, None)
    print("ok sale_quantities")


def test_upsert_and_backfill():
    con = M.connect(str(TMP / "market.db"))
    M.init_db(con)
    S0 = {"sold_at": 100, "unit_price": 9, "quantity": 0, "shop_id": "s1", "owner": "a", "title": "t", "stats": None, "time_to_sell": None}
    S1 = {"sold_at": 101, "unit_price": 9, "quantity": 2, "shop_id": "s1", "owner": "a", "title": "t", "stats": None, "time_to_sell": 10}
    Smiss = {"sold_at": 102, "unit_price": 9, "shop_id": "s1", "owner": "a", "title": "t", "stats": None}
    assert M.upsert_sale(con, 2040001, S0)
    assert M.upsert_sale(con, 2040001, S1)
    assert M.upsert_sale(con, 2040001, Smiss)
    rows = {r["sold_at"]: r for r in con.execute("SELECT sold_at,quantity,quantity_raw FROM sales WHERE item_id=2040001")}
    if rows[100]["quantity"] != 1 or rows[100]["quantity_raw"] != 0:
        fail(f"qty=0 row stored wrong: {dict(rows[100])}")
    if rows[101]["quantity"] != 2 or rows[101]["quantity_raw"] != 2:
        fail(f"qty=2 row stored wrong: {dict(rows[101])}")
    if rows[102]["quantity"] != 1 or rows[102]["quantity_raw"] is not None:
        fail(f"missing qty row stored wrong: {dict(rows[102])}")
    # local payload backfill for a pre-existing compat row
    con.execute("INSERT INTO sales(world,item_id,sold_at,unit_price,quantity,quantity_raw,time_to_sell,shop_id,owner,title,variant,fetched_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                ("windia", 2040002, 200, 3, 1, None, None, "sx", "o", "t", "", M.now()))
    payload = TMP / "sales.json"
    payload.write_text(json.dumps({"2040002": {"sales": [{"sold_at": 200, "unit_price": 3, "quantity": 0, "shop_id": "sx", "stats": None}]}}))
    stats = M.backfill_quantity_raw(con, paths=[str(payload)])
    raw = con.execute("SELECT quantity, quantity_raw FROM sales WHERE item_id=2040002 AND sold_at=200").fetchone()
    if raw["quantity"] != 1 or raw["quantity_raw"] != 0:
        fail(f"backfill missed: {dict(raw)} stats={stats}")
    if stats["matched"] < 1:
        fail(f"backfill matched 0: {stats}")
    print("ok upsert_and_backfill", stats)
    return con


def test_do_not_restore(con):
    M.kv_set(con, "do_not_restore_requests", "471-484")
    con.execute("INSERT INTO requests(id,kind,item_id,params,requested_by,priority,status,created_at) VALUES(471,'sales',1,'{}','progression_advisor',10,'queued',0)")
    n = M.enforce_do_not_restore(con)
    st = con.execute("SELECT status,result FROM requests WHERE id=471").fetchone()
    if n != 1 or st["status"] != "cancelled" or "crafting paused" not in (st["result"] or ""):
        fail(f"restore guard failed n={n} {dict(st)}")
    print("ok do_not_restore")


def test_mock_server_sales():
    port_file = TMP / "port"
    proc = subprocess.Popen([sys.executable, str(HERE / "mock_server.py"), "0"], cwd=str(HERE),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # mock binds sys.argv[1]; 0 is not valid for this server (it uses int(argv[1])). Use a fixed free port.
    proc.kill()
    sock = __import__("socket")
    s = sock.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    proc = subprocess.Popen([sys.executable, str(HERE / "mock_server.py"), str(port)], cwd=str(HERE))
    os.environ["MW_BASE_URL"] = f"http://127.0.0.1:{port}"
    # re-import base URL used by already-loaded module
    M.BASE_URL = os.environ["MW_BASE_URL"]
    time.sleep(0.3)
    try:
        db = TMP / "mock.db"
        con = M.connect(str(db)); M.init_db(con)
        api = M.Client(con, log=lambda *a: None)
        body = api.get("/v1/credits", {}, purpose="startup", market=False)
        if body.get("plan") != "tycoon":
            fail(f"credits {body}")
        sales = api.get("/v1/items/2040001/sales", {"days": 1, "limit": 150}, purpose="ondemand:sales:test")
        zeros = ones = 0
        for S in sales.get("sales") or []:
            M.upsert_sale(con, 2040001, S)
            if S.get("quantity") == 0:
                zeros += 1
            else:
                ones += 1
        raw0 = con.execute("SELECT COUNT(*) FROM sales WHERE item_id=2040001 AND quantity_raw=0").fetchone()[0]
        compat1 = con.execute("SELECT COUNT(*) FROM sales WHERE item_id=2040001 AND quantity=1").fetchone()[0]
        if zeros == 0:
            fail("mock sold no quantity=0 rows")
        if raw0 != zeros:
            fail(f"raw0={raw0} payload_zeros={zeros}")
        # every 0-raw row must have compatibility quantity 1
        bad = con.execute("SELECT COUNT(*) FROM sales WHERE item_id=2040001 AND quantity_raw=0 AND quantity!=1").fetchone()[0]
        if bad:
            fail(f"{bad} rows have raw 0 but quantity!=1")
        # prices + listings just to prove the mock still serves the collector
        pr = api.get("/v1/prices", {"ids": "2040001", "days": 7}, purpose="prices")
        if not pr.get("items"):
            fail("prices empty")
        fd = api.get("/v1/listings", {"limit": 10}, purpose="feed")
        if not fd.get("listings"):
            fail("feed empty")
        print(f"ok mock_server_sales zeros={zeros} ones={ones} raw0={raw0} compat1={compat1}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()


def test_tape_groups_and_freshness():
    """Watchlist/tape recurring group against the mock API: first pass pulls everything, second pass pulls nothing (not due),
    freshness helper reports the watchlist as fresh."""
    sock = __import__("socket")
    sk = sock.socket(); sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]; sk.close()
    proc = subprocess.Popen([sys.executable, str(HERE / "mock_server.py"), str(port)], cwd=str(HERE))
    M.BASE_URL = f"http://127.0.0.1:{port}"
    time.sleep(0.3)
    try:
        import importlib, daemon as D, recurring as R
        db = TMP / "tape.db"
        M.DB_PATH = str(db)
        M.connect.__defaults__ = (str(db),)   # Daemon() calls connect() with the default path
        con = M.connect(str(db)); M.init_db(con)
        for k in ("recurring_ledger_path", "recurring_awaylog_path", "recurring_alert_labels_path"):
            con.execute("INSERT OR REPLACE INTO config VALUES(?,?)", (k, "/nonexistent/none"))
        now = M.now()
        for iid, name in ((2040001, "A"), (2070000, "B"), (4000000, "C")):
            con.execute("INSERT INTO watchlist(item_id,name,source,priority,active,added_at) VALUES(?,?,?,?,1,?)", (iid, name, "test", 50, now))
        # one non-watchlist stored item recent enough to join the 'tape' group
        con.execute("INSERT INTO sales(world,item_id,sold_at,unit_price,quantity,quantity_raw,shop_id,variant,fetched_at) VALUES('windia',1082002,?,5,1,1,'s','',?)", (now - 3600, now))
        con.close()
        d = D.Daemon()
        d.api = M.Client(d.con, log=lambda *a: None)
        d.next_feed = 10**12          # keep between_jobs from polling the feed in this test
        res = R.run_pass(d)
        if res["watchlist"] != 3 or res["tape"] != 1:
            fail(f"first tape pass counts wrong: {res}")
        n_sales = d.con.execute("SELECT COUNT(DISTINCT item_id) FROM sales").fetchone()[0]
        if n_sales < 4:
            fail(f"tape pass stored sales for {n_sales} items")
        tf = M.tape_freshness(d.con)
        if tf["over_stale_limit"] != 0 or tf["watchlist_n"] != 3:
            fail(f"freshness wrong: {tf}")
        c0 = d.con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0]
        res2 = R.run_pass(d)
        c1 = d.con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0]
        if res2["watchlist"] != 0 or res2["tape"] != 0 or c1 != c0:
            fail(f"second pass should skip not-due jobs: {res2} calls {c1-c0}")
        # stale_sales detection: age every watchlist pull by editing api_calls timestamps (test DB only)
        d.con.execute("UPDATE api_calls SET ts=ts-4*3600 WHERE endpoint LIKE '/v1/items/%/sales'")
        tf2 = M.tape_freshness(d.con)
        if tf2["over_stale_limit"] != 3:
            fail(f"stale_sales detection wrong: {tf2}")
        print("ok tape_groups_and_freshness", res, "second", {k: res2[k] for k in ('watchlist', 'tape')})
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()


def main():
    test_sale_quantities()
    con = test_upsert_and_backfill()
    test_do_not_restore(con)
    test_mock_server_sales()
    test_tape_groups_and_freshness()
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
