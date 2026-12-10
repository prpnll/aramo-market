#!/usr/bin/env python3
"""15-minute overnight health check for Ryan's shop monitoring (one run per call; healthcheck_loop.sh repeats it).

Checks (read-only DB access, NO mesos.watch calls of its own; never prints/logs the token or secrets):
  token   last real API responses in api_calls (401/403, auth_error state, auth flag); token source (env/file) and
          whether the running daemon's token differs from the file (hash compare in memory only).
  daemon  supervisor + daemon pids alive, heartbeat < 10 min, newest-listings feed polled < 15 min ago and advanced
          (latest_seq grew since the previous run). Quota-paused feed (remaining <= hard stop) is a warning, not a restart.
  shop    every item in Ryan's current shop (ledger LISTED rows + feed-derived Aramo shop) had a listings pull within
          shop_fresh_max_s (default 1800 s); the collector's 15-min shop pass is the thing that makes this true.
  logger  Flip Scout's log_confirmed_sales.py loop (+ Discord ledger_watch.py that feeds it) running, and its per-pass
          heartbeat (flip-scout/state/confirmed_sales.heartbeat) newer than LOGGER_STALE_S (3600 s); stale -> warn.
On failure: auto-fix (token: re-load via token_loader.ensure_token and restart supervisor/daemon so it picks the token up;
daemon/shop: restart; logger: restart), re-check, log to logs/healthcheck.log. A fix that fails twice in a row for the same
check writes a line to logs/healthcheck-ALERT.log.
"""
import hashlib, json, os, sqlite3, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "logs", "healthcheck.log")
ALERT = os.path.join(HERE, "logs", "healthcheck-ALERT.log")
STATE = os.path.join(HERE, "run", "healthcheck_state.json")
DB = "/workspace/maple/data/market.db"
LOGGER_DIR = "/workspace/maple/flip-scout/scripts"
LOGGER_PID = "/workspace/maple/flip-scout/state/confirmed_sales.pid"
# AM-45: the logger writes its own log to flip-scout/state/confirmed_sales.log (opened per line). The old path
# flip-scout/log_confirmed_sales.log was never written by the loop (always empty), so its age grew for days.
LOGGER_LOG = os.environ.get("MW_LOGGER_LOG", "/workspace/maple/flip-scout/state/confirmed_sales.log")
# AM-45: per-pass heartbeat written by log_confirmed_sales.py after each loop pass (poll 60 s).
LOGGER_HEARTBEAT = os.environ.get("MW_LOGGER_HEARTBEAT", "/workspace/maple/flip-scout/state/confirmed_sales.heartbeat")
# Threshold: normal heartbeat cadence is 60 s (one per pass). The box is suspended for ~25-48 min at a time about
# 3x a night (03:15-07:05); in those windows every process stops, and the largest such gap since Dec 7 is 2881 s.
# 3600 s = 60 missed passes, above the largest observed suspension, so suspensions do not false-alarm. The
# healthcheck loop runs every 900 s, so a hung logger is flagged within about 75 min.
LOGGER_STALE_S = int(os.environ.get("MW_LOGGER_STALE_S", "3600"))
WATCH_PID = "/workspace/maple/discord/state/ledger_watch.pid"
sys.path.insert(0, HERE)
sys.path.insert(0, "/workspace/maple/alerts")

def ts(): return time.strftime("%F %T %Z")
def log(msg, path=LOG):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as f: f.write(f"{ts()} {msg}\n")

def con():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=30)
    c.row_factory = sqlite3.Row
    return c

def cfgv(c, key, default):
    r = c.execute("SELECT value FROM config WHERE key=?", (key,)).fetchone()
    try: return int(r[0]) if r else default
    except (TypeError, ValueError): return default

def pid_ok(path, needle=None):
    try:
        pid = int(open(path).read().strip())
        os.kill(pid, 0)
        if needle:
            cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
            if needle not in cmd: return None
        return pid
    except Exception:
        return None

def sh(cmd, timeout=120, cwd=HERE):
    try:
        r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr)[-300:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"

def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"streak": {}, "last_seq": None, "last_run": 0}

def save_state(s):
    tmp = STATE + ".tmp"; json.dump(s, open(tmp, "w")); os.replace(tmp, STATE)

# ------------------------------------------------------------------ checks
def daemon_token_drift():
    """True/False/None: does the running daemon's env token differ from the file token? (hash compare, never printed)"""
    try:
        import token_loader
        pid = pid_ok(os.path.join(HERE, "run", "daemon.pid"), "daemon.py")
        if not pid: return None
        env = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
        dt = next((e.split(b"=", 1)[1] for e in env if e.startswith(b"MESOS_WATCH_TOKEN=")), None)
        if dt is None: return None
        ft = token_loader.TOKEN_FILE.read_text().strip().encode() if token_loader._file_ok(token_loader.TOKEN_FILE) else None
        if not ft: return None
        return hashlib.sha256(dt.strip()).digest() != hashlib.sha256(ft).digest()
    except Exception:
        return None

