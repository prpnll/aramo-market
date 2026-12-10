"""Scheduled refresh jobs run inside the collector daemon (no external routines).

(1) Aramo store: every hour, current listings for each item Ryan currently has listed (ledger.csv LISTED rows
    plus the newest "Still listed:" line of briefs/away-log.md) and incremental sales for those items and for
    items marked SOLD in the ledger within `recurring_sold_keep_days` (this is where per-item sold times come from).
(2) Alert items: every hour, incremental sales for each item that Alert Manager's alerts watch (read-only parse of
    alerts/labels.json; the collector never touches /v1/alerts).
(3) Sales tape: incremental sales for every active watchlist item (group 'watchlist': hourly when liquid, every 2 h
    when thin) and for other items with stored sales in the last `tape_max_age_days` (group 'tape': every 4 h, 12 h when
    thin). Items already covered by the Aramo/alert groups are skipped. Own cap `watchlist_sales_daily_cap`.
Incremental sales = newest-first pages with days = ceil(gap/1d), stop as soon as a page reaches a sale we already store.
Total recurring spend is capped (`recurring_daily_cap`); if the estimate does not fit, the busiest / lowest-value
alert items are marked status='dropped' in `recurring_jobs` (with drop_reason).
"""
import csv, json, math, os, re, time
import mwlib as M
from mwlib import ApiError, cfg, now

OVERLAP_S = 120


def _read_ledger(path):
    rows = []
    try:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                rows.append(r)
    except OSError:
        pass
    return rows


def _still_listed_names(path):
    """Names from the newest 'Still listed:' line of the away-log."""
    try:
        lines = open(path).read().splitlines()
    except OSError:
        return []
    for ln in reversed(lines):
        m = re.search(r"still listed:\s*(.+)$", ln, re.I)
        if m:
            txt = re.sub(r"\.\s*$", "", m.group(1))
            return [x.strip() for x in txt.split(",") if x.strip()]
    return []


def _name_to_id(con, name):
    r = con.execute("SELECT item_id FROM items WHERE lower(name)=lower(?) ORDER BY feed_listing_count DESC LIMIT 1", (name.strip(),)).fetchone()
    return r[0] if r else None


def aramo_sets(con):
    ledger = _read_ledger(cfg(con, "recurring_ledger_path"))
    listed, sold, unresolved = {}, {}, []
    cutoff = time.strftime("%Y-%m-%d", time.localtime(time.time() - cfg(con, "recurring_sold_keep_days") * 86400))
    for r in ledger:
        name, status = (r.get("item") or "").strip(), (r.get("status") or "").strip().upper()
        if not name or name.upper() == "BANKROLL":
            continue
        if status == "LISTED":
            iid = _name_to_id(con, name)
            (listed.__setitem__(iid, name) if iid else unresolved.append(name))
        elif status == "SOLD" and (r.get("date") or "") >= cutoff:
            iid = _name_to_id(con, name)
            (sold.__setitem__(iid, name) if iid else unresolved.append(name))
    for name in _still_listed_names(cfg(con, "recurring_awaylog_path")):
        iid = _name_to_id(con, name)
        (listed.__setitem__(iid, name) if iid else unresolved.append(name))
    for iid in list(sold):
        if iid in listed:
            del sold[iid]
    return listed, sold, unresolved


def hourly_sets(con):
    """Hourly sales tier {item_id: name}, rebuilt every plan() pass (nothing frozen):
    (a) every item in ledger.csv with status OPEN, LISTED or HOLD (name -> item_id), and
    (b) the items behind the alert ids in config `recurring_hourly_alert_ids` (read from labels.json at plan time).
    Returns (items, unresolved_names)."""
    items, unresolved = {}, []
    for r in _read_ledger(cfg(con, "recurring_ledger_path")):
        name, status = (r.get("item") or "").strip(), (r.get("status") or "").strip().upper()
        if name and status in ("OPEN", "LISTED", "HOLD"):
            iid = _name_to_id(con, name) or _name_to_id(con, name.replace("-", " "))
            if iid:
                items[iid] = name
            elif name not in unresolved:
                unresolved.append(name)
    row = con.execute("SELECT value FROM config WHERE key='recurring_hourly_alert_ids'").fetchone()
    ids = {x.strip() for x in str(row[0] if row else "").split(",") if x.strip()}
    if ids:
        try:
            for a in json.load(open(cfg(con, "recurring_alert_labels_path"))).get("alerts", []):
                if str(a.get("id")) in ids and a.get("item_id"):
                    items.setdefault(a["item_id"], a.get("name"))
        except (OSError, ValueError):
            pass
    return items, unresolved


