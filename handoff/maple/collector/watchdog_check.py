#!/usr/bin/env python3
"""Watchdog decision helper. Prints one status line; never prints a token."""
import os, sqlite3, time
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
out = {"alive": 0, "hb_age": 99999, "feed_age": 99999, "remaining": -1, "hard": 50,
       "quota_paused": 0, "action": "ok", "reason": ""}
try:
    if os.path.exists("run/supervisor.pid") and os.path.exists("run/daemon.pid"):
        for name in ("supervisor.pid", "daemon.pid"):
            pid = int(open("run/" + name).read().strip() or 0)
            os.kill(pid, 0)
        out["alive"] = 1
except (OSError, ValueError):
    out["alive"] = 0
try:
    c = sqlite3.connect("/workspace/maple/data/market.db", timeout=10)
    c.row_factory = sqlite3.Row
    st = c.execute("SELECT heartbeat_at, last_feed_poll_at FROM collector_status WHERE id=1").fetchone()
    now = time.time()
    if st and st["heartbeat_at"]:
        out["hb_age"] = int(now - st["heartbeat_at"])
    if st and st["last_feed_poll_at"]:
        out["feed_age"] = int(now - st["last_feed_poll_at"])
    q = c.execute("SELECT server_remaining FROM quota_daily ORDER BY quota_day DESC LIMIT 1").fetchone()
    if q and q["server_remaining"] is not None:
        out["remaining"] = int(q["server_remaining"])
    hard = c.execute("SELECT value FROM config WHERE key='feed_hard_stop_calls'").fetchone()
    if hard:
        out["hard"] = int(hard[0])
    wd = c.execute("SELECT value FROM config WHERE key='watchdog_stale_feed_s'").fetchone()
    stale_after = int(wd[0]) if wd else 1800
    out["quota_paused"] = 1 if (out["remaining"] != -1 and out["remaining"] <= out["hard"]) else 0
    fl = c.execute("SELECT active, detail FROM flags WHERE name='quota_low'").fetchone()
    if fl and fl["active"] and fl["detail"] and "hard_stop" in (fl["detail"] or "") and "paused" in (fl["detail"] or ""):
        out["quota_paused"] = 1
    if out["alive"] != 1 or out["hb_age"] >= 600:
        out["action"] = "restart"
        out["reason"] = "process_or_heartbeat"
    elif out["feed_age"] >= stale_after:
        nowi = int(now)
        det = f"last feed poll {out['feed_age']//60} min ago (watchdog)"
        prev = c.execute("SELECT active FROM flags WHERE name='stale_feed'").fetchone()
        if prev:
            c.execute("UPDATE flags SET active=1, detail=?, updated_at=?, since=CASE WHEN active=1 THEN since ELSE ? END WHERE name='stale_feed'",
                      (det, nowi, nowi))
        else:
            c.execute("INSERT INTO flags(name,active,since,updated_at,detail) VALUES('stale_feed',1,?,?,?)",
                      (nowi, nowi, det))
        c.execute("INSERT INTO flag_events(ts,name,active,detail) VALUES(?,?,1,?)", (nowi, "stale_feed", det))
        c.commit()
        if out["quota_paused"]:
            out["action"] = "flag_only"
            out["reason"] = "stale_feed_quota_paused"
        else:
            out["action"] = "restart"
            out["reason"] = "stale_feed"
    else:
        out["action"] = "ok"
        out["reason"] = "healthy"
except Exception:
    out["action"] = "restart"
    out["reason"] = "check_error"
# stale_sales: any active watchlist item whose last successful sales pull is older than stale_sales_s (flag only, never restarts)
try:
    sys_path = HERE
    import sys
    sys.path.insert(0, HERE)
    import mwlib as M
    c2 = M.connect()
    tf = M.tape_freshness(c2)
    nowi = int(time.time())
    cur = c2.execute("SELECT active FROM flags WHERE name='stale_sales'").fetchone()
    was = bool(cur["active"]) if cur else False
    if tf["over_stale_limit"] > 0:
        oldest = "never" if tf["never_pulled_4d"] else f"{int((tf['oldest_pull_age_s'] or 0)//60)} min"
        det = (f"{tf['over_stale_limit']} watchlist item(s) with sales pull older than {tf['stale_limit_s']//3600}h "
               f"(oldest {oldest}; never in 4d {tf['never_pulled_4d']}); ids {tf['stale_item_ids'][:8]}")
        M.set_flag(c2, "stale_sales", True, det)
        out["stale_sales"] = tf["over_stale_limit"]
    else:
        if was:
            M.set_flag(c2, "stale_sales", False)
        out["stale_sales"] = 0
except Exception as e:
    out["stale_sales"] = -1
print("alive={alive} hb_age={hb_age} feed_age={feed_age} remaining={remaining} hard={hard} quota_paused={quota_paused} action={action} reason={reason} stale_sales={stale_sales}".format(**out))
