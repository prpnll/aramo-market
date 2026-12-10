#!/usr/bin/env python3
"""AM-25 sales-gap backfill governor. Only enqueues requests into the collector daemon queue via mwctl.py
(no API calls of its own, no token access). Priority 8 (< alert pulls 15). Gated on the live quota:
  before reset : remaining - 3000 reserve - hours_left * other_rate - slice worst case >= 0
  fresh day    : account calls used today <= 15000*elapsed_frac + 2500   (linear pace + gap allowance)
Pauses (and keeps re-checking every 5 min) when the gate fails; resumes automatically, incl. after the 01:00 reset."""
import json, os, sqlite3, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
COLL = os.path.dirname(HERE)
sys.path.insert(0, COLL)
import mwlib as M
DB = "/workspace/maple/data/market.db"
STATE = os.path.join(HERE, "state.json")
LOG = os.path.join(HERE, "gapfill.log")
BY, PRIO, DAYS, MAXP, BATCH, RESERVE = "market_operator:am25-gap", 8, 7, 2, 10, 3000
STRICT_DAY = "2026-12-05"   # day the backfill started: projection rule (reserve must survive until the 01:00 reset)
ONEOFF = ("market_operator:am2", "market_operator:7638", "x", BY)

def log(s):
    with open(LOG, "a") as f: f.write(time.strftime("%F %T ") + s + "\n")

def ro():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=30); c.row_factory = sqlite3.Row; return c

def load():
    try: return json.load(open(STATE))
    except Exception: return {"attempted": {}, "calls": 0, "paused_since": None}

def save(st):
    json.dump(st, open(STATE + ".tmp", "w")); os.replace(STATE + ".tmp", STATE)

def group(r):
    iid, cat = r["item_id"], r["category"]
    if not cat:
        s = str(iid)
        if s[0] == "1": cat = "equips"
        elif s.startswith("204"): cat = "scrolls"
        elif s[0] == "4": cat = "etc"
        else: cat = "other"
    if cat == "weapons": cat = "equips"
    return cat if cat in ("etc", "scrolls", "equips") else "other"

def todo(st):
    con = ro()
    rows = con.execute("""SELECT i.item_id,i.name,i.category,i.feed_listing_count FROM items i
        WHERE EXISTS(SELECT 1 FROM listings l WHERE l.item_id=i.item_id)
          AND NOT EXISTS(SELECT 1 FROM sales s WHERE s.item_id=i.item_id)
        ORDER BY i.feed_listing_count DESC""").fetchall()
    order = {"etc": 0, "scrolls": 1, "equips": 2, "other": 3}
    out = [(order[group(r)], -r["feed_listing_count"], r["item_id"], group(r)) for r in rows if str(r["item_id"]) not in st["attempted"]]
    out.sort()
    return out

def other_rate(con):
    """steady non-gapfill, non one-off calls per hour, trailing 120 min, + 100/h steady tape (24h cadence).
    Excluded: requests by am2*/7638*/x/gapfill (their calls are purpose 'ondemand:<kind>:<rid>'), recurring:tape (one-off first looks
    of newly filled items) and backfill:* (daemon one-off backfill of the AM-24 catalyst watchlist adds)."""
    now = int(time.time())
    mine = {str(r[0]) for r in con.execute("""SELECT id FROM requests WHERE started_at>? AND (requested_by LIKE 'market_operator:am2%'
        OR requested_by LIKE 'market_operator:7638%' OR requested_by='x')""", (now - 7300,))}
    n = 0
    for (p,) in con.execute("SELECT purpose FROM api_calls WHERE ts>?", (now - 7200,)):
        if p.startswith("recurring:tape") or p.startswith("backfill:") or p.startswith("historian_snap"): continue   # historian snaps paused 10:58
        if p.startswith("ondemand:") and p.rsplit(":", 1)[-1] in mine: continue
        n += 1
    return max(500.0, n / 2.0 + 100.0)

def gate(slice_worst):
    con = ro()
    q = M.quota_state(con)
    now = time.time()
    hours_left = max(0.0, (q["reset_at"] - now) / 3600.0)
    elapsed_frac = 1 - hours_left / 24.0
    if q['day'] != STRICT_DAY:    # a later quota day (after the 01:00 reset): linear pace rule
        used = q["used_account"]
        lim = 15000 * elapsed_frac + 2500
        ok = used + slice_worst <= lim and q["remaining"] - slice_worst > RESERVE + 300
        return ok, f"fresh-day used={used} line={lim:.0f} remaining={q['remaining']}", q
    rate = other_rate(con)
    need = hours_left * rate
    head = q["remaining"] - RESERVE - need - slice_worst
    return head >= 0, f"remaining={q['remaining']} hours_left={hours_left:.2f} other_rate={rate:.0f}/h need={need:.0f} headroom={head:.0f}", q

def enqueue(iid, grp="other"):
    maxp = MAXP if grp == "etc" else 1
    out = subprocess.run([sys.executable, os.path.join(COLL, "mwctl.py"), "pull", "sales", str(iid), "--days", str(DAYS),
                          "--max-pages", str(maxp), "--priority", str(PRIO), "--by", BY], capture_output=True, text=True, timeout=60).stdout
    return int(out.split("request")[1].split()[0])

def wait(rids, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        con = ro()
        rows = con.execute(f"SELECT id,status,calls,rows,result FROM requests WHERE id IN ({','.join(map(str, rids))})").fetchall()
        if all(r["status"] in ("done", "error") for r in rows): return rows
        time.sleep(5)
    return con.execute(f"SELECT id,status,calls,rows,result FROM requests WHERE id IN ({','.join(map(str, rids))})").fetchall()

def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9
    st = load(); n = 0
    log(f"start; maxn={maxn}")
    while n < maxn:
        t = todo(st)
        if not t: log("DONE: nothing left"); break
        batch = t[:BATCH]
        ok, why, q = gate(2 * sum(MAXP if b[3] == "etc" else 1 for b in batch))   # x2: the daemon tape group re-pulls each new item once
        if not ok:
            if not st.get("paused_since"):
                st["paused_since"] = time.time(); log(f"PAUSE (gate fail): {why}; {len(t)} items left"); save(st)
            time.sleep(300); continue
        if st.get("paused_since"):
            log(f"RESUME: {why}"); st["paused_since"] = None
        rids = {}
        for _, _, iid, grp in batch:
            rids[enqueue(iid, grp)] = (iid, grp)
        rows = wait(list(rids))
        back = 0
        for r in rows:
            iid, grp = rids[r["id"]]
            res = json.loads(r["result"] or "{}") if r["status"] == "done" else {"err": (r["result"] or "")[:120]}
            st["attempted"][str(iid)] = {"rid": r["id"], "grp": grp, "status": r["status"], "calls": r["calls"], "rows": r["rows"],
                                         "more": res.get("more"), "err": res.get("err")}
            st["calls"] += r["calls"] or 0
            if r["status"] == "error" and "429" in (r["result"] or ""): back = 130
        n += len(batch); save(st)
        log(f"batch {len(batch)} items ({batch[0][3]}) calls={sum((r['calls'] or 0) for r in rows)} total_calls={st['calls']} | {why}")
        if back: log("429 seen; backing off"); time.sleep(back)
        time.sleep(3)
    log("exit")

if __name__ == "__main__":
    main()