def alert_items(con):
    """{item_id: (name, max_price)} from Alert Manager's labels.json (read-only)."""
    out = {}
    try:
        d = json.load(open(cfg(con, "recurring_alert_labels_path")))
    except (OSError, ValueError):
        return out
    for a in d.get("alerts", []):
        iid = a.get("item_id")
        # API-DOCS-1206: labels.json keeps deleted alerts as history (181 of 281); they must not be polled.
        if a.get("deleted") or a.get("retired") or str(a.get("state") or "").lower().startswith("deleted"):
            continue
        if iid and a.get("kind") in ("item", None):   # entries written without 'kind' (alerts 9509-9515) still watch an item
            old = out.get(iid)
            mp = a.get("max_price") or 0
            out[iid] = (a.get("name"), max(mp, old[1]) if old else mp)
    return out


def _sales_rate_per_hour(con, iid):
    n, t0 = con.execute("SELECT COUNT(*), MIN(sold_at) FROM sales WHERE item_id=? AND sold_at>?", (iid, now() - 86400)).fetchone()
    return (n or 0) / 24.0


def _listing_pages(con, iid):
    r = con.execute("SELECT AVG(pages) FROM (SELECT pages FROM item_listing_pulls WHERE item_id=? ORDER BY id DESC LIMIT 5)", (iid,)).fetchone()[0]
    return min(cfg(con, "recurring_listings_max_pages"), max(1.0, r or 1.0))


def estimate(con, iid, do_listings, do_sales, passes_per_day=24):
    est = 0.0
    if do_sales:
        est += max(1.0, math.ceil(_sales_rate_per_hour(con, iid) / 140.0) + 0.0) * passes_per_day
    if do_listings:
        est += _listing_pages(con, iid) * passes_per_day
    return est


def item_rate_per_day(con, iid):
    """Best available sales/day estimate: max(7d price-summary sales/7, stored sales in 7d / 7)."""
    r = con.execute("SELECT sales FROM latest_prices WHERE item_id=? AND days=7", (iid,)).fetchone()
    n7 = (r[0] or 0) / 7.0 if r else 0.0
    n = con.execute("SELECT COUNT(*) FROM sales WHERE item_id=? AND sold_at>?", (iid, now() - 7 * 86400)).fetchone()[0]
    return max(n7, n / 7.0)


def tape_interval(con, grp, rate):
    if grp == "watchlist":
        return 3600 if rate >= cfg(con, "wl_hot_rate_per_day") else int(cfg(con, "wl_thin_interval_s"))
    return int(cfg(con, "tape_thin_interval_s")) if rate < cfg(con, "tape_thin_rate_per_day") else int(cfg(con, "tape_interval_s"))


def tape_estimate(rate, interval_s):
    passes = 86400.0 / interval_s
    pages = max(1.0, math.ceil(rate / 24.0 * (interval_s / 3600.0) / 140.0))
    return pages * passes


