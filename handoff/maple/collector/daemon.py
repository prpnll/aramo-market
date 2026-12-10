#!/usr/bin/env python3
"""WINDIA market collector daemon. Start via ./start.sh (supervised). See README.md."""
import fcntl, json, math, os, signal, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mwlib as M
from mwlib import ApiError, cfg, now

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "logs", "collector.log")
STOP = False


def log(*a):
    line = time.strftime("%Y-%m-%d %H:%M:%S %Z ") + " ".join(str(x) for x in a)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    if os.path.exists(LOG) and os.path.getsize(LOG) > 20_000_000:
        os.replace(LOG, LOG + ".1")
    with open(LOG, "a") as f:
        f.write(line + "\n")


def _sig(*_):
    global STOP
    STOP = True


class Daemon:
    def __init__(self):
        self.con = M.connect()
        M.init_db(self.con)
        self.api = M.Client(self.con, log)
        self.next_feed = 0
        self.next_prices = 0
        self.consec_err = 0
        self.feed_pages_hist = []      # pages actually needed per poll (recent)
        self.interval = cfg(self.con, "feed_interval_s")
        self.last_seq_advance = now()
        self.backfill_pause_until = 0
        self.next_recurring = 0
        self.next_shop = 0
        self._in_shop = False
        self.recurring_retry_at = 0
        self.next_historian_snap = 0
        self.historian_snap_retry_at = 0
        self.log_fn = log

    # ---------------------------------------------------------- helpers
    def status(self, **kw):
        kw["heartbeat_at"] = now()
        sets = ", ".join(f"{k}=?" for k in kw)
        self.con.execute(f"UPDATE collector_status SET {sets} WHERE id=1", tuple(kw.values()))

    def _sleep(self, seconds):
        """Sleep in short chunks so SIGTERM is noticed and the heartbeat stays fresh."""
        end = time.time() + max(0, seconds)
        while time.time() < end and not STOP:
            self.status()
            time.sleep(min(5, max(0, end - time.time())))
        return STOP

    def call(self, path, params, purpose):
        retries = max(0, int(cfg(self.con, "http500_retries")))
        raw = str(cfg(self.con, "http500_backoff_s"))
        delays = []
        for x in raw.split(","):
            try:
                delays.append(int(x.strip()))
            except ValueError:
                pass
        delays = delays or [20, 60, 120]
        retryable = {0, 500, 502, 503}
        last = None
        for attempt in range(retries + 1):
            try:
                body = self.api.get(path, params, purpose=purpose, market=(path != "/v1/credits"))
                self.consec_err = 0
                M.set_flag(self.con, "api_errors", False)
                if path != "/v1/credits":
                    M.check_world(body)
                    M.set_flag(self.con, "maintenance", bool(isinstance(body, dict) and body.get("maintenance")),
                               "API answered maintenance=true" if isinstance(body, dict) and body.get("maintenance") else None)
                M.set_flag(self.con, "auth", False)
                return body
            except ApiError as e:
                last = e
                if e.status in retryable and attempt < retries:
                    delay = delays[min(attempt, len(delays) - 1)]
                    log(f"HTTP {e.status} on {path} attempt {attempt+1}/{retries+1}; retry in {delay}s")
                    self.status(state="retry_backoff", detail=f"HTTP {e.status} retry {attempt+1}/{retries+1} {path}")
                    if self._sleep(delay):
                        raise
                    continue
                if e.status in (401, 403):
                    M.set_flag(self.con, "auth", True, f"HTTP {e.status} {str(e.body)[:150]} on {path}")
                    log("AUTH error", e.status, path, str(e.body)[:200])
                elif e.status == 429:
                    log("429 on", path, "retry_after", e.retry_after)
                    q = M.quota_state(self.con)
                    if q["remaining"] is not None and q["remaining"] <= 0:
                        M.set_flag(self.con, "quota_exhausted", True, "daily market quota exhausted")
                else:
                    self.consec_err += 1
                    if self.consec_err >= 3:
                        M.set_flag(self.con, "api_errors", True, f"{self.consec_err} consecutive errors, last: {e}")
                    log("API error", path, e)
                raise
        raise last

    def watch_ids(self, categories=None):
        if categories:
            q = ",".join("?" * len(categories))
            return [r[0] for r in self.con.execute(
                f"""SELECT w.item_id FROM watchlist w LEFT JOIN items i ON i.item_id=w.item_id
                    WHERE w.active=1 AND COALESCE(w.category, i.category, i.bucket) IN ({q})
                    ORDER BY w.priority DESC, w.item_id""", categories)]
        return [r[0] for r in self.con.execute(
            "SELECT item_id FROM watchlist WHERE active=1 ORDER BY priority DESC, item_id")]

    def budget(self):
        """Pacing numbers. Daily caps come from the server limit (purpose_budgets); do not dump the
        whole day's feed allowance into the last hour before reset."""
        pb = M.purpose_budgets(self.con, n_watch=len(self.watch_ids()))
        q, reserve = pb["q"], pb["reserve"]
        secs_left = max(60, q["reset_at"] - now())
        n_watch = pb["n_watch"]
        windows = len(str(cfg(self.con, "prices_days")).split(","))
        prices_need = math.ceil(secs_left / cfg(self.con, "prices_interval_s")) * math.ceil(max(n_watch, 1) / 60) * windows
        row = q["row"] or {}
        feed_used = row.get("feed_calls") or 0
        feed_left = max(0, pb["feed_cap"] - feed_used)
        # Pace feed across a full UTC day (~3840/86400), with a small burst if we are behind.
        elapsed = max(1, 86400 - (q["reset_at"] - now()))
        expected = pb["feed_cap"] * elapsed / 86400
        behind = max(0, expected - feed_used)
        need = self.feed_pages_hist[-30:]
        avg_need = (sum(need) / len(need)) if need else 6
        # pages this poll: enough for recent volume, plus catch-up, under remaining feed cap
        ppp = int(min(cfg(self.con, "feed_max_pages_per_poll"),
                      max(1, math.ceil(avg_need), 1 + behind),
                      feed_left if feed_left else 0))
        backfill_used = row.get("backfill_calls") or 0
        backfill_left = max(0, pb["backfill_cap"] - backfill_used)
        # leftover after reserve + this-poll feed + remaining prices until reset
        avail = q["remaining"] - reserve - prices_need
        return dict(q=q, reserve=reserve, secs_left=secs_left, prices_need=prices_need, avail=avail,
                    polls_left=max(1, secs_left / max(self.interval, 1)), avg_need=avg_need,
                    feed_cap=pb["feed_cap"], feed_used=feed_used, feed_left=feed_left,
                    prices_day=pb["prices_day"], backfill_cap=pb["backfill_cap"], backfill_left=backfill_left,
                    pages_per_poll=ppp, surplus=min(avail, backfill_left), limit=pb["limit"])

    # ---------------------------------------------------------- feed
    def _feed_state(self):
        return self.con.execute("SELECT * FROM collector_status WHERE id=1").fetchone()

    def maybe_start_skip_recovery(self):
        """If a past cap-hit window was recorded and we are not already catching up, resume it."""
        st = self._feed_state()
        if st["feed_catchup_before"] or st["feed_catchup_skip_id"]:
            return
        row = self.con.execute(
            "SELECT * FROM feed_skips WHERE recovered_at IS NULL AND before_seq IS NOT NULL ORDER BY since_seq LIMIT 1"
        ).fetchone()
        if not row:
            return
        self.status(feed_catchup_before=str(row["before_seq"]), feed_catchup_since=row["since_seq"],
                    feed_catchup_newest=row["newest_seq"], feed_catchup_skip_id=row["id"])
        log(f"starting feed skip recovery id={row['id']} since={row['since_seq']} before={row['before_seq']} newest={row['newest_seq']}")

    def poll_feed(self, mode="auto"):
        """mode=newest: only the live cursor. mode=catchup: only a recorded hole. auto: previous behaviour."""
        b = self.budget()
        remaining = b["q"]["remaining"]
        hard = int(cfg(self.con, "feed_hard_stop_calls"))
        reserve = b["reserve"]
        lean = M.lean_active(self.con)
        below_reserve = remaining <= reserve
        st = self._feed_state()
        latest = st["latest_seq"]
        catchup_before = st["feed_catchup_before"]
        catchup_since = st["feed_catchup_since"]
        catchup_newest = st["feed_catchup_newest"]
        skip_id = st["feed_catchup_skip_id"]
        # Lean, or a dedicated newest poll, must not walk a multi-hour backlog.
        if lean or mode == "newest" or below_reserve:
            recovering = False
            # Keep existing catch-up cursors on the row; just don't use them in this pass.
            use_before = use_since = use_newest = use_skip = None
        else:
            use_before, use_since, use_newest, use_skip = catchup_before, catchup_since, catchup_newest, skip_id
        recovering = bool(use_before) and mode != "newest"
        if mode == "catchup" and not recovering:
            return False
        if remaining <= hard:
            M.set_flag(self.con, "quota_low", True,
                       f"remaining {remaining} <= hard_stop {hard}; feed paused")
            return False
        if below_reserve:
            M.set_flag(self.con, "quota_low", True,
                       f"remaining {remaining} <= reserve {reserve}; minimal feed (not paused)")
        else:
            M.set_flag(self.con, "quota_low", False)
        if b["feed_left"] <= 0:
            log("feed daily cap reached; skipping poll")
            return False
        # Catch-up / recovery: keep the original since cursor and allow a burst under the daily feed cap.
        if recovering:
            cap = max(1, min(int(cfg(self.con, "feed_catchup_max_pages")), b["feed_left"]))
            since = use_since
        else:
            cap = max(1, b["pages_per_poll"])
            since = latest
            if cap <= 0:
                log("feed daily cap reached; skipping poll")
                return False
        if lean:
            cap = max(1, min(cap, int(cfg(self.con, "lean_feed_max_pages"))))
        elif below_reserve:
            cap = max(1, min(cap, int(cfg(self.con, "feed_min_pages"))))
        limit = cfg(self.con, "feed_page_limit")
        params = {"limit": limit}
        if since:
            params["since"] = since
        pages, new, total, before, first_latest = 0, 0, 0, (int(use_before) if recovering and use_before else None), None
        gap = False
        while True:
            p = dict(params)
            if before:
                p["before"] = before
            body = self.call("/v1/listings", p, "feed")
            pages += 1
            rows = body.get("listings") or []
            for L in rows:
                if M.upsert_listing(self.con, L, source="feed"):
                    new += 1
            total += len(rows)
            self.api.note_rows(len(rows))
            if first_latest is None and not recovering:
                first_latest = body.get("latest_seq")
                if not latest and body.get("next_before"):
                    # first ever poll: hand the older part to the feed_history backfill job
                    self.con.execute("""INSERT OR IGNORE INTO backfill_progress(job,item_id,days,cursor,status,started_at,updated_at)
                                        VALUES('feed_history',0,NULL,?,'pending',?,?)""", (str(body["next_before"]), now(), now()))
                    before = None
                    break
            before = body.get("next_before")
            if not before:
                break
            if pages >= cap:
                gap = True
                break
        if not recovering:
            if first_latest is not None and (latest is None or first_latest > latest):
                self.last_seq_advance = now()
        needed = pages + (1 if gap else 0)
        self.feed_pages_hist.append(needed)
        self.feed_pages_hist = self.feed_pages_hist[-60:]
        # A newest-mode poll must never clobber an in-progress skip recovery window.
        keep_catchup = bool(catchup_before or skip_id) and not recovering
        if gap and not lean and not below_reserve and not keep_catchup:
            # Keep the old `since` cursor. Do NOT advance latest_seq or older pages in this window are skipped.
            since_used = since if recovering else latest
            newest = use_newest if recovering else first_latest
            self.status(feed_catchup_before=str(before), feed_catchup_since=since_used,
                        feed_catchup_newest=newest, feed_catchup_skip_id=use_skip)
            M.set_flag(self.con, "feed_gap", True,
                       f"poll hit page cap {cap}; catching up since={since_used} before={before} newest={newest}")
            log("feed gap: cap", cap, "since", since_used, "before", before, "will catch up next poll")
        else:
            # Window complete, or we must leave a parallel catch-up window untouched.
            if recovering:
                if gap:
                    self.status(feed_catchup_before=str(before), feed_catchup_since=use_since,
                                feed_catchup_newest=use_newest, feed_catchup_skip_id=use_skip)
                    M.set_flag(self.con, "feed_gap", True,
                               f"catch-up still open since={use_since} before={before} newest={use_newest}")
                elif use_skip:
                    self.con.execute(
                        "UPDATE feed_skips SET recovered_at=?, recovered_rows=? WHERE id=?",
                        (now(), new, use_skip))
                    log(f"feed skip id={use_skip} recovered rows={new} since={use_since}")
                    # Historical hole recovery must not rewind latest_seq.
                    self.status(feed_catchup_before=None, feed_catchup_since=None,
                                feed_catchup_newest=None, feed_catchup_skip_id=None)
                    M.set_flag(self.con, "feed_gap", False)
                else:
                    # Live cap-hit catch-up: the window (old since, catchup_newest] is now
                    # complete. Advance latest_seq or the next regular poll restarts from the
                    # stale cursor and immediately re-hits the page cap.
                    target = int(use_newest) if use_newest else (latest or 0)
                    self.status(latest_seq=max(target, latest or 0),
                                feed_catchup_before=None, feed_catchup_since=None,
                                feed_catchup_newest=None, feed_catchup_skip_id=None)
                    self.last_seq_advance = now()
                    M.set_flag(self.con, "feed_gap", False)
            else:
                kw = {}
                if first_latest is not None:
                    kw["latest_seq"] = max(first_latest, latest or 0)
                if not keep_catchup:
                    kw.update(feed_catchup_before=None, feed_catchup_since=None,
                              feed_catchup_newest=None, feed_catchup_skip_id=None)
                    M.set_flag(self.con, "feed_gap", False)
                if kw:
                    self.status(**kw)
        # adaptive cadence: 2 min when the feed is busy enough to need it; 5 min is the floor
        base, mx = cfg(self.con, "feed_interval_s"), cfg(self.con, "feed_interval_max_s")
        flags = {r[0] for r in self.con.execute("SELECT name FROM flags WHERE active=1")}
        busy = gap or recovering or total >= limit or (self.feed_pages_hist and (sum(self.feed_pages_hist[-5:]) / max(len(self.feed_pages_hist[-5:]), 1)) >= 2)
        if remaining <= hard:
            self.interval = int(cfg(self.con, "feed_min_interval_s"))
        elif below_reserve:
            self.interval = int(cfg(self.con, "feed_min_interval_s"))
        elif lean:
            self.interval = int(cfg(self.con, "lean_feed_interval_s"))
        elif "maintenance" in flags:
            self.interval = mx
        elif busy:
            self.interval = base
        else:
            self.interval = mx
        # Catch-up bursts should not rewrite last_feed_poll_at in a way that hides a stalled newest feed.
        if not recovering:
            self.status(last_feed_poll_at=now(), last_feed_new=new, feed_interval_s=self.interval)
        else:
            self.status(feed_interval_s=self.interval)
        log(f"feed poll: pages={pages} rows={total} new={new} latest_seq={first_latest or use_newest} cap={cap} catchup={int(recovering)} mode={mode} next_in={self.interval}s lean={int(lean)}{M.take_overflow_note()}")
        return True

        # ---------------------------------------------------------- prices
        # ---------------------------------------------------------- prices
    def refresh_prices(self, ids=None, days_list=None, purpose="prices", stats=None):
        """stats (API-DOCS-1206): optional exact-copy filter 'watk:67,slots:7' -> each equip answers `copy` (30-day exact-copy
        median, null under 3 sales). At most 10 ids per call with stats; copy is stored in price_copy (typical NULL = no price)."""
        ids = ids if ids is not None else self.watch_ids()
        if not ids:
            return 0
        days_list = days_list or [int(x) for x in str(cfg(self.con, "prices_days")).split(",")]
        step = 10 if stats else 60
        n = 0
        for d in days_list:
            for i in range(0, len(ids), step):
                chunk = ids[i:i + step]
                params = {"ids": ",".join(map(str, chunk)), "days": d}
                if stats:
                    params["stats"] = stats
                body = self.call("/v1/prices", params, purpose)
                gen = body.get("generated_at") or now()
                for P in body.get("items") or []:
                    M.upsert_price(self.con, P, body.get("days", d), gen, body.get("maintenance"), asked=stats)
                    n += 1
                self.api.note_rows(len(body.get("items") or []))
        return n

    # ---------------------------------------------------------- watchlist seeding
    def maybe_seed_watchlist(self):
        # Profit watchlist is seeded at retune / by mwctl; if the table is still empty, fall back
        # to that seeder once we have enough feed rows (never the raw "top 60 including ores").
        if self.con.execute("SELECT COUNT(*) FROM watchlist").fetchone()[0]:
            return
        tot = self.con.execute("SELECT COALESCE(SUM(feed_listing_count),0) FROM items").fetchone()[0]
        if tot < cfg(self.con, "watchlist_auto_min_listings"):
            return
        import maple_cats
        summary = maple_cats.seed_profit_watchlist(self.con)
        log("seeded profit watchlist", summary)
        self.next_prices = 0

    # ---------------------------------------------------------- backfill
    def backfill_used_today(self):
        r = M.quota_state(self.con)["row"]
        return r.get("backfill_calls", 0) or 0

    def backfill_step(self):
        """One page of backfill if leftover budget allows. Sales + current listings first."""
        if time.time() < self.backfill_pause_until:
            return False
        b = self.budget()
        if b["backfill_left"] <= 0 or b["q"]["remaining"] <= b["reserve"]:
            return False
        for iid in self.watch_ids():
            self.con.execute("""INSERT OR IGNORE INTO backfill_progress(job,item_id,days,status,started_at,updated_at)
                VALUES('sales',?,?,'pending',?,?)""", (iid, cfg(self.con, "backfill_sales_days"), now(), now()))
            self.con.execute("""INSERT OR IGNORE INTO backfill_progress(job,item_id,days,status,started_at,updated_at)
                VALUES('item_listings',?,1,'pending',?,?)""", (iid, now(), now()))
        # current listings (cheap, usually 1 page) before long sales histories
        job = self.con.execute("""SELECT bp.* FROM backfill_progress bp JOIN watchlist w ON w.item_id=bp.item_id AND w.active=1
            WHERE bp.job='item_listings' AND bp.status IN ('pending','running')
            ORDER BY w.priority DESC, bp.item_id LIMIT 1""").fetchone()
        if job:
            return self._item_listings_page(job)
        job = self.con.execute("""SELECT bp.* FROM backfill_progress bp JOIN watchlist w ON w.item_id=bp.item_id AND w.active=1
            WHERE bp.job='sales' AND bp.status IN ('pending','running')
            ORDER BY w.priority DESC, bp.item_id LIMIT 1""").fetchone()
        if job:
            return self._sales_page(job, purpose="backfill:sales")
        fh = self.con.execute("SELECT * FROM backfill_progress WHERE job='feed_history' AND status IN ('pending','running')").fetchone()
        if fh and cfg(self.con, "feed_history_daily_cap") > 0:
            used_fh = self.con.execute("SELECT COUNT(*) FROM api_calls WHERE quota_day=? AND purpose='backfill:feed_history' AND market=1",
                                       (M.quota_day(),)).fetchone()[0]
            if used_fh < cfg(self.con, "feed_history_daily_cap"):
                return self._feed_history_page(fh)
        return False

    def _sales_page(self, job, purpose, days=None, max_pages=1, request_id=None):
        iid = job["item_id"]
        days = days or job["days"] or 90
        p = {"days": days, "limit": 150}
        if job["cursor"]:
            p["before"] = job["cursor"]
        try:
            body = self.call(f"/v1/items/{iid}/sales", p, purpose)
        except ApiError as e:
            if e.status in (400, 404):
                self.con.execute("UPDATE backfill_progress SET status='error', error=?, updated_at=? WHERE job='sales' AND item_id=?",
                                 (str(e)[:200], now(), iid))
                return True
            raise
        rows = body.get("sales") or []
        batch = M.batch_for("sales", iid, job["cursor"])
        ins = sum(1 for S in rows if M.upsert_sale(self.con, iid, S, batch))
        self.api.note_rows(len(rows))
        ts = [S.get("sold_at") for S in rows if S.get("sold_at")]
        nb = body.get("next_before")
        M.batch_save("sales", iid, nb, batch)
        self.con.execute("""UPDATE backfill_progress SET cursor=?, pages=pages+1, rows=rows+?, updated_at=?,
            status=?, done_at=?, oldest_ts=MIN(COALESCE(oldest_ts, ?), ?), newest_ts=MAX(COALESCE(newest_ts, ?), ?)
            WHERE job='sales' AND item_id=?""",
                         (str(nb) if nb else None, ins, now(), "running" if nb else "done", None if nb else now(),
                          min(ts) if ts else None, min(ts) if ts else None, max(ts) if ts else None, max(ts) if ts else None, iid))
        return True

    def _feed_history_page(self, fh):
        body = self.call("/v1/listings", {"limit": 150, "before": fh["cursor"]}, "backfill:feed_history")
        rows = body.get("listings") or []
        ins = sum(1 for L in rows if M.upsert_listing(self.con, L, source="feed_history"))   # rows carry seq: no batch needed
        self.api.note_rows(len(rows))
        ts = [L.get("listed_at") for L in rows if L.get("listed_at")]
        nb = body.get("next_before")
        self.con.execute("""UPDATE backfill_progress SET cursor=?, pages=pages+1, rows=rows+?, updated_at=?, status=?, done_at=?,
            oldest_ts=MIN(COALESCE(oldest_ts, ?), ?), newest_ts=MAX(COALESCE(newest_ts, ?), ?) WHERE job='feed_history'""",
                         (str(nb) if nb else None, ins, now(), "running" if nb else "done", None if nb else now(),
                          min(ts) if ts else None, min(ts) if ts else None, max(ts) if ts else None, max(ts) if ts else None))
        return True

    # ---------------------------------------------------------- on-demand requests
    def _item_listings_page(self, job):
        iid = job["item_id"]
        p = {"limit": 150}
        if job["cursor"]:
            p["after"] = job["cursor"]
        try:
            body = self.call(f"/v1/items/{iid}/listings", p, "backfill:listings")
        except ApiError as e:
            if e.status in (400, 404):
                self.con.execute("UPDATE backfill_progress SET status='error', error=?, updated_at=? WHERE job='item_listings' AND item_id=?",
                                 (str(e)[:200], now(), iid))
                return True
            raise
        rows = body.get("listings") or []
        batch = M.batch_for("listings", iid, job["cursor"])
        ins = sum(1 for L in rows if M.upsert_listing(self.con, L, item_id=iid, source="item_listings", batch=batch))
        self.api.note_rows(len(rows))
        ts = [L.get("listed_at") or L.get("seen_at") for L in rows if L.get("listed_at") or L.get("seen_at")]
        na = body.get("next_after")
        M.batch_save("listings", iid, na, batch)
        self.con.execute("""UPDATE backfill_progress SET cursor=?, pages=pages+1, rows=rows+?, updated_at=?,
            status=?, done_at=?, oldest_ts=MIN(COALESCE(oldest_ts, ?), ?), newest_ts=MAX(COALESCE(newest_ts, ?), ?)
            WHERE job='item_listings' AND item_id=?""",
                         (str(na) if na else None, ins, now(), "running" if na else "done", None if na else now(),
                          min(ts) if ts else None, min(ts) if ts else None, max(ts) if ts else None, max(ts) if ts else None, iid))
        return True

    def run_requests(self):
        r = self.con.execute(
            """SELECT * FROM requests WHERE status='queued'
               AND (available_at IS NULL OR available_at<=?)
               ORDER BY priority DESC, id LIMIT 1""",
            (now(),),
        ).fetchone()
        if not r:
            return False
        rid = r["id"]
        n_block = M.enforce_do_not_restore(self.con)
        if n_block:
            log(f"re-cancelled {n_block} do-not-restore request(s)")
        if self.con.execute("SELECT status FROM requests WHERE id=?", (rid,)).fetchone()[0] != "queued":
            return False
        hard = int(cfg(self.con, "feed_hard_stop_calls"))
        b = self.budget()
        if b["q"]["remaining"] <= hard and r["kind"] != "credits":
            log(f"request {rid} {r['kind']} deferred: remaining {b['q']['remaining']} <= hard_stop {hard}")
            return False
        self.con.execute("UPDATE requests SET status='running', started_at=? WHERE id=?", (now(), rid))
        params = json.loads(r["params"] or "{}")
        c0 = self.con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0]
        rows, result, before_out = 0, {}, None
        try:
            kind, iid = r["kind"], r["item_id"]
            if kind == "sales":
                days = int(params.get("days", 30))
                maxp = int(params.get("max_pages", 10))
                safety = max(maxp, int(cfg(self.con, "sales_page_safety")))
                before = params.get("before")
                used_stored = False
                if not before:
                    stored = M.sales_cursor_get(self.con, iid, days)
                    if stored and stored.get("next_before"):
                        before = stored["next_before"]
                        used_stored = True
                        log(f"request {rid} sales item={iid} resuming days={days} before={before}")
                # Auto-extend past max_pages when more=true and we are still inside the day window.
                # Honour a tight explicit cap (Flip Scout often uses max_pages=1).
                extend = used_stored or maxp >= 10
                pages, oldest, newest = 0, None, None
                batch = M.batch_for("sales", iid, before)   # identical-row ranks carry across pages
                while pages < safety:
                    p = {"days": days, "limit": 150}
                    if before:
                        p["before"] = before
                    body = self.call(f"/v1/items/{iid}/sales", p, f"ondemand:sales:{rid}")
                    sl = body.get("sales") or []
                    rows += sum(1 for S in sl if M.upsert_sale(self.con, iid, S, batch))
                    self.api.note_rows(len(sl)); pages += 1
                    ts = [S.get("sold_at") for S in sl if S.get("sold_at")]
                    if ts:
                        oldest = min(ts) if oldest is None else min(oldest, min(ts))
                        newest = max(ts) if newest is None else max(newest, max(ts))
                    before = body.get("next_before")
                    M.sales_cursor_save(self.con, iid, days, before, pages=pages, rows=rows,
                                        oldest_ts=oldest, newest_ts=newest, request_id=rid)
                    if not before:
                        break
                    if pages >= maxp:
                        window_start = now() - days * 86400
                        if not extend or (oldest is not None and oldest <= window_start):
                            break
                        # still inside the requested window — keep paging toward the floor
                before_out = before
                result = {"pages": pages, "new_sales": rows, "more": bool(before), "next_before": before,
                          "resumed": used_stored, "extended": pages > maxp}
            elif kind == "listings":
                maxp, after, pages, seen = int(params.get("max_pages", 3)), None, 0, 0
                batch = {}
                while pages < maxp:
                    p = {"limit": 150}
                    if after:
                        p["after"] = after
                    body = self.call(f"/v1/items/{iid}/listings", p, f"ondemand:listings:{rid}")
                    ll = body.get("listings") or []
                    for L in ll:
                        rows += 1 if M.upsert_listing(self.con, L, item_id=iid, source="item_listings", batch=batch) else 0
                    seen += len(ll); self.api.note_rows(len(ll)); pages += 1
                    after = body.get("next_after")
                    if not after:
                        break
                self.con.execute("INSERT INTO item_listing_pulls(item_id,pulled_at,rows,pages,request_id) VALUES(?,?,?,?,?)",
                                 (iid, now(), seen, pages, rid))
                result = {"pages": pages, "listings_seen": seen, "new_rows": rows, "more": bool(after)}
            elif kind == "prices":
                ids = [int(x) for x in str(params.get("ids", iid)).split(",") if str(x).strip()]
                rows = self.refresh_prices(ids, [int(params.get("days", 30))], purpose=f"ondemand:prices:{rid}",
                                           stats=(str(params["stats"]) if params.get("stats") else None))
                result = {"items": rows}
            elif kind == "smegas":
                before, pages, maxp = None, 0, int(params.get("max_pages", 1))
                while pages < maxp:
                    p = {"limit": 50, "q": params.get("q", "")}
                    if before:
                        p["before"] = before
                    body = self.call("/v1/smegas", p, f"ondemand:smegas:{rid}")
                    mm = body.get("smegas") or body.get("megaphones") or body.get("items") or []
                    rows += sum(1 for m in mm if M.upsert_smega(self.con, m))
                    self.api.note_rows(len(mm)); pages += 1
                    before = body.get("next")
                    if not before:
                        break
                result = {"pages": pages, "new_smegas": rows, "window": body.get("window")}
            elif kind == "credits":
                body = self.call("/v1/credits", {}, f"ondemand:credits:{rid}")
                M.kv_set(self.con, "credits", json.dumps(body)); result = body
            else:
                raise ValueError("unknown kind " + kind)
            status = "done"
        except Exception as e:
            status, result = "error", {"error": str(e)[:300], **result}
            # After in-call 500 retries are exhausted, requeue later instead of failing the request.
            if isinstance(e, ApiError) and e.status == 429:
                # honour Retry-After: put it back, not counted against the 500-retry budget
                delay = max(int(e.retry_after or 30), 5) + 2
                params["rate_limited"] = int(params.get("rate_limited", 0)) + 1
                if kind == "sales" and before_out is None:
                    before_out = (json.loads(r["params"] or "{}")).get("before")
                if params["rate_limited"] <= 20:
                    calls = self.con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0] - c0
                    self.con.execute(
                        """UPDATE requests SET status='queued', available_at=?, params=?, calls=COALESCE(calls,0)+?,
                           rows=COALESCE(rows,0)+?, result=?, done_at=NULL WHERE id=?""",
                        (now() + delay, json.dumps(params), calls, rows, json.dumps(result), rid))
                    log(f"request {rid} {r['kind']} item={r['item_id']} hit 429; requeued in {delay}s (Retry-After honoured)")
                    return True
            if isinstance(e, ApiError) and e.status in (0, 500, 502, 503):
                attempts = int(r["attempts"] or 0) + 1
                max_rq = int(cfg(self.con, "request_requeue_max"))
                if attempts <= max_rq:
                    delay = min(300 * attempts, 1800)
                    if kind == "sales" and before_out is None:
                        before_out = (json.loads(r["params"] or "{}")).get("before")
                    params["attempts"] = attempts
                    calls = self.con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0] - c0
                    self.con.execute(
                        """UPDATE requests SET status='queued', available_at=?, attempts=?, params=?,
                           calls=calls+?, rows=rows+?, result=?, done_at=NULL WHERE id=?""",
                        (now() + delay, attempts, json.dumps(params), calls, rows, json.dumps(result), rid))
                    log(f"request {rid} {r['kind']} item={r['item_id']} requeued in {delay}s (attempt {attempts}/{max_rq}) {result}")
                    return True
        calls = self.con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0] - c0
        self.con.execute("UPDATE requests SET status=?, done_at=?, calls=COALESCE(calls,0)+?, rows=COALESCE(rows,0)+?, result=? WHERE id=?",
                         (status, now(), calls, rows, json.dumps(result), rid))
        log(f"request {rid} {r['kind']} item={r['item_id']} -> {status} {result}{M.take_overflow_note()}")
        return True

    def maybe_shop_pass(self):
        """Fast Ryan-shop pass every `shop_interval_s` (default 900 s). Runs from the main loop and from between_jobs, so a
        long hourly/tape pass cannot delay it. Returns True if a pass ran."""
        if self._in_shop or time.time() < max(self.next_shop, self.recurring_retry_at):
            return False
        r = self.con.execute("SELECT value FROM config WHERE key='shop_pass_enabled'").fetchone()
        if r and str(r[0]) == "0":
            return False
        iv = self.con.execute("SELECT value FROM config WHERE key='shop_interval_s'").fetchone()
        iv = int(iv[0]) if iv else 900
        self._in_shop = True
        t0 = time.time()
        try:
            import recurring
            res = recurring.run_shop_pass(self)
            log("shop pass:", json.dumps(res, default=str) + M.take_overflow_note())
        finally:
            self._in_shop = False
            self.next_shop = max(t0 + iv, time.time() + 60)
        return True

    def between_jobs(self):
        """Called by long recurring passes between items: keep the heartbeat fresh, poll the newest feed when due,
        and run queued on-demand requests (Flip Scout / Historian) so a long tape pass cannot starve them."""
        if getattr(self, "_in_between", False):
            return
        self._in_between = True
        try:
            self.status(state="running", detail=None)
            b = self.budget()
            hard = int(cfg(self.con, "feed_hard_stop_calls"))
            if time.time() >= self.next_feed:
                if b["q"]["remaining"] > hard and self.poll_feed("newest"):
                    pass
                self.check_stale()
                self.next_feed = time.time() + self.interval
            self.run_requests()
            self.maybe_shop_pass()
        except ApiError as e:
            if e.status in (401, 403):
                raise
            log(f"between_jobs: {e.status} {str(e)[:120]}; continuing")
        finally:
            self._in_between = False

    def maybe_historian_listings(self):
        """Once per UTC quota day, pull current listings for watchlist rows sourced as 'historian' (~2-6 calls)."""
        ids = [r[0] for r in self.con.execute(
            "SELECT item_id FROM watchlist WHERE active=1 AND source='historian' ORDER BY item_id")]
        if not ids:
            return False
        day = M.quota_day()
        if M.kv_get(self.con, "historian_listings_day", "") == day:
            return False
        b = self.budget()
        if b["q"]["remaining"] <= b["reserve"]:
            return False
        maxp = int(cfg(self.con, "historian_listings_max_pages"))
        did = False
        for iid in ids:
            after, pages, seen, new = None, 0, 0, 0
            batch = {}
            try:
                while pages < maxp:
                    p = {"limit": 150}
                    if after:
                        p["after"] = after
                    body = self.call(f"/v1/items/{iid}/listings", p, "ondemand:historian_listings")
                    ll = body.get("listings") or []
                    for L in ll:
                        new += 1 if M.upsert_listing(self.con, L, item_id=iid, source="item_listings", batch=batch) else 0
                    seen += len(ll); self.api.note_rows(len(ll)); pages += 1
                    after = body.get("next_after")
                    if not after:
                        break
                self.con.execute(
                    "INSERT INTO item_listing_pulls(item_id,pulled_at,rows,pages,request_id) VALUES(?,?,?,?,NULL)",
                    (iid, now(), seen, pages))
                log(f"historian daily listings item={iid} pages={pages} seen={seen} new={new}{M.take_overflow_note()}")
                did = True
            except ApiError as e:
                log(f"historian daily listings item={iid} failed: {e}")
                return did
        M.kv_set(self.con, "historian_listings_day", day)
        return did

        # ---------------------------------------------------------- stale check
    def check_stale(self):
        last_poll = self.con.execute("SELECT last_feed_poll_at FROM collector_status WHERE id=1").fetchone()[0]
        wd = int(cfg(self.con, "watchdog_stale_feed_s"))
        mins = cfg(self.con, "stale_feed_minutes")
        if last_poll and now() - last_poll > wd:
            M.set_flag(self.con, "stale_feed", True,
                       f"last feed poll {(now()-last_poll)//60} min ago (threshold {wd//60} min)")
        elif last_poll and now() - self.last_seq_advance > mins * 60:
            M.set_flag(self.con, "stale_feed", True,
                       f"feed latest_seq unchanged for {(now()-self.last_seq_advance)//60} min")
        else:
            M.set_flag(self.con, "stale_feed", False)

    def recover_inflight_requests(self):
        """Re-queue requests left in 'running' after a restart so sales cursors can resume."""
        rows = list(self.con.execute("SELECT id, kind, item_id FROM requests WHERE status='running'"))
        for r in rows:
            self.con.execute("UPDATE requests SET status='queued' WHERE id=? AND status='running'", (r["id"],))
            log(f"requeued in-flight request {r['id']} kind={r['kind']} item={r['item_id']} after restart")

    # ---------------------------------------------------------- main
    def run(self):
        M.set_flag(self.con, "no_token", False)
        self.status(pid=os.getpid(), started_at=now(), state="starting", detail=None)
        try:
            cr = self.call("/v1/credits", {}, "startup")
            M.kv_set(self.con, "credits", json.dumps(cr))
            log("credits ok: plan", cr.get("plan"))
        except ApiError as e:
            log("startup credits failed", e)
            if e.status in (401, 403):
                self.status(state="auth_error", detail=str(e)[:200])
        self.recover_inflight_requests()
        try:
            import historian_snap
            historian_snap.maybe_import_pass_zero(self.con, log)
        except Exception:
            log("historian snap pass-0 import failed:", traceback.format_exc())
        st0 = dict(self._feed_state())
        lean0 = M.lean_active(self.con)
        feed_wait = int(cfg(self.con, "lean_feed_interval_s") if lean0 else cfg(self.con, "feed_interval_s"))
        price_wait = int(cfg(self.con, "lean_prices_interval_s") if lean0 else cfg(self.con, "prices_interval_s"))
        if st0.get("last_feed_poll_at"):
            self.next_feed = max(time.time(), float(st0["last_feed_poll_at"]) + feed_wait)
        if st0.get("last_prices_at"):
            self.next_prices = max(time.time(), float(st0["last_prices_at"]) + price_wait)
        if lean0:
            self.interval = feed_wait
            # Drop the pre-lean backlog so the 01:00 restore does not try to walk hours of missed pages.
            if st0.get("feed_catchup_newest"):
                cur = st0.get("latest_seq") or 0
                self.status(latest_seq=max(int(st0["feed_catchup_newest"]), int(cur)),
                            feed_catchup_before=None, feed_catchup_since=None,
                            feed_catchup_newest=None, feed_catchup_skip_id=None)
                M.set_flag(self.con, "feed_gap", False)
                log("lean start: advanced latest_seq, cleared catch-up backlog")
        while not STOP:
            try:
                self.status(state="running", detail=None)
                did = self.run_requests()
                t = time.time()
                # Poll the listings feed on schedule even when on-demand work ran, so a long
                # sales queue cannot starve the feed or leave a catch-up window sitting.
                st = self._feed_state()
                lean = M.lean_active(self.con)
                b = self.budget()
                remaining, reserve = b["q"]["remaining"], b["reserve"]
                hard = int(cfg(self.con, "feed_hard_stop_calls"))
                if remaining <= hard or remaining <= reserve:
                    self.interval = int(cfg(self.con, "feed_min_interval_s"))
                elif lean:
                    self.interval = int(cfg(self.con, "lean_feed_interval_s"))
                # Catch-up only above the reserve, never in lean, and never instead of the newest poll.
                catchup_pending = (not lean) and remaining > reserve and bool(
                    st["feed_catchup_before"] or st["feed_catchup_skip_id"])
                if t >= self.next_feed:
                    if not lean and remaining > reserve:
                        self.maybe_start_skip_recovery()
                    if remaining > hard and self.poll_feed("newest"):
                        did = True
                    self.check_stale(); self.maybe_seed_watchlist()
                    self.next_feed = time.time() + self.interval
                elif catchup_pending:
                    if self.poll_feed("catchup"):
                        did = True
                    # paced by the API minute cap; a short yield keeps the heartbeat fresh
                    if not did:
                        time.sleep(1)
                price_ids = self.watch_ids(("scrolls", "nx") if lean else None)
                if t >= self.next_prices and price_ids:
                    if remaining > reserve:
                        days = [int(x) for x in str(cfg(self.con, "lean_prices_days")).split(",")] if lean else None
                        n = self.refresh_prices(price_ids, days)
                        self.status(last_prices_at=now(), detail=None)
                        log("prices refreshed:", n, "rows", "lean" if lean else "")
                    flags = {r[0] for r in self.con.execute("SELECT name FROM flags WHERE active=1")}
                    wait = int(cfg(self.con, "lean_prices_interval_s")) if lean else cfg(self.con, "prices_interval_s")
                    self.next_prices = time.time() + (3600 if "maintenance" in flags else wait)
                    did = True
                if self.maybe_shop_pass():
                    did = True
                if lean:
                    # Pause Aramo/alert recurring until lean_until_ts (01:00 CET reset).
                    self.next_recurring = max(self.next_recurring, M.lean_until(self.con))
                elif remaining <= reserve:
                    self.next_recurring = time.time() + cfg(self.con, "recurring_interval_s")
                elif time.time() >= max(self.next_recurring, self.recurring_retry_at):
                    import recurring
                    res = recurring.run_pass(self)
                    log("recurring pass:", json.dumps(res) + M.take_overflow_note())
                    self.next_recurring = (self.recurring_retry_at if self.recurring_retry_at > time.time()
                                           else time.time() + cfg(self.con, "recurring_interval_s"))
                    did = True
                if time.time() >= max(self.next_historian_snap, self.historian_snap_retry_at):
                    import historian_snap
                    snap = historian_snap.run_pass(self)
                    log("historian snap pass:", json.dumps(snap, default=str))
                    interval = int(cfg(self.con, "historian_snap_interval_s"))
                    if snap.get("retry_at"):
                        self.historian_snap_retry_at = float(snap["retry_at"])
                    # Skipped/expired still wait a full interval so we do not spin.
                    self.next_historian_snap = time.time() + interval
                    if snap.get("status") not in ("skipped", "expired"):
                        self.status(last_historian_snap_at=now(), detail=None)
                        did = True
                if not did:
                    did = self.maybe_historian_listings()
                if not did:
                    did = self.backfill_step()
                if not did:
                    time.sleep(2)
            except ApiError as e:
                if e.status in (401, 403):
                    self.status(state="auth_error", detail=str(e)[:200]); time.sleep(600)
                elif e.status == 429:
                    self.status(state="rate_limited", detail=f"retry_after={e.retry_after}")
                    time.sleep(min(max(e.retry_after or 30, 5), 900))
                else:
                    self.status(state="error_backoff", detail=str(e)[:200])
                    time.sleep(min(30 * self.consec_err, 600))
            except Exception as e:
                log("UNEXPECTED", traceback.format_exc())
                self.status(state="error_backoff", detail=type(e).__name__ + ": " + str(e)[:200])
                time.sleep(30)
        self.status(state="stopped", detail="SIGTERM/SIGINT")
        log("stopped")


def main():
    os.makedirs(os.path.join(HERE, "run"), exist_ok=True)
    lock = open(os.path.join(HERE, "run", "daemon.lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another daemon instance holds the lock; exiting", file=sys.stderr)
        sys.exit(4)
    signal.signal(signal.SIGTERM, _sig); signal.signal(signal.SIGINT, _sig)
    try:
        M.ensure_mesos_token()
    except Exception as e:
        con = M.connect(); M.init_db(con)
        M.set_flag(con, "no_token", True, "token unavailable via env and token_loader")
        con.execute("UPDATE collector_status SET state='no_token', detail=?, heartbeat_at=? WHERE id=1", (str(e)[:200], now()))
        log("token unavailable; exiting with code 3")
        sys.exit(3)
    log("daemon starting pid", os.getpid())
    Daemon().run()


if __name__ == "__main__":
    main()
