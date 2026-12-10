#!/usr/bin/env python3
"""Poll mesos.watch GET /v1/alerts/matches, dedupe, store in state.db (NEW file), push new hits to the relay.

  poller.py                       loop forever every poll_interval_s (config.json)
  poller.py --once                one poll, then exit
  poller.py --once --dry          one poll, print what would be pushed, push nothing
  poller.py --fixture F --once    use fixture file instead of the API (no network, no token)

Rate rules (Market Operator): the token's 60/min cap is shared with the collector, so at most 2 calls/min
here, ONE call per cycle (no retries), and on HTTP 429 sleep Retry-After then wait for the next cycle.
mesos.watch docs (api.html): "Alert and account calls: no daily limit, only the 60 a minute" - the matches
call does not count against the daily market-call budget.
Auth: alerts/token_loader.ensure_token() (env var or its locked file); the token goes to curl on stdin only.
Never prints the token. Read-only against the API; never touches alerts, switches, webhooks or the ledger.
"""
from __future__ import annotations
import argparse, json, sqlite3, subprocess, sys, time
from pathlib import Path
from common import HERE, MAPLE, Labels, cfg, hit_id, relay
from shop_match import shop_for

LAST_REMAINING = None
STATE = HERE / "state.db"
OVERLAP_S = 300
MIN_INTERVAL_S = 2           # fastest pace: 2 s = 30 calls/min (Ryan 12:18: 10 s is too slow, ideally 2-3 s)
RESERVE = 12                 # keep 20% of the shared 60/min bucket free for the collector / alert runner
MAX_INTERVAL_S = 30
WINDOW_S = 60


def db() -> sqlite3.Connection:
    c = sqlite3.connect(STATE)
    c.execute("CREATE TABLE IF NOT EXISTS seen (id TEXT PRIMARY KEY, at INTEGER, pushed INTEGER DEFAULT 0)")
    return c


def fetch_api(since: int) -> list[dict]:
    sys.path.insert(0, str(MAPLE / "alerts"))
    from token_loader import ensure_token
    tok = ensure_token()
    url = f"{cfg()['api_base']}/v1/alerts/matches?since={since}&limit=150"
    r = subprocess.run(["curl", "-s", "-D", "-", "-A", "AramoHitsPage/1.0", "--connect-timeout", "10", "--max-time", "30",
                        "-K", "-", "-w", "\n%{http_code}", url],
                       input='header = "Authorization: Bearer ' + tok + '"\n', capture_output=True, text=True, timeout=40)
    out, _, code = r.stdout.rpartition("\n")
    code = int(code or 0)
    hdr, _, body = out.partition("\n\n")
    while body.startswith("HTTP/"):
        hdr, _, body = body.partition("\n\n")
    if code == 429:
        wait = 30
        for line in hdr.splitlines():
            if line.lower().startswith("retry-after:"):
                try: wait = min(max(1, int(float(line.split(":", 1)[1]))), 300)
                except ValueError: pass
        print(f"429 from API; sleeping Retry-After {wait}s", flush=True)
        time.sleep(wait)
        return []
    if code != 200:
        print(f"API HTTP {code}; skipping this cycle", flush=True)
        return []
    global LAST_REMAINING
    for line in hdr.splitlines():
        if line.lower().startswith("x-ratelimit-remaining:"):
            try: LAST_REMAINING = int(float(line.split(":", 1)[1]))
            except ValueError: pass
    return json.loads(body).get("matches", [])



def load_fixture(path: str) -> list[dict]:
    d = json.loads(Path(path).read_text())
    ms = d["matches"]
    newest = max(m["at"] for m in ms)
    shift = int(time.time()) - 90 - newest        # newest fixture hit looks 90 s old
    return [{**m, "at": m["at"] + shift, "fixture": True} for m in ms]


def cycle(a, labels: Labels, c: sqlite3.Connection) -> int:
    if a.fixture:
        matches = load_fixture(a.fixture)
    else:
        row = c.execute("SELECT max(at) FROM seen").fetchone()[0]
        since = (row - OVERLAP_S) if row else int(time.time()) - 600
        matches = fetch_api(since)
    new = []
    for m in sorted(matches, key=lambda x: x["at"]):
        hid = hit_id(m)
        if c.execute("SELECT 1 FROM seen WHERE id=?", (hid,)).fetchone():
            continue
        L = labels.get(m["alert_id"])
        try:
            S = shop_for(m)          # read-only market.db: exact shop price + units behind this hit
        except Exception:
            S = {}
        new.append({"shop_price": S.get("shop_price"), "shop_qty": S.get("shop_qty"), "listing_ids": S.get("listing_ids"),
                    "scan_at": S.get("scan_at"), "id": hid, "at": m["at"], "alert_id": m["alert_id"], "item_id": m.get("item_id"), "name": m["name"],
                    "label": L["label"], "alert_label": L["alert_label"], "cap": L["cap"], "unit_price": m["unit_price"],
                    "channel": m.get("channel"), "room": m.get("room"), "owner": m.get("owner"),
                    "status": m.get("status", "sent"), "fixture": bool(m.get("fixture"))})
    if a.dry:
        print(f"DRY: {len(matches)} fetched, {len(new)} new; would push:")
        for h in new:
            print("  ", json.dumps(h, ensure_ascii=False))
        return len(new)
    if new:
        res = relay("POST", "/box/push", {"hits": new})
        c.executemany("INSERT OR IGNORE INTO seen (id, at, pushed) VALUES (?,?,1)", [(h["id"], h["at"]) for h in new])
        c.commit()
        print(f"pushed {len(new)} new hits, relay added {res.get('added')}", flush=True)
    return len(new)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--fixture")
    a = ap.parse_args()
    labels, c = Labels(), db()
    fast = max(MIN_INTERVAL_S, float(cfg().get("poll_interval_s", MIN_INTERVAL_S)))
    reserve = int(cfg().get("reserve_calls_per_min", RESERVE))
    own = []                                         # timestamps of our own API calls (rolling 60 s)
    while True:
        t0 = time.time()
        try:
            cycle(a, labels, c)
            if not a.fixture:
                own.append(t0)
        except Exception as e:                       # never die on one bad cycle
            print("cycle error:", type(e).__name__, str(e)[:200], flush=True)
        if a.once:
            return 0
        own = [t for t in own if t > time.time() - WINDOW_S]
        interval = fast
        if LAST_REMAINING is not None:
            # others' calls in the last minute ~= 60 - remaining - ours; spend at most what keeps `reserve` free
            others = max(0, 60 - LAST_REMAINING - len(own))
            allowed = max(1, 60 - reserve - others)          # poller calls/min we may make
            interval = max(fast, WINDOW_S / allowed)
            interval = min(interval, MAX_INTERVAL_S)
        time.sleep(max(0.5, interval - (time.time() - t0)))   # interval counted from cycle start


if __name__ == "__main__":
    sys.exit(main())