def plan(con):
    """Rebuild recurring_jobs, apply the daily cap, record what was dropped."""
    listed, sold, unresolved = aramo_sets(con)
    alerts = alert_items(con)
    t = now()
    cap = cfg(con, "recurring_daily_cap")
    jobs = {}
    for iid, name in listed.items():
        jobs[("aramo_listed", iid)] = dict(name=name, l=1, s=1, v=10**9)
    for iid, name in sold.items():
        jobs[("aramo_sold", iid)] = dict(name=name, l=0, s=1, v=10**9 - 1)
    for iid, (name, mp) in alerts.items():
        if ("aramo_listed", iid) in jobs or ("aramo_sold", iid) in jobs:
            continue  # already covered, avoid double spend
        jobs[("alert_item", iid)] = dict(name=name, l=0, s=1, v=mp)
    hourly, hourly_unres = hourly_sets(con)
    for iid, name in hourly.items():
        if ("aramo_listed", iid) in jobs or ("aramo_sold", iid) in jobs:
            continue   # the Aramo groups already pull sales every pass
        jobs.pop(("alert_item", iid), None)
        jobs[("hourly", iid)] = dict(name=name, l=0, s=1, v=10**9 - 2)
    alert_passes = max(1.0, 86400.0 / max(3600, _c(con, "recurring_alert_interval_s", cfg(con, "recurring_interval_s"))))
    for k, j in jobs.items():
        j["est"] = estimate(con, k[1], j["l"], j["s"], alert_passes if k[0] == "alert_item" else 24)
        j["interval"] = None
    total = sum(j["est"] for j in jobs.values())
    dropped = []
    drop_reason = {}
    cand = [k for k in jobs if k[0] == "alert_item"]
    # drop busiest first (calls/day > hourly baseline), then lowest value, until it fits
    while total > cap and cand:
        cand.sort(key=lambda k: (jobs[k]["est"] > 24.5, jobs[k]["est"], -jobs[k]["v"]), reverse=True)
        k = cand.pop(0)
        total -= jobs[k]["est"]
        dropped.append(k)
        drop_reason[k] = f"over recurring cap {cap}/day: est {jobs[k]['est']:.0f} calls/day, alert max_price {jobs[k]['v']}"
    # ---- sales tape groups (own cap) ----
    covered = {k[1] for k in jobs if k not in drop_reason}   # alert items we dropped are not covered
    wl_ids = [r[0] for r in con.execute("SELECT item_id FROM watchlist WHERE active=1 ORDER BY item_id")]
    wl_names = {r[0]: r[1] for r in con.execute("SELECT item_id, name FROM watchlist WHERE active=1")}
    tape_jobs = {}
    for iid in wl_ids:
        if iid in covered:
            continue
        rate = item_rate_per_day(con, iid)
        iv = tape_interval(con, "watchlist", rate)
        tape_jobs[("watchlist", iid)] = dict(name=wl_names.get(iid), l=0, s=1, v=int(rate), interval=iv, est=tape_estimate(rate, iv))
    wl_set = set(wl_ids)
    cutoff = now() - int(cfg(con, "tape_max_age_days")) * 86400
    for r in con.execute("SELECT s.item_id, i.name FROM (SELECT item_id, MAX(sold_at) m FROM sales GROUP BY item_id) s "
                         "LEFT JOIN items i ON i.item_id=s.item_id WHERE s.m>?", (cutoff,)):
        iid = r[0]
        if iid in covered or iid in wl_set:
            continue
        rate = item_rate_per_day(con, iid)
        iv = tape_interval(con, "tape", rate)
        tape_jobs[("tape", iid)] = dict(name=r[1], l=0, s=1, v=int(rate), interval=iv, est=tape_estimate(rate, iv))
    # 12 h tier: the top `tape_fast_n` non-watchlist tape items by sales in the last 24 h (rebuilt on every plan pass).
    # Busy items cost about the same pages at 12 h as at 24 h (pages scale with new sales), so the top of the ranking is cheap.
    fast_n = _c(con, "tape_fast_n", 0); fast_iv = _c(con, "tape_fast_interval_s", 43200)
    if fast_n > 0:
        day_ago = now() - 86400
        ranked = []
        for k, j in tape_jobs.items():
            if k[0] != "tape" or j["v"] < cfg(con, "tape_thin_rate_per_day"):
                continue
            n24 = con.execute("SELECT COUNT(*) FROM sales WHERE item_id=? AND sold_at>?", (k[1], day_ago)).fetchone()[0]
            ranked.append((max(n24, j["v"]), k))
        ranked.sort(key=lambda x: (-x[0], x[1][1]))
        for _, k in ranked[:fast_n]:
            tape_jobs[k]["interval"] = fast_iv
            tape_jobs[k]["est"] = tape_estimate(tape_jobs[k]["v"], fast_iv)
    tape_cap = cfg(con, "watchlist_sales_daily_cap")
    tape_total = sum(j["est"] for j in tape_jobs.values())
    tape_dropped = []
    tcand = sorted((k for k in tape_jobs if k[0] == "tape"), key=lambda k: (tape_jobs[k]["est"], tape_jobs[k]["v"]), reverse=True)
    while tape_total > tape_cap and tcand:
        k = tcand.pop(0)
        tape_total -= tape_jobs[k]["est"]
        tape_dropped.append(k)
    jobs_tape_drop = {k: f"over watchlist_sales_daily_cap {tape_cap}/day: est {tape_jobs[k]['est']:.0f} calls/day, ~{tape_jobs[k]['v']} sales/day" for k in tape_dropped}
    con.execute("UPDATE recurring_jobs SET status='stale', updated_at=?", (t,))
    for k, j in jobs.items():
        st = "dropped" if k in drop_reason else "active"
        con.execute("""INSERT INTO recurring_jobs(grp,item_id,name,do_listings,do_sales,est_calls_day,value_hint,status,drop_reason,updated_at,interval_s)
            VALUES(?,?,?,?,?,?,?,?,?,?,NULL) ON CONFLICT(grp,item_id) DO UPDATE SET name=excluded.name, do_listings=excluded.do_listings,
            do_sales=excluded.do_sales, est_calls_day=excluded.est_calls_day, value_hint=excluded.value_hint,
            status=excluded.status, drop_reason=excluded.drop_reason, updated_at=excluded.updated_at, interval_s=NULL""",
                    (k[0], k[1], j["name"], j["l"], j["s"], j["est"], j["v"] if j["v"] < 10**8 else None, st, drop_reason.get(k), t))
    for k, j in tape_jobs.items():
        st = "dropped" if k in jobs_tape_drop else "active"
        con.execute("""INSERT INTO recurring_jobs(grp,item_id,name,do_listings,do_sales,est_calls_day,value_hint,status,drop_reason,updated_at,interval_s)
            VALUES(?,?,?,0,1,?,?,?,?,?,?) ON CONFLICT(grp,item_id) DO UPDATE SET name=excluded.name, do_listings=0,
            do_sales=1, est_calls_day=excluded.est_calls_day, value_hint=excluded.value_hint,
            status=excluded.status, drop_reason=excluded.drop_reason, updated_at=excluded.updated_at, interval_s=excluded.interval_s""",
                    (k[0], k[1], j["name"], j["est"], j["v"], st, jobs_tape_drop.get(k), t, j["interval"]))
    summary = {"at": t, "cap": cap, "est_total_calls_day": round(total, 1),
               "tape_cap": tape_cap, "tape_est_calls_day": round(tape_total, 1),
               "tape_watchlist": sum(1 for k in tape_jobs if k[0] == "watchlist"),
               "tape_other": sum(1 for k in tape_jobs if k[0] == "tape") - sum(1 for k in tape_dropped),
               "tape_dropped": [{"item_id": k[1], "name": tape_jobs[k]["name"], "est": round(tape_jobs[k]["est"], 1)} for k in tape_dropped][:50],
               "aramo_listed": len(listed), "aramo_sold": len(sold), "alert_items": len(alerts),
               "alert_dropped": [{"item_id": k[1], "name": jobs[k]["name"], "est": round(jobs[k]["est"], 1), "reason": drop_reason[k]} for k in dropped],
               "unresolved_names": unresolved, "hourly_items": sum(1 for k in jobs if k[0] == "hourly"),
               "tape_fast_12h": sum(1 for k, j in tape_jobs.items() if k[0] == "tape" and j["interval"] == fast_iv and k not in jobs_tape_drop and fast_n > 0),
               "hourly_unresolved_names": hourly_unres}
    M.kv_set(con, "recurring_plan", json.dumps(summary))
    return summary