def check_token(c):
    try:
        import token_loader
        src = token_loader.token_source()
    except Exception as e:
        return "fail", f"token_loader import failed: {type(e).__name__}"
    st = c.execute("SELECT state FROM collector_status WHERE id=1").fetchone()
    auth_flag = c.execute("SELECT active FROM flags WHERE name='auth'").fetchone()
    rows = c.execute("SELECT id, ts, status FROM api_calls WHERE market=1 AND status IS NOT NULL AND status<>0 ORDER BY id DESC LIMIT 25").fetchall()
    if src == "none":
        return "fail", "token unavailable (env unset, file missing/refused/empty)"
    bad = rows and rows[0]["status"] in (401, 403)
    if bad or (st and st["state"] == "auth_error") or (auth_flag and auth_flag["active"]):
        return "fail", f"401/403 or auth_error (last status {rows[0]['status'] if rows else None}, state {st['state'] if st else None}, src {src})"
    ok = [r for r in rows if r["status"] == 200]
    age = int(time.time() - ok[0]["ts"]) if ok else None
    drift = daemon_token_drift()
    note = f"src={src} last_200_age={age}s drift={'yes' if drift else 'no' if drift is False else '?'}"
    if age is None or age > 900:
        return "warn", f"no 200 response in 15 min ({note}); last statuses {[r['status'] for r in rows[:5]]}"
    return "ok", note

def quota_paused(c):
    q = c.execute("SELECT server_remaining FROM quota_daily ORDER BY quota_day DESC LIMIT 1").fetchone()
    hard = cfgv(c, "feed_hard_stop_calls", 50); reserve = cfgv(c, "reserve_calls", 1500)
    rem = q["server_remaining"] if q and q["server_remaining"] is not None else None
    return rem, hard, reserve

def check_daemon(c, state):
    sup = pid_ok(os.path.join(HERE, "run", "supervisor.pid"), "supervisor.sh")
    dae = pid_ok(os.path.join(HERE, "run", "daemon.pid"), "daemon.py")
    cs = c.execute("SELECT * FROM collector_status WHERE id=1").fetchone()
    now = time.time()
    hb = int(now - cs["heartbeat_at"]) if cs and cs["heartbeat_at"] else None
    fp = int(now - cs["last_feed_poll_at"]) if cs and cs["last_feed_poll_at"] else None
    seq = cs["latest_seq"] if cs else None
    rem, hard, reserve = quota_paused(c)
    note = f"sup={'up' if sup else 'DOWN'} daemon={'up' if dae else 'DOWN'} hb_age={hb}s feed_age={fp}s seq={seq} remaining={rem}"
    if not sup or not dae: return "fail", note
    if hb is None or hb > 600: return "fail", note + " heartbeat stale"
    if rem is not None and rem <= hard: return "warn", note + " quota-paused (hard stop), not restarting"
    if fp is None or fp > 900: return "fail", note + " feed not polled in 15 min"
    prev = state.get("last_seq")
    if prev is not None and seq is not None and seq <= prev and now - state.get("last_run", 0) >= 600:
        return "fail", note + f" feed did not advance since last run (prev seq {prev})"
    return "ok", note

def shop_items(c):
    import recurring
    return recurring.shop_item_set(c)

def check_shop(c):
    now = time.time()
    try: items = shop_items(c)
    except Exception as e: return "warn", f"could not build shop item set: {type(e).__name__}: {e}"
    if not items: return "ok", "no shop items (no LISTED rows / no current Aramo shop)"
    fresh = cfgv(c, "shop_fresh_max_s", 1800)
    enabled = cfgv(c, "shop_pass_enabled", 1)
    rem, hard, reserve = quota_paused(c)
    stale, ages = [], []
    for iid, name in items.items():
        r = c.execute("SELECT MAX(pulled_at) FROM item_listing_pulls WHERE item_id=?", (iid,)).fetchone()[0]
        age = int(now - r) if r else None
        ages.append(age if age is not None else 10**9)
        if age is None or age > fresh: stale.append(f"{name}({'never' if age is None else str(age // 60) + 'm'})")
    sp = c.execute("SELECT value FROM meta WHERE key='shop_pass_last'").fetchone()
    spa = int(now - float(sp[0])) if sp else None
    cs = c.execute("SELECT started_at FROM collector_status WHERE id=1").fetchone()
    just_started = bool(cs and cs["started_at"] and now - cs["started_at"] < 300)
    oldest = "never" if max(ages) >= 10**9 else f"{max(ages)//60}m"
    note = f"items={len(items)} oldest_listing_scan={oldest} shop_pass_age={'%dm' % (spa // 60) if spa is not None else 'never'}"
    if not stale: return "ok", note
    if just_started: return "warn", note + " daemon restarted <5 min ago, first shop pass pending; stale: " + ", ".join(stale)
    if not enabled: return "warn", note + " shop pass disabled by config; stale: " + ", ".join(stale)
    if rem is not None and rem <= reserve: return "warn", note + f" budget-paused (remaining {rem} <= reserve {reserve}); stale: " + ", ".join(stale)
    if spa is not None and spa <= fresh: return "warn", note + " pass is running but some items failed: " + ", ".join(stale)
    return "fail", note + " shop pass not running; stale: " + ", ".join(stale)

