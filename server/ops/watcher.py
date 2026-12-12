"""Post-patch data watcher (runs every 5 min from aramo-watcher.timer).

1. Feed: when fresh post-patch listings (mesos.watch's own seen_at, under 15 min old) show up in 3 checks in a row, send
   Ryan one phone notice (POST /box/notice). It never switches alerts on: that stays his button. When mesos.watch's newest
   listing is over 30 min old the feed is marked stalled: a notice goes out only while the switch is ON (he is shopping), and
   the data-back notice is sent again once the feed has been fresh for 3 checks. Each outage has its own notice keys, because
   the site sends one notice per key per 6 h. (The site's automatic hold already stops alerts at 15 min.)
2. Plays: once there are at least 300 post-patch sales, re-run the scroll analysis on post-patch sales only (SINCE = patch) and
   rebuild site-feeds/plays.json (push_feeds.py then sends it to the Plays tab). Again every 6 h, or sooner when the number of
   post-patch sales has doubled. The first post-patch rebuild sends one notice (key plays-post).
State in ops/state/watcher.json; log in ops/logs/watcher.log.
"""
from __future__ import annotations
import os, sqlite3, subprocess, sys, time
from common import DATA_TS, MAPLE, PATCH_TS, STATE, jload, jsave, log, site

DB = MAPLE / "data" / "market.db"
ANALYSIS = MAPLE / "analysis"
ST = STATE / "watcher.json"
MIN_SALES = 300
STALL = 1800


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


def feed_step(st: dict, fresh: int, newest, now: int, on: bool) -> list:
    """Updates streak / back_at / stalled_at in st and returns the notices to send as (key, title, body)."""
    out = []
    st["streak"] = st.get("streak", 0) + 1 if fresh > 0 else 0
    if st.get("back_at") and not st.get("stalled_at") and now - int(newest or 0) > STALL:
        st["stalled_at"] = now
        if on:
            out.append((f"data-stalled-{now}", "mesos.watch data stopped", f"No new listings for {(now - int(newest or 0)) // 60} min. "
                        "Alerts are on hold until it's back."))
    elif st["streak"] >= 3 and (not st.get("back_at") or st.get("stalled_at")):
        gap = st.pop("stalled_at", None)
        st["back_at"] = now
        out.append((f"data-back-{gap}" if gap else "data-back", "mesos.watch data is back", f"Fresh listings again ({fresh:,} in the last 15 min). "
                    + ("Alerts can send." if on else "Alerts stay off until you press On.")))
    return out


def notice(key: str, title: str, body: str, tab: str = "status") -> None:
    try:
        r = site("POST", "/box/notice", {"key": key, "title": title, "body": body, "tab": tab}, key="feed.secret")
        log(f"notice {key}: {r}")
    except Exception as e:
        log(f"notice {key} failed:", type(e).__name__, str(e)[:160])


def rebuild() -> bool:
    env = {**os.environ, "SINCE": str(DATA_TS)}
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
    was = st.get("stalled_at")
    for n in feed_step(st, c["fresh"], c["newest"], now, (jload(STATE / "switch.json", {}) or {}).get("state") == "on"):
        notice(*n)
    if st.get("stalled_at") != was:
        log("feed stalled" if st.get("stalled_at") else f"feed back after {(now - was) // 60} min")
    if st.get("back_at") and not st.get("stalled_at") and c["sales"] >= MIN_SALES:
        due = not st.get("rebuilt_at") or now - st["rebuilt_at"] > 6 * 3600 or c["sales"] >= 2 * st.get("rebuilt_sales", 0)
        if due and rebuild():
            first = not st.get("rebuilt_at")
            st.update(rebuilt_at=now, rebuilt_sales=c["sales"])
            if first:
                notice("plays-post", "Plays refreshed on post-patch prices", f"Built from {c['sales']:,} post-patch sales. Check the Plays tab before you shop.", "plays")
    if st.get("last_log", 0) < now - 3600 or c["fresh"] != st.get("last_fresh"):
        log(f"fresh listings {c['fresh']}, post-patch sales {c['sales']}, streak {st['streak']}, feed {'stalled' if st.get('stalled_at') else 'ok' if st.get('back_at') else 'not back yet'}")
        st.update(last_log=now, last_fresh=c["fresh"])
    jsave(ST, st)


if __name__ == "__main__":
    main()