def pull_sales_incremental(d, iid, purpose, max_pages=None, tape=False):
    """Newest-first pages until we reach sales already stored. Returns (new_rows, pages).
    tape=True (watchlist / tape groups): first look uses `watchlist_first_look_days`; an item more than 3 h behind
    (or with no stored sales) may page up to `watchlist_catchup_max_pages` so the gap closes in one pass."""
    con = d.con
    last = con.execute("SELECT MAX(sold_at) FROM sales WHERE item_id=?", (iid,)).fetchone()[0]
    if tape:
        behind = last is None or (now() - last) > 3 * 3600
        max_pages = max_pages or cfg(con, "watchlist_catchup_max_pages" if behind else "watchlist_sales_max_pages")
    else:
        max_pages = max_pages or cfg(con, "recurring_sales_max_pages")
    if last:
        days = min(90, max(1, math.ceil((now() - last) / 86400)))
        floor = last - OVERLAP_S
    else:
        days = int(cfg(con, "watchlist_first_look_days")) if tape else 7   # nothing stored yet: a short first look
        floor = None
    before, pages, new = None, 0, 0
    batch = {}   # identical-sale ranks (dup_idx) carry across this pull's pages
    while pages < max_pages:
        p = {"days": days, "limit": 150}
        if before:
            p["before"] = before
        body = d.call(f"/v1/items/{iid}/sales", p, purpose)
        sl = body.get("sales") or []
        new += sum(1 for S in sl if M.upsert_sale(con, iid, S, batch))
        d.api.note_rows(len(sl)); pages += 1
        before = body.get("next_before")
        ts = [S.get("sold_at") for S in sl if S.get("sold_at")]
        if not before or (floor is not None and ts and min(ts) <= floor):
            break
    return new, pages


