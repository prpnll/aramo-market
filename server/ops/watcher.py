"""Post-patch data watcher (runs every 5 min from aramo-watcher.timer).

1. Data back: when fresh post-patch listings (mesos.watch's own seen_at, under 15 min old) show up in 3 checks in a row, send
   Ryan one phone notice (POST /box/notice, key data-back). It never switches alerts on: that stays his button.
2. Plays: once there are at least 300 post-patch sales, re-run the scroll analysis on post-patch sales only (SINCE = patch) and
   rebuild site-feeds/plays.json (push_feeds.py then sends it to the Plays tab). Again every 6 h, or sooner when the number of
   post-patch sales has doubled. The first post-patch rebuild sends one notice (key plays-post).
State in ops/state/watcher.json; log in ops/logs/watcher.log.
"""
from __future__ import annotations
import os, sqlite3, subprocess, sys, time
from common import MAPLE, PATCH_TS, STATE, jload, jsave, log, site

DB = MAPLE / "data" / "market.db"
ANALYSIS = MAPLE / "analysis"
ST = STATE / "watcher.json"
MIN_SALES = 300


def counts() -> dict:
    now = int(time.time())
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        fresh = con.execute("SELECT COUNT(*) FROM listings WHERE seen_at>? AND seen_at>?", (PATCH_TS, now - 900)).fetchone()[0]
        sales = con.execute("SELECT COUNT(*) FROM sales WHERE sold_at>?", (PATCH_TS,)).fetchone()[0]
        newest = con.execute("SELECT MAX(seen_at) FROM listings").fetchone()[0]
    finally:
        con.close()
    return {"fresh": fresh, "sales": sales, "newest": newest}


def notice(key: str, title: str, body: str, tab: str = "status") -> None:
    try:
        r = site("POST", "/box/notice", {"key": key, "title": title, "body": body, "tab": tab}, key="feed.secret")
        log(f"notice {key}: {r}")
    except Exception as e:
        log(f"notice {key} failed:", type(e).__name__, str(e)[:160])


def rebuild() -> bool:
    env = {**os.environ, "SINCE": str(PATCH_TS)}
    for args, extra in ((["scroll_plays.py"], {}), (["scroll_routes.py"], {"DAYS": "14"}), (["scroll_routes.py"], {"DAYS": "7"}), (["build_plays.py"], {})):
        r = subprocess.run([sys.executable, "-I", str(ANALYSIS / args[0])], env={**env, **extra}, capture_output=True, text=True, timeout=1800, cwd=str(MAPLE))
        if r.returncode != 0:
            log(f"rebuild failed at {args[0]}: {(r.stderr or r.stdout).strip()[-300:]}")
            return False
    log("plays rebuilt on post-patch sales:", r.stdout.strip()[-200:])
    return True


def main() -> None:
    st = jload(ST, {}) or {}
    c, now = counts(), int(time.time())
    st["streak"] = st.get("streak", 0) + 1 if c["fresh"] > 0 else 0
    if st["streak"] >= 3 and not st.get("back_at"):
        st["back_at"] = now
        notice("data-back", "mesos.watch data is back", f"Fresh post-patch listings for 15 min ({c['fresh']} in the last 15 min). "
               "Plays refresh as sales come in. Alerts stay off until you press On.")
    if st.get("back_at") and c["sales"] >= MIN_SALES:
        due = not st.get("rebuilt_at") or now - st["rebuilt_at"] > 6 * 3600 or c["sales"] >= 2 * st.get("rebuilt_sales", 0)
        if due and rebuild():
            first = not st.get("rebuilt_at")
            st.update(rebuilt_at=now, rebuilt_sales=c["sales"])
            if first:
                notice("plays-post", "Plays refreshed on post-patch prices", f"Built from {c['sales']:,} post-patch sales. Check the Plays tab before you shop.", "plays")
    if st.get("last_log", 0) < now - 3600 or c["fresh"] != st.get("last_fresh"):
        log(f"fresh listings {c['fresh']}, post-patch sales {c['sales']}, streak {st['streak']}, back {'yes' if st.get('back_at') else 'no'}")
        st.update(last_log=now, last_fresh=c["fresh"])
    jsave(ST, st)


if __name__ == "__main__":
    main()
