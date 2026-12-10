#!/usr/bin/env python3
"""CLI for the WINDIA market db. Read-only queries run directly; API pulls are queued
for the daemon (it owns the rate limiter and quota counters).

  mwctl.py status [--json]
  mwctl.py pull sales <item_id> [--days 90] [--max-pages 10] [--by NAME] [--priority N] [--wait]
  mwctl.py pull listings <item_id> [--max-pages 3] [--wait]
  mwctl.py pull prices <id,id,...> [--days 30|7] [--stats 'watk:67,slots:7'] [--wait]   # --stats: exact-copy price, max 10 ids
  mwctl.py pull smegas [--q 'wts item:"work gloves"'] [--max-pages 1] [--wait]
  mwctl.py pull credits [--wait]
  mwctl.py request <id>            # show one request's result
  mwctl.py watch list | add <id> [--source S --priority N --notes T] | remove <id>
  mwctl.py sql "SELECT ..."        # read-only
  mwctl.py config [key value]
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwlib as M


def ro():
    con = M.connect()
    M.init_db(con)
    return con


def status(con, as_json=False):
    s = dict(con.execute("SELECT * FROM collector_status WHERE id=1").fetchone())
    q = M.quota_state(con)
    pid_alive = False
    if s.get("pid"):
        try:
            os.kill(s["pid"], 0); pid_alive = True
        except OSError:
            pass
    flags = [dict(r) for r in con.execute("SELECT * FROM flags WHERE active=1")]
    stale_row = con.execute("SELECT * FROM flags WHERE name='stale_feed'").fetchone()
    stale_feed = dict(stale_row) if stale_row else {"name": "stale_feed", "active": 0, "detail": None, "since": None}
    cnt = lambda sql: con.execute(sql).fetchone()[0]
    bf = [dict(r) for r in con.execute("""SELECT job, status, COUNT(*) n, SUM(pages) pages, SUM(rows) rows,
             MIN(oldest_ts) oldest, MAX(newest_ts) newest FROM backfill_progress GROUP BY job, status""")]
    data = {
        "daemon": {**s, "pid_alive": pid_alive, "heartbeat_age_s": (M.now() - s["heartbeat_at"]) if s.get("heartbeat_at") else None},
        "quota": {k: q[k] for k in ("day", "limit", "our_used", "server_remaining", "server_remaining_at", "remaining", "used_account", "reset_at")},
        "quota_breakdown": {k: q["row"].get(k) for k in ("feed_calls", "prices_calls", "backfill_calls", "ondemand_calls", "refused_429", "our_other_calls")},
        "flags": flags,
        "stale_feed": stale_feed,
        "sales_tape": M.tape_freshness(con),
        "counts": {"items": cnt("SELECT COUNT(*) FROM items"), "watchlist": cnt("SELECT COUNT(*) FROM watchlist WHERE active=1"),
                   "listings": cnt("SELECT COUNT(*) FROM listings"), "sales": cnt("SELECT COUNT(*) FROM sales"),
                   "price_rows": cnt("SELECT COUNT(*) FROM price_summaries"), "smegas": cnt("SELECT COUNT(*) FROM smegas"),
                   "api_calls_logged": cnt("SELECT COUNT(*) FROM api_calls"),
                   "queued_requests": cnt("SELECT COUNT(*) FROM requests WHERE status IN ('queued','running')")},
        "coverage": {"sales_min": cnt("SELECT MIN(sold_at) FROM sales"), "sales_max": cnt("SELECT MAX(sold_at) FROM sales"),
                     "listings_min": cnt("SELECT MIN(listed_at) FROM listings WHERE listed_at>0"),
                     "listings_max": cnt("SELECT MAX(listed_at) FROM listings")},
        "backfill": bf,
    }
    if as_json:
        print(json.dumps(data, indent=1, default=str)); return
    d, B = data["daemon"], M.berlin
    print(f"Daemon: state={d['state']} pid={d['pid']} alive={pid_alive} heartbeat={B(d['heartbeat_at'])} (age {d['heartbeat_age_s']}s)")
    print(f"  started={B(d['started_at'])} last_feed_poll={B(d['last_feed_poll_at'])} new_last_poll={d['last_feed_new']} "
          f"latest_seq={d['latest_seq']} feed_interval={d['feed_interval_s']}s last_prices={B(d['last_prices_at'])} detail={d['detail']}")
    poll_age = (M.now() - d["last_feed_poll_at"]) if d.get("last_feed_poll_at") else None
    sf = data["stale_feed"]
    sf_state = "ACTIVE" if sf.get("active") else "inactive"
    sf_detail = (sf.get("detail") or "flagged") if sf.get("active") else "ok"
    print(f"  Feed: poll_age={None if poll_age is None else str(int(poll_age))+'s'} stale_feed={sf_state}"
          f"{(' since '+B(sf['since'])) if sf.get('active') and sf.get('since') else ''}: {sf_detail}")
    qq = data["quota"]
    rem = qq['remaining'] if qq['server_remaining'] is not None else f"UNVERIFIED (no market call logged today; est {qq['remaining']})"
    print(f"Quota {qq['day']} (UTC day; resets {B(qq['reset_at'])}): limit={qq['limit']} remaining={rem} "
          f"(server header @ {B(qq['server_remaining_at'])}) account_used={qq['used_account']} ours={qq['our_used']} breakdown={data['quota_breakdown']}")
    try:
        pb = M.purpose_budgets(con)
        print(f"Budgets (from server limit {pb['limit']}): feed_cap={pb['feed_cap']}/day  prices~{pb['prices_day']}/day  "
              f"reserve={pb['reserve']}  backfill_leftover={pb['backfill_cap']}/day  watchlist={pb['n_watch']}")
    except Exception as e:
        print("Budgets: (unavailable:", e, ")")
    tf = M.tape_freshness(con)
    oa = tf["oldest_pull_age_s"]
    ss = con.execute("SELECT * FROM flags WHERE name='stale_sales'").fetchone()
    print(f"Sales tape: watchlist={tf['watchlist_n']} oldest_sales_pull_age={'n/a' if oa is None else str(int(oa//60))+' min'} "
          f"over_{tf['stale_limit_s']//3600}h_or_never={tf['over_stale_limit']} (never in 4d: {tf['never_pulled_4d']}) "
          f"24h_coverage_ok={tf['coverage_24h_ok']}/{tf['watchlist_n']} "
          f"median_newest_sale_age={'n/a' if tf['wl_median_newest_sale_age_s'] is None else str(int(tf['wl_median_newest_sale_age_s']//60))+' min'} "
          f"| other stored items={tf['tape_nonwl_n']} pulled<6h={tf['tape_nonwl_pulled_6h']} "
          f"| stale_sales={'ACTIVE: '+(ss['detail'] or '') if ss and ss['active'] else 'inactive'}")
    print("Flags:", ", ".join(f"{f['name']} since {B(f['since'])}: {f['detail']}" for f in flags) or "none")
    print("Counts:", data["counts"])
    c = data["coverage"]
    print(f"Coverage: sales {B(c['sales_min'])} .. {B(c['sales_max'])}; listings listed_at {B(c['listings_min'])} .. {B(c['listings_max'])}")
    for r in bf:
        print(f"Backfill {r['job']}/{r['status']}: jobs={r['n']} pages={r['pages']} rows={r['rows']} span {B(r['oldest'])} .. {B(r['newest'])}")


# Default on-demand priorities: Flip Scout stays ahead of Historian when --priority is omitted.
PULL_PRIORITY = {"flip_scout": 20, "historian": 5}
DEFAULT_PULL_PRIORITY = 10


def enqueue(con, kind, item_id, params, by, wait, priority=None):
    if priority is None:
        priority = PULL_PRIORITY.get((by or "").lower(), DEFAULT_PULL_PRIORITY)
    cur = con.execute(
        "INSERT INTO requests(kind,item_id,params,requested_by,priority,created_at) VALUES(?,?,?,?,?,?)",
        (kind, item_id, json.dumps(params), by, int(priority), M.now()))
    rid = cur.lastrowid
    print(f"queued request {rid} ({kind} item={item_id} priority={priority} {params})")
    if wait:
        t0 = time.time()
        while time.time() - t0 < 600:
            r = con.execute("SELECT status,result,calls,rows FROM requests WHERE id=?", (rid,)).fetchone()
            if r["status"] in ("done", "error"):
                print(f"{r['status']}: calls={r['calls']} rows={r['rows']} result={r['result']}"); return
            time.sleep(2)
        print("still pending after 600s (is the daemon running?)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("status"); s.add_argument("--json", action="store_true")
    p = sp.add_parser("pull"); p.add_argument("kind", choices=["sales", "listings", "prices", "smegas", "credits"])
    p.add_argument("target", nargs="?"); p.add_argument("--days", type=int); p.add_argument("--max-pages", type=int)
    p.add_argument("--q"); p.add_argument("--stats"); p.add_argument("--by", default=os.environ.get("USER", "cli")); p.add_argument("--wait", action="store_true")
    p.add_argument("--priority", type=int, default=None, help="higher runs first; default flip_scout=20, historian=5, else 10")
    r = sp.add_parser("request"); r.add_argument("id", type=int)
    w = sp.add_parser("watch"); w.add_argument("action", choices=["list", "add", "remove"]); w.add_argument("item_id", nargs="?", type=int)
    w.add_argument("--source", default="manual"); w.add_argument("--priority", type=int, default=60); w.add_argument("--notes")
    w.add_argument("--by", default=os.environ.get("USER", "cli"))
    q = sp.add_parser("sql"); q.add_argument("query")
    c = sp.add_parser("config"); c.add_argument("key", nargs="?"); c.add_argument("value", nargs="?")
    a = ap.parse_args()
    con = ro()
    if a.cmd == "status":
        status(con, a.json)
    elif a.cmd == "pull":
        params = {}
        if a.days: params["days"] = a.days
        if a.max_pages: params["max_pages"] = a.max_pages
        if a.q is not None: params["q"] = a.q
        if a.stats:
            if a.kind != "prices": sys.exit("--stats only with prices")
            if len([x for x in a.target.split(",") if x.strip()]) > 10: sys.exit("max 10 ids with --stats")
            params["stats"] = a.stats
        item = None
        if a.kind in ("sales", "listings"):
            if not a.target: sys.exit("item_id required")
            item = int(a.target)
        elif a.kind == "prices":
            if not a.target: sys.exit("ids required")
            params["ids"] = a.target
        if a.kind == "sales" and params.get("days", 30) > 90: sys.exit("days <= 90")
        enqueue(con, a.kind, item, params, a.by, a.wait, a.priority)
    elif a.cmd == "request":
        print(json.dumps(dict(con.execute("SELECT * FROM requests WHERE id=?", (a.id,)).fetchone() or {}), indent=1))
    elif a.cmd == "watch":
        if a.action == "list":
            for row in con.execute("SELECT * FROM watchlist ORDER BY active DESC, priority DESC, item_id"):
                print(dict(row))
        elif a.action == "add":
            name = (con.execute("SELECT name FROM items WHERE item_id=?", (a.item_id,)).fetchone() or [None])[0]
            con.execute("""INSERT INTO watchlist(item_id,name,source,priority,added_at,added_by,notes,active) VALUES(?,?,?,?,?,?,?,1)
                ON CONFLICT(item_id) DO UPDATE SET active=1, source=excluded.source, priority=excluded.priority, notes=COALESCE(excluded.notes, watchlist.notes)""",
                        (a.item_id, name, a.source, a.priority, M.now(), a.by, a.notes))
            print("watching", a.item_id, name)
        else:
            con.execute("UPDATE watchlist SET active=0 WHERE item_id=?", (a.item_id,)); print("unwatched", a.item_id)
    elif a.cmd == "sql":
        rcon = M.sqlite3.connect(f"file:{M.DB_PATH}?mode=ro", uri=True, timeout=30); rcon.row_factory = M.sqlite3.Row
        for row in rcon.execute(a.query):
            print(dict(row))
    elif a.cmd == "config":
        if a.key and a.value is not None:
            con.execute("INSERT INTO config VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (a.key, a.value))
        for row in con.execute("SELECT * FROM config ORDER BY key"):
            print(f"{row[0]} = {row[1]}")


if __name__ == "__main__":
    main()