def pull_listings(d, iid, purpose, max_pages=None):
    con = d.con
    max_pages = max_pages or cfg(con, "recurring_listings_max_pages")
    after, pages, seen, new = None, 0, 0, 0
    batch = {}
    while pages < max_pages:
        p = {"limit": 150}
        if after:
            p["after"] = after
        body = d.call(f"/v1/items/{iid}/listings", p, purpose)
        ll = body.get("listings") or []
        new += sum(1 for L in ll if M.upsert_listing(con, L, item_id=iid, source="item_listings", batch=batch))
        seen += len(ll); d.api.note_rows(len(ll)); pages += 1
        after = body.get("next_after")
        if not after:
            break
    con.execute("INSERT INTO item_listing_pulls(item_id,pulled_at,rows,pages,request_id) VALUES(?,?,?,?,NULL)", (iid, now(), seen, pages))
    return seen, new, pages


def _used_today(con):
    """Aramo + alert recurring calls today (the tape groups have their own cap)."""
    return con.execute("SELECT COUNT(*) FROM api_calls WHERE quota_day=? AND purpose LIKE 'recurring:%' "
                       "AND purpose NOT LIKE 'recurring:watchlist:%' AND purpose NOT LIKE 'recurring:tape:%' AND market=1",
                       (M.quota_day(),)).fetchone()[0]


def _tape_used_today(con):
    return con.execute("SELECT COUNT(*) FROM api_calls WHERE quota_day=? AND (purpose LIKE 'recurring:watchlist:%' "
                       "OR purpose LIKE 'recurring:tape:%') AND market=1", (M.quota_day(),)).fetchone()[0]


def _c(con, key, default):
    """config value with a local default (no mwlib DEFAULTS edit needed)."""
    r = con.execute("SELECT value FROM config WHERE key=?", (key,)).fetchone()
    try:
        return int(r[0]) if r else default
    except (TypeError, ValueError):
        return default