def check_logger():
    lg = pid_ok(LOGGER_PID, "log_confirmed_sales.py")
    wt = pid_ok(WATCH_PID, "ledger_watch.py")
    try: lage = int(time.time() - os.path.getmtime(LOGGER_LOG))
    except OSError: lage = None
    hage = None
    try:
        hb = json.load(open(LOGGER_HEARTBEAT))
        hage = int(time.time() - float(hb["at"]))
        if lg and hb.get("pid") not in (None, lg):
            hage_note = f" heartbeat_pid={hb.get('pid')}!=logger_pid={lg}"
        else:
            hage_note = ""
    except Exception:
        hage_note = ""
    note = (f"logger={'up' if lg else 'DOWN'} ledger_watch={'up' if wt else 'DOWN'} "
            f"heartbeat_age={'missing' if hage is None else str(hage) + 's'} "
            f"logger_log_age={'missing' if lage is None else str(lage) + 's'} stale_after={LOGGER_STALE_S}s{hage_note}")
    if not lg or not wt: return "fail", note
    # AM-45: alive but not completing passes -> warn (reported, no auto-restart of the logger).
    if hage is None: return "warn", note + " no heartbeat file (logger not writing heartbeats?)"
    if hage > LOGGER_STALE_S: return "warn", note + " logger heartbeat stale (alive but not completing passes)"
    return "ok", note


# dry-run deal watcher (/workspace/maple/deal-watcher): file-only, no network, not wired to alerts or pings
DW_DIR = "/workspace/maple/deal-watcher"
def check_dealwatch():
    sup = pid_ok(os.path.join(DW_DIR, "run", "supervisor.pid"), "supervisor.sh")
    age = None
    try:
        st = json.load(open(os.path.join(DW_DIR, "status.json")))
        age = int(time.time() - float(st.get("last_cycle_at") or 0))
        dry = bool(st.get("dry_run"))
    except Exception:
        dry = None
    note = f"sup={'up' if sup else 'DOWN'} cycle_age={age}s dry_run={dry}"
    if not sup or age is None or age > 600: return "fail", note
    return "ok", note

def fix_dealwatch():
    sup = pid_ok(os.path.join(DW_DIR, "run", "supervisor.pid"), "supervisor.sh")
    if sup:   # alive but stale: stop then start
        sh("./stop.sh", 60, DW_DIR); time.sleep(3)
    sh("./start.sh", 60, DW_DIR)
    end = time.time() + 300
    while time.time() < end:
        if check_dealwatch()[0] == "ok": return True
        time.sleep(10)
    return False

# ------------------------------------------------------------------ fixes
def restart_daemon(hard=False):
    """Restart supervisor+daemon through start.sh (token via token_loader). hard=True terminates the supervisor first
    (not stop.sh: that also kills the watchdog loop)."""
    if hard:
        sup = pid_ok(os.path.join(HERE, "run", "supervisor.pid"), "supervisor.sh")
        dae = pid_ok(os.path.join(HERE, "run", "daemon.pid"), "daemon.py")
        for pid in (sup,):
            if pid:
                try: os.kill(pid, 15)
                except Exception: pass
        end = time.time() + 30
        while time.time() < end and (pid_ok(os.path.join(HERE, "run", "supervisor.pid"), "supervisor.sh") or
                                     (dae and _alive(dae))):
            time.sleep(1)
        if dae and _alive(dae):
            try: os.kill(dae, 9)
            except Exception: pass
            time.sleep(2)
        try: os.remove(os.path.join(HERE, "run", "supervisor.pid"))
        except OSError: pass
    rc, out = sh("./start.sh", 60)
    return rc

def _alive(pid):
    try: os.kill(pid, 0); return True
    except Exception: return False

def wait_for(pred, secs=180, step=10):
    end = time.time() + secs
    while time.time() < end:
        try:
            c = con()
            try:
                if pred(c): return True
            finally: c.close()
        except Exception: pass
        time.sleep(step)
    return False

