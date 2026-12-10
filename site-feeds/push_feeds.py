"""Pushes the Status and Plays feeds to aramoflips.com. Runs on the server (aramo) every 2 minutes from aramo-feeds.timer.

Status: what the server can see for itself. Every time is the source's own time where one exists (mesos.watch's seen_at /
sold_at), kept apart from when we fetched it. Nothing here proves mesos.watch is correct; it shows what we received.
Plays : site-feeds/plays.json as built by analysis/build_plays.py, pushed when it changes (and once an hour anyway).

Secret: /workspace/maple/hits-page/secrets/feed.secret (0600, user aramo; the site keeps only its SHA-256 as FEED_HASH, which opens /box/plays and /box/status and nothing else). Never printed or logged.
Run by hand: sudo -u aramo python3 -I /workspace/maple/site-feeds/push_feeds.py
"""
import hashlib, json, os, sqlite3, subprocess, sys, time, urllib.request

BASE = "/workspace/maple"
DB = f"{BASE}/data/market.db"
FEEDS = f"{BASE}/site-feeds"
SECRET = os.environ.get("ARAMO_SECRET_FILE", f"{BASE}/hits-page/secrets/feed.secret")
RELAY_LOG = f"{BASE}/hits-page/logs/relay.log"
SITE = os.environ.get("ARAMO_SITE", "https://aramoflips.com")  # override only for testing a throwaway copy
STATE = f"{FEEDS}/.last_plays_sha" + ("" if SITE == "https://aramoflips.com" else ".test")
PATCH_TS = 1796828500  # Dec 9 2026 15:01:40 UTC, maintenance start


def q1(cur, sql, *a):
    r = cur.execute(sql, a).fetchone()
    return r if r else (None,)


def market():
    now = int(time.time())
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
    cur = con.cursor()
    # Listings: mesos.watch's own seen_at, among listings our collector saw in the last 30 minutes.
    lst_seen, lst_live = q1(cur, "SELECT MAX(seen_at), COUNT(*) FROM listings WHERE last_seen > ?", now - 1800)
    lst_post = q1(cur, "SELECT COUNT(*) FROM listings WHERE last_seen > ? AND seen_at > ?", now - 1800, PATCH_TS)[0]
    sale_at = q1(cur, "SELECT MAX(sold_at) FROM sales")[0]
    sale_post = q1(cur, "SELECT COUNT(*) FROM sales WHERE sold_at > ?", PATCH_TS)[0]
    call = cur.execute("SELECT ts, status, daily_remaining, daily_limit, error FROM api_calls ORDER BY id DESC LIMIT 1").fetchone()
    ok_at = q1(cur, "SELECT MAX(ts) FROM api_calls WHERE status BETWEEN 200 AND 299")[0]
    rem = cur.execute("SELECT daily_remaining, daily_limit FROM api_calls WHERE daily_remaining IS NOT NULL ORDER BY id DESC LIMIT 1").fetchone()
    fails = q1(cur, "SELECT COUNT(*) FROM api_calls WHERE ts > ? AND (status IS NULL OR status >= 400)", now - 3600)[0]
    calls_h = q1(cur, "SELECT COUNT(*) FROM api_calls WHERE ts > ?", now - 3600)[0]
    con.close()
    return {
        "listings": {"newest_seen_at": lst_seen, "live_rows": lst_live, "post_patch_rows": lst_post},
        "sales": {"newest_sold_at": sale_at, "post_patch_rows": sale_post},
        "api": {"last_call_at": call[0] if call else None, "last_status": call[1] if call else None,
                "last_ok_at": ok_at, "remaining": rem[0] if rem else None, "limit": rem[1] if rem else None,
                "calls_1h": calls_h, "failed_1h": fails, "last_error": (call[4] or "")[:120] if call else None},
    }


def active(unit):
    try:
        return subprocess.run(["systemctl", "is-active", unit], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return "unknown"


def relay():
    up = down = fwd = None
    try:
        with open(RELAY_LOG, "rb") as f:
            f.seek(0, 2); f.seek(max(0, f.tell() - 200000))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        lines = []
    for ln in lines:
        try:
            ts = int(time.mktime(time.strptime(ln[:19], "%Y-%m-%d %H:%M:%S")))
        except ValueError:
            continue
        body = ln[20:]
        if body.startswith(("READY", "RESUMED")):
            up = ts
        elif body.startswith(("gateway closed", "gateway error", "fatal", "heartbeat not acked", "invalid session", "server asked")):
            down = ts
        elif body.startswith("msg ") and "ingest 2" in body:
            fwd = ts
    return {"service": active("aramo-relay"), "connected_at": up, "dropped_at": down, "last_forward_at": fwd}


def notes():
    try:
        with open(f"{FEEDS}/status_notes.json") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"changes": [], "problems": [{"text": "status_notes.json missing on the server"}]}


def post(path, body, key):
    req = urllib.request.Request(SITE + path, data=json.dumps(body, separators=(",", ":")).encode(), method="POST",
                                 headers={"content-type": "application/json", "authorization": "Bearer " + key,
                                          "user-agent": "aramo-feeds/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status


def main():
    with open(SECRET) as f:
        key = f.read().strip()
    tz = time.strftime("%Y-%m-%d %H:%M:%S")
    st = {"at": int(time.time()), "patch_ts": PATCH_TS, "collector": {"service": active("aramo-collector")},
          "relay": relay(), "notes": notes()}
    try:
        st.update(market())
    except Exception as e:
        st["market_error"] = type(e).__name__
    try:
        st["disk_free_gb"] = round(os.statvfs(BASE).f_bavail * os.statvfs(BASE).f_frsize / 1e9, 1)
    except OSError:
        pass
    code = post("/box/status", st, key)
    out = f"{tz} status {code}"
    try:
        raw = open(f"{FEEDS}/plays.json", "rb").read()
        sha = hashlib.sha256(raw).hexdigest()
        last = open(STATE).read().split() if os.path.exists(STATE) else ["", "0"]
        if sha != last[0] or time.time() - float(last[1]) > 3600:
            out += f"; plays {post('/box/plays', json.loads(raw), key)}"
            with open(STATE, "w") as f:
                f.write(f"{sha} {time.time():.0f}")
    except OSError:
        out += "; plays.json missing"
    print(out, flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(time.strftime("%Y-%m-%d %H:%M:%S"), "error", type(e).__name__, str(e)[:120], flush=True)
        sys.exit(1)