def _sale_ts(row):
    """Parse a ledger sale date (YYYY-MM-DD HH:MM, optional CET/CEST) to a unix timestamp, or None."""
    raw = (row.get("sale date") or "").strip()
    if not raw:
        return None
    raw = raw.replace(" CET", "").replace(" CEST", "").strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return int(time.mktime(time.strptime(raw, fmt)))
        except ValueError:
            continue
    return None


def ledger_shop_rows(con):
    """LISTED rows and recently-SOLD rows from the ledger. Cost 0 / missing alert id is fine; items are matched by name.
    Returns (listed {id:name}, listed_rows {id:qty}, sold_recent {id:name}, unresolved [names])."""
    listed, listed_rows, sold_recent, unresolved = {}, {}, {}, []
    keep_s = _c(con, "shop_sold_keep_s", 21600)  # keep pulling sales for items sold in the last 6 h
    cutoff = now() - keep_s
    for r in _read_ledger(cfg(con, "recurring_ledger_path")):
        name = (r.get("item") or "").strip()
        status = (r.get("status") or "").strip().upper()
        if not name or name.upper() == "BANKROLL" or status not in ("LISTED", "SOLD"):
            continue
        try:
            qty = max(1, int(r.get("qty") or 1))
        except (TypeError, ValueError):
            qty = 1
        iid = _name_to_id(con, name)
        if not iid:
            if status == "LISTED":
                unresolved.append(name)
            continue
        if status == "LISTED":
            listed[iid] = name
            listed_rows[iid] = listed_rows.get(iid, 0) + qty
        elif status == "SOLD":
            ts = _sale_ts(r)
            if ts is not None and ts >= cutoff:
                sold_recent[iid] = name
    return listed, listed_rows, sold_recent, unresolved


def feed_shop_items(con):
    """Items in Ryan's CURRENT shop opening as seen by the feed (zero extra calls): the newest Aramo shop_id seen in the
    last 36 h. An item stays if it was last seen recently (still in the shop) OR stored Aramo sales do not yet cover every
    stored listing row. Identical same-price copies can collapse to one listings row (unique key uses listed_at), so we
    do not drop an item only because sold >= row count while last_seen is still fresh. Cost is not used."""
    seller = cfg(con, "recurring_seller")
    r = con.execute("SELECT shop_id, MAX(first_seen) FROM listings WHERE owner=? AND first_seen>? GROUP BY shop_id "
                    "ORDER BY MAX(first_seen) DESC LIMIT 1", (seller, now() - 36 * 3600)).fetchone()
    if not r or not r[0]:
        return {}
    shop = r[0]
    fresh = _c(con, "shop_fresh_max_s", 1800)
    out = {}
    for iid, name, n, last in con.execute(
            "SELECT item_id, name, COUNT(*), MAX(last_seen) FROM listings WHERE owner=? AND shop_id=? GROUP BY item_id",
            (seller, shop)).fetchall():
        sold = con.execute("SELECT COUNT(*) FROM sales WHERE owner=? AND shop_id=? AND item_id=?", (seller, shop, iid)).fetchone()[0]
        if sold < n or (last and now() - last <= fresh):
            out[iid] = name
    return out


def shop_item_set(con):
    """{item_id: name} for the 15-min shop pass: every ledger LISTED item (NX included, cost 0 is fine) UNION the
    feed-derived current shop UNION ledger items SOLD in the last shop_sold_keep_s (default 6 h), so sales confirmation
    stays on the 15-min cadence. Away-log 'Still listed' is not used (it goes stale)."""
    listed, _rows, sold_recent, _unres = ledger_shop_rows(con)
    items = dict(listed)
    for iid, name in feed_shop_items(con).items():
        items.setdefault(iid, name)
    for iid, name in sold_recent.items():
        items.setdefault(iid, name)
    return items


def alerts_all_paused():
    """True while Alert Manager's global hold is set (schedules.json 'global_hold'); read-only, no API call."""
    try:
        d = json.load(open("/workspace/maple/alerts/schedules.json"))
    except (OSError, ValueError):
        return False
    return bool(d.get("global_hold"))