def fix_daemon():
    t0 = time.time()
    sup = pid_ok(os.path.join(HERE, "run", "supervisor.pid"), "supervisor.sh")
    restart_daemon(hard=bool(sup))      # alive-but-hung: full stop/start; dead: plain start
    def ok(c):
        cs = c.execute("SELECT heartbeat_at,last_feed_poll_at FROM collector_status WHERE id=1").fetchone()
        return cs and cs["heartbeat_at"] and cs["heartbeat_at"] > t0 and (cs["last_feed_poll_at"] or 0) > t0
    return wait_for(ok, 240)

def fix_token():
    try:
        import token_loader
        token_loader.ensure_token()            # re-load from env/0600 file; raises if unavailable (value never printed)
    except Exception as e:
        return False
    t0 = time.time()
    mx = None
    c = con(); mx = c.execute("SELECT MAX(id) FROM api_calls").fetchone()[0] or 0; c.close()
    restart_daemon(hard=True)                  # a running daemon keeps its old token in its env; restart picks up the file
    def ok(c):
        r = c.execute("SELECT status FROM api_calls WHERE id>? AND market=1 AND status IS NOT NULL AND status<>0 ORDER BY id", (mx,)).fetchall()
        return any(x[0] == 200 for x in r) and not any(x[0] in (401, 403) for x in r[-3:])
    return wait_for(ok, 240)

def fix_shop():
    t0 = time.time()
    restart_daemon(hard=True)                  # daemon picks up code/config and runs a shop pass immediately
    def ok(c):
        r = c.execute("SELECT value FROM meta WHERE key='shop_pass_last'").fetchone()
        return bool(r) and float(r[0]) > t0
    return wait_for(ok, 300)

def fix_logger():
    lg = pid_ok(LOGGER_PID, "log_confirmed_sales.py")
    wt = pid_ok(WATCH_PID, "ledger_watch.py")
    if not lg:
        sh(f"nohup setsid python3 log_confirmed_sales.py --loop --poll 60 >> {LOGGER_LOG} 2>&1 < /dev/null &", 10, LOGGER_DIR)
    if not wt:
        sh("/workspace/maple/discord/watch_ctl.sh ensure", 60, "/workspace/maple/discord")
    time.sleep(8)
    return bool(pid_ok(LOGGER_PID, "log_confirmed_sales.py")) and bool(pid_ok(WATCH_PID, "ledger_watch.py"))

# ------------------------------------------------------------------ main
def main():
    state = load_state()
    streak = state.setdefault("streak", {})
    parts, fixlines = [], []

    def handle(name, fn, fixfn, recheck):
        c = con()
        try: status, detail = fn(c)
        finally: c.close()
        if status == "fail":
            fixlines.append(f"FAIL {name}: {detail}")
            try: fixed = fixfn()
            except Exception as e: fixed = False; fixlines.append(f"fix {name} raised {type(e).__name__}: {e}")
            c = con()
            try: status2, detail2 = recheck(c)
            finally: c.close()
            if fixed and status2 != "fail":
                streak[name] = 0
                fixlines.append(f"FIXED {name}: now {status2} ({detail2})")
                status, detail = "fixed", detail2
            else:
                streak[name] = streak.get(name, 0) + 1
                fixlines.append(f"FIX-FAILED {name} (streak {streak[name]}): {detail2}")
                status, detail = "FAIL", detail2
                if streak[name] >= 2:
                    log(f"ALERT {name}: auto-fix failed {streak[name]} runs in a row: {detail2}", ALERT)
        else:
            streak[name] = 0
        parts.append(f"{name}={status}[{detail}]")
        return status

    cs = con().execute("SELECT latest_seq FROM collector_status WHERE id=1").fetchone()
    seq_now = cs["latest_seq"] if cs else None

    dstat = handle("daemon", lambda c: check_daemon(c, state), fix_daemon, lambda c: check_daemon(c, {}))
    handle("token", lambda c: check_token(c), fix_token, lambda c: check_token(c))
    handle("shop", lambda c: check_shop(c), fix_shop, lambda c: check_shop(c))
    handle("logger", lambda c: check_logger(), fix_logger, lambda c: check_logger())
    handle("dealwatch", lambda c: check_dealwatch(), fix_dealwatch, lambda c: check_dealwatch())

    cs = con().execute("SELECT latest_seq FROM collector_status WHERE id=1").fetchone()
    state["last_seq"] = cs["latest_seq"] if cs else seq_now
    state["last_run"] = time.time()
    save_state(state)
    for l in fixlines: log(l)
    log("HEALTH " + " ".join(parts))
    print(f"{ts()} HEALTH " + " ".join(parts))
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        log(f"HEALTHCHECK-ERROR {type(e).__name__}: {e}")
        raise