def run_shop_pass(d):
    """Fast Aramo-shop pass (default every 15 min): current listings + incremental sales for each item in Ryan's shop.
    Re-prioritisation inside the existing collector budget: the hourly pass skips aramo_listed when this ran <10 min ago,
    and alert_item sales are slowed while alerts are all paused (see run_pass). Never touches /v1/alerts."""
    con = d.con
    b = d.budget()
    reserve, remaining = b["reserve"], b["q"]["remaining"]
    out = {"items": 0, "calls": 0, "skipped": None, "at": now()}
    if remaining <= reserve:
        out["skipped"] = f"remaining {remaining} <= reserve {reserve}"
        M.kv_set(con, "shop_pass_last_result", json.dumps(out)); return out
    listed, listed_rows, sold_recent, unresolved = ledger_shop_rows(con)
    items = shop_item_set(con)
    out["listed_rows"] = sum(listed_rows.values())
    out["listed_ids"] = {str(i): {"name": listed[i], "rows": listed_rows[i]} for i in sorted(listed)}
    out["watching_sold"] = {str(i): n for i, n in sold_recent.items() if i not in listed}
    out["unresolved"] = unresolved
    out["names"] = {str(i): n for i, n in items.items()}
    c0 = con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0]
    for iid, name in items.items():
        if d.api.daily_blocked_until > time.time():
            out["skipped"] = "daily blocked"; break
        if M.quota_state(con)["remaining"] <= reserve:
            out["skipped"] = "reserve reached mid-pass"; break
        try:
            _seen, _new, _pg = pull_listings(d, iid, "shop:listings")
            pull_sales_incremental(d, iid, "shop:sales")
            con.execute("UPDATE recurring_jobs SET last_run_at=?, last_ok_at=?, runs=runs+1 WHERE grp='aramo_listed' AND item_id=?",
                        (now(), now(), iid))
            out["items"] += 1
        except ApiError as e:
            if e.status in (401, 403):
                raise
            if e.status == 429:
                d.recurring_retry_at = max(getattr(d, "recurring_retry_at", 0), time.time() + max(e.retry_after or 30, 5) + 2)
                out["skipped"] = f"429 retry_after={e.retry_after}"; break
            out["skipped"] = f"error {e.status} on item {iid}; continuing"
    out["calls"] = con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0] - c0
    out["at"] = now()
    out["item_ids"] = sorted(items)[:40]
    M.kv_set(con, "shop_pass_last_result", json.dumps(out))
    if out["items"]:
        M.kv_set(con, "shop_pass_last", time.time())
    return out


def run_pass(d, force_alerts=False):
    """One hourly pass. Aramo group always (cheap); alert group hourly, or every 3 h while today's budget can't carry the feed."""
    con = d.con
    b = d.budget()
    reserve, remaining = b["reserve"], b["q"]["remaining"]
    cap = cfg(con, "recurring_daily_cap")
    summary = plan(con)
    out = {"aramo": 0, "alerts": 0, "calls": 0, "skipped": None}
    c0 = con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0]
    if remaining <= reserve:
        out["skipped"] = f"remaining {remaining} <= reserve {reserve}"
        M.kv_set(con, "recurring_last", json.dumps(out)); return out
    # is the feed budget tight today? (feed demand until reset ~ 163/h from 400 listings/min)
    feed_demand = b["secs_left"] / 3600.0 * 163
    tight = (remaining - reserve - b["prices_need"]) < feed_demand
    jobs = con.execute("SELECT * FROM recurring_jobs WHERE status='active' ORDER BY CASE grp WHEN 'aramo_listed' THEN 0 WHEN 'aramo_sold' THEN 1 WHEN 'hourly' THEN 2 WHEN 'alert_item' THEN 3 WHEN 'watchlist' THEN 4 ELSE 5 END, COALESCE(last_ok_at,0), item_id").fetchall()
    out["watchlist"] = 0; out["tape"] = 0
    last_alert = float(M.kv_get(con, "recurring_alert_last", "0") or 0)
    alert_iv = cfg(con, "recurring_tight_interval_s") if tight else _c(con, "recurring_alert_interval_s", cfg(con, "recurring_interval_s"))
    alerts_paused = alerts_all_paused()
    if alerts_paused:   # all alerts paused: their sales polls are low value; free the calls for the 15-min shop pass
        alert_iv = max(alert_iv, _c(con, "recurring_alert_paused_interval_s", 21600))
    out["alerts_paused_slow"] = bool(alerts_paused)
    alert_due = force_alerts or (time.time() - last_alert) >= alert_iv - 30
    shop_recent = (_c(con, "shop_pass_enabled", 1) == 1 and
                   (time.time() - float(M.kv_get(con, "shop_pass_last", "0") or 0)) < 600)
    out["tight_budget"] = bool(tight)
    tape_cap = cfg(con, "watchlist_sales_daily_cap")
    for j in jobs:
        grp = j["grp"]
        is_tape = grp in ("watchlist", "tape")
        if grp == "alert_item" and not alert_due:
            continue
        if grp == "aramo_listed" and shop_recent:
            continue                              # the 15-min shop pass just covered it
        if is_tape:
            iv = j["interval_s"] or 3600
            if j["last_ok_at"] and (now() - j["last_ok_at"]) < iv - 60:
                continue                      # not due yet
            if grp == "tape" and tight:
                continue                      # tight budget: only the watchlist keeps its tape cadence
            if _tape_used_today(con) >= tape_cap:
                out["tape_skipped"] = f"watchlist_sales_daily_cap {tape_cap} reached"; break
            if M.quota_state(con)["remaining"] <= reserve:
                out["skipped"] = "reserve reached mid-pass"; break
            if hasattr(d, "between_jobs"):
                d.between_jobs()              # keep the newest-listings feed and on-demand work moving during long passes
        elif _used_today(con) >= cap:
            out["skipped"] = f"recurring daily cap {cap} reached"; break
        if d.api.daily_blocked_until > time.time():
            break
        cj = con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0]
        try:
            ns = nl = 0; nlist_seen = None
            if j["do_listings"]:
                nlist_seen, nl, _ = pull_listings(d, j["item_id"], f"recurring:{grp}:listings")
            if j["do_sales"]:
                ns, _ = pull_sales_incremental(d, j["item_id"], f"recurring:{grp}:sales", tape=is_tape)
            calls = con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0] - cj
            con.execute("""UPDATE recurring_jobs SET last_run_at=?, last_ok_at=?, runs=runs+1, last_calls=?, last_new_sales=?,
                           last_listings=?, last_error=NULL WHERE grp=? AND item_id=?""", (now(), now(), calls, ns, nlist_seen, grp, j["item_id"]))
            out["aramo" if grp.startswith("aramo") else ("watchlist" if grp == "watchlist" else "tape" if grp == "tape" else "alerts")] += 1
        except ApiError as e:
            con.execute("UPDATE recurring_jobs SET last_run_at=?, runs=runs+1, last_error=? WHERE grp=? AND item_id=?",
                        (now(), str(e)[:200], grp, j["item_id"]))
            if e.status == 429:
                ra = max(e.retry_after or 30, 5)
                d.recurring_retry_at = time.time() + ra + 2
                out["skipped"] = f"429 retry_after={ra}s; resume next pass"
                d.log_fn(f"recurring: 429 retry_after={ra}s; pausing recurring until then")
                break
            if e.status in (401, 403):
                raise
            out["skipped"] = f"error {e.status} on item {j['item_id']}; continuing"
    if any(j["grp"] == "alert_item" for j in jobs) and alert_due:
        M.kv_set(con, "recurring_alert_last", time.time())
    out["calls"] = con.execute("SELECT COUNT(*) FROM api_calls").fetchone()[0] - c0
    out["at"] = now()
    out["plan_est_calls_day"] = summary["est_total_calls_day"]
    M.kv_set(con, "recurring_last", json.dumps(out))
    return out
