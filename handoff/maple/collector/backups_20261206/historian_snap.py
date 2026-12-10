#!/usr/bin/env python3
"""Historian hourly current-listings snapshots (14-day trial).

Separate job group from Aramo/alert recurring: own daily cap
(`historian_snap_daily_cap` ~1600), purpose prefix `historian_snap:`.
Ranks the top N scrolls and top N NX items by latest 7-day sales,
re-ranks once per Europe/Berlin calendar day, and stores every pass as
listing snapshots so time-to-sell can be derived (per-pass `pass_seen_at`,
and `disappeared_at` on `historian_listing_presence` when a listing is
gone from a later pass of the same item).

Flips keep priority (on-demand runs first in the daemon loop). Thinning:
below `historian_snap_thin_remaining` (~3000) use top `historian_snap_thin_n`
(10) each; below `historian_snap_skip_remaining` (~1500) skip the pass.
The trial auto-expires at `historian_snap_until_ts` (01:00 CET 11 Dec 2026)
and sets flag `historian_snap_expired`.
"""
from __future__ import annotations

from datetime import datetime

import mwlib as M
from mwlib import ApiError, cfg, now

PURPOSE = "historian_snap:listings"
FLAG_EXPIRED = "historian_snap_expired"
PASS0_LO, PASS0_HI = 641, 680


def rank_day(ts=None) -> str:
    return datetime.fromtimestamp(ts or now(), M.BERLIN).strftime("%Y-%m-%d")


def trial_until_ts(con) -> int:
    return int(cfg(con, "historian_snap_until_ts"))


def trial_active(con, ts=None) -> bool:
    return int(ts or now()) < trial_until_ts(con)


def maybe_expire(con, log_fn=None) -> bool:
    """If the trial end has passed, set the expired flag once and log it.

    Returns True when the trial is no longer active.
    """
    active = trial_active(con)
    row = con.execute("SELECT active FROM flags WHERE name=?", (FLAG_EXPIRED,)).fetchone()
    was = bool(row["active"]) if row else False
    if active:
        if was:
            M.set_flag(con, FLAG_EXPIRED, False)
            if log_fn:
                log_fn("historian snap: expired flag cleared (trial end is still in the future)")
        return False
    until = trial_until_ts(con)
    detail = f"trial ended at {M.berlin(until)} (historian_snap_until_ts={until})"
    M.set_flag(con, FLAG_EXPIRED, True, detail)
    if not was and log_fn:
        log_fn(f"historian snap EXPIRED: {detail}; hourly snapshots will not run")
    return True


def snap_calls_today(con, day=None) -> int:
    day = day or M.quota_day()
    r = con.execute(
        "SELECT COUNT(*) FROM api_calls WHERE quota_day=? AND purpose LIKE 'historian_snap:%' AND market=1",
        (day,),
    ).fetchone()
    return int(r[0] if r else 0)


def listing_key(L, item_id=None):
    item_id = L.get("item_id", item_id)
    stats = L.get("stats")
    per_bundle = L.get("per_bundle")
    return (
        M.WORLD,
        L.get("shop_id") or "",
        item_id,
        M.stats_key(stats),
        L.get("unit_price") if L.get("unit_price") is not None else -1,
        per_bundle if per_bundle is not None else 1,
        L.get("listed_at") or 0,
    )


def _latest_7d_sql():
    return """
        SELECT p.item_id, p.name, p.sales AS sales_7d, p.listings, p.typical, p.fetched_at
        FROM price_summaries p
        JOIN (
            SELECT item_id, MAX(fetched_at) AS ft
            FROM price_summaries
            WHERE days=7
            GROUP BY item_id
        ) m ON p.item_id=m.item_id AND p.days=7 AND p.fetched_at=m.ft
    """


def top_items(con, grp: str, n: int):
    """Top n items in grp ('scrolls' or 'nx') by latest 7-day sales."""
    n = max(0, int(n))
    if n == 0:
        return []
    if grp == "scrolls":
        filt = "(COALESCE(i.category, i.bucket)='scrolls' OR p.item_id BETWEEN 2040000 AND 2049999)"
    elif grp == "nx":
        filt = "COALESCE(i.is_nx, 0)=1"
    else:
        raise ValueError(f"unknown group {grp}")
    rows = con.execute(
        f"""
        SELECT p.item_id,
               COALESCE(p.name, i.name) AS name,
               COALESCE(p.sales_7d, 0) AS sales_7d
        FROM ({_latest_7d_sql()}) p
        LEFT JOIN items i ON i.item_id=p.item_id
        WHERE {filt}
        ORDER BY COALESCE(p.sales_7d, 0) DESC, p.item_id ASC
        LIMIT ?
        """,
        (n,),
    ).fetchall()
    return [{"item_id": r["item_id"], "name": r["name"], "sales_7d": r["sales_7d"], "grp": grp} for r in rows]


def _prev_roster(con, grp: str):
    day = con.execute(
        "SELECT MAX(rank_day) FROM historian_listing_roster WHERE grp=?", (grp,)
    ).fetchone()[0]
    if not day:
        return "", {}
    rows = con.execute(
        "SELECT item_id, rank, name, sales_7d FROM historian_listing_roster WHERE rank_day=? AND grp=?",
        (day, grp),
    ).fetchall()
    return day, {r["item_id"]: dict(r) for r in rows}


def ensure_roster(con, n: int, log_fn=None, ts=None):
    """Re-rank when the Berlin date has changed (or no roster yet). Log membership changes.

    Returns (scrolls, nx, rank_day, events).
    """
    day = rank_day(ts)
    have = con.execute(
        "SELECT COUNT(*) FROM historian_listing_roster WHERE rank_day=?", (day,)
    ).fetchone()[0]
    if have:
        rows = con.execute(
            "SELECT * FROM historian_listing_roster WHERE rank_day=? ORDER BY grp, rank", (day,)
        ).fetchall()
        scrolls = [dict(r) for r in rows if r["grp"] == "scrolls"]
        nx = [dict(r) for r in rows if r["grp"] == "nx"]
        return scrolls, nx, day, []

    t = int(ts or now())
    events = []
    out = {"scrolls": [], "nx": []}
    for grp in ("scrolls", "nx"):
        items = top_items(con, grp, n)
        prev_day, prev = _prev_roster(con, grp)
        new_ids = {it["item_id"] for it in items}
        for it in items:
            iid = it["item_id"]
            rank = items.index(it) + 1
            it["rank"] = rank
            con.execute(
                """INSERT INTO historian_listing_roster(rank_day,grp,rank,item_id,name,sales_7d,ranked_at)
                   VALUES(?,?,?,?,?,?,?)""",
                (day, grp, rank, iid, it["name"], it["sales_7d"], t),
            )
            if not prev:
                continue
            if iid not in prev:
                events.append({
                    "grp": grp, "item_id": iid, "name": it["name"], "change": "added",
                    "rank": rank, "prev_rank": None, "sales_7d": it["sales_7d"], "prev_day": prev_day,
                })
            elif prev[iid]["rank"] != rank:
                events.append({
                    "grp": grp, "item_id": iid, "name": it["name"], "change": "rank_change",
                    "rank": rank, "prev_rank": prev[iid]["rank"], "sales_7d": it["sales_7d"], "prev_day": prev_day,
                })
        if prev:
            for iid, old in prev.items():
                if iid not in new_ids:
                    events.append({
                        "grp": grp, "item_id": iid, "name": old["name"], "change": "removed",
                        "rank": None, "prev_rank": old["rank"], "sales_7d": old["sales_7d"], "prev_day": prev_day,
                    })
        out[grp] = items

    for ev in events:
        con.execute(
            """INSERT INTO historian_listing_rank_log(ts,rank_day,prev_day,grp,item_id,name,change,rank,prev_rank,sales_7d)
               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (t, day, ev["prev_day"], ev["grp"], ev["item_id"], ev["name"],
             ev["change"], ev["rank"], ev["prev_rank"], ev["sales_7d"]),
        )
    if log_fn:
        if events:
            bits = [f"{e['change']} {e['grp']}:{e['item_id']} rank={e['rank']} prev={e['prev_rank']}" for e in events]
            log_fn(f"historian snap membership {day}: " + "; ".join(bits))
        else:
            log_fn(
                f"historian snap roster {day}: {len(out['scrolls'])} scrolls, "
                f"{len(out['nx'])} nx (first rank or unchanged set)"
            )
    return out["scrolls"], out["nx"], day, events


def pass_size(remaining: int, con) -> tuple[int, int, str | None]:
    """Return (n_per_group, thinned, skip_reason). thinned: 0 full, 1 thin, 2 skip."""
    skip_at = int(cfg(con, "historian_snap_skip_remaining"))
    thin_at = int(cfg(con, "historian_snap_thin_remaining"))
    top_n = int(cfg(con, "historian_snap_top_n"))
    thin_n = int(cfg(con, "historian_snap_thin_n"))
    if remaining <= skip_at:
        return 0, 2, f"remaining {remaining} <= skip threshold {skip_at}"
    if remaining < thin_at:
        return thin_n, 1, None
    return top_n, 0, None


def next_hourly_pass_no(con) -> int:
    r = con.execute(
        "SELECT COALESCE(MAX(pass_no), 0) FROM historian_listing_passes WHERE source='hourly'"
    ).fetchone()
    return int(r[0]) + 1


def _insert_snapshot(con, pass_id, pass_at, iid, L):
    stats = L.get("stats")
    key = listing_key(L, iid)
    world, shop_id, item_id, variant, unit_price, per_bundle, listed_at = key
    per_bundle_raw, bundles = L.get("per_bundle"), L.get("bundles")
    qty = per_bundle_raw * bundles if isinstance(per_bundle_raw, int) and isinstance(bundles, int) else None
    con.execute(
        """INSERT OR IGNORE INTO historian_listing_snapshots(
              pass_id, pass_seen_at, item_id, name, shop_id, seq, variant,
              unit_price, per_bundle, listed_at, price, bundles, quantity,
              channel, room, owner, title, api_seen_at)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (pass_id, pass_at, item_id, L.get("name"), shop_id, L.get("seq"), variant,
         unit_price, per_bundle, listed_at, L.get("price"), bundles, qty,
         L.get("channel"), L.get("room"), L.get("owner"), L.get("title"), L.get("seen_at")),
    )
    return key


def _upsert_presence(con, pass_id, pass_at, key):
    world, shop_id, item_id, variant, unit_price, per_bundle, listed_at = key
    con.execute(
        """INSERT INTO historian_listing_presence(
              world, shop_id, item_id, variant, unit_price, per_bundle, listed_at,
              first_pass_id, last_pass_id, first_seen_at, last_seen_at, disappeared_at)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,NULL)
           ON CONFLICT(world, shop_id, item_id, variant, unit_price, per_bundle, listed_at)
           DO UPDATE SET last_pass_id=excluded.last_pass_id,
                         last_seen_at=excluded.last_seen_at,
                         disappeared_at=NULL""",
        (world, shop_id, item_id, variant, unit_price, per_bundle, listed_at,
         pass_id, pass_id, pass_at, pass_at),
    )


def mark_disappeared(con, pass_id, pass_at, fetched_item_ids, seen_keys):
    """Mark presence rows gone from this pass. Only items actually fetched this pass."""
    if not fetched_item_ids:
        return 0
    seen = set(seen_keys)
    n = 0
    q = ",".join("?" * len(fetched_item_ids))
    rows = con.execute(
        f"""SELECT world, shop_id, item_id, variant, unit_price, per_bundle, listed_at
            FROM historian_listing_presence
            WHERE disappeared_at IS NULL AND item_id IN ({q})""",
        tuple(fetched_item_ids),
    ).fetchall()
    for r in rows:
        key = (r["world"], r["shop_id"], r["item_id"], r["variant"], r["unit_price"], r["per_bundle"], r["listed_at"])
        if key in seen:
            continue
        con.execute(
            """UPDATE historian_listing_presence SET disappeared_at=?
               WHERE world=? AND shop_id=? AND item_id=? AND variant=?
                 AND unit_price IS ? AND per_bundle IS ? AND listed_at IS ?
                 AND disappeared_at IS NULL""",
            (pass_at, *key),
        )
        n += 1
    return n


def pull_and_snapshot(d, pass_id, pass_at, iid, max_pages, cap_left):
    """Pull up to max_pages of current listings; snapshot and upsert into listings.

    Stops early if cap_left pages are exhausted. Returns dict with keys, pages, seen, new, more.
    """
    after, pages, seen, new = None, 0, 0, 0
    batch = {}
    keys = []
    more = False
    log_fn = getattr(d, "log_fn", None)
    while pages < max_pages:
        if cap_left is not None and pages >= cap_left:
            more = True
            break
        p = {"limit": 150}
        if after:
            p["after"] = after
        body = d.call(f"/v1/items/{iid}/listings", p, PURPOSE)
        ll = body.get("listings") or []
        for L in ll:
            keys.append(_insert_snapshot(d.con, pass_id, pass_at, iid, L))
            new += 1 if M.upsert_listing(d.con, L, item_id=iid, source="item_listings", batch=batch) else 0
        seen += len(ll)
        if hasattr(d, "api") and hasattr(d.api, "note_rows"):
            d.api.note_rows(len(ll))
        pages += 1
        after = body.get("next_after")
        if not after:
            more = False
            break
        more = True
    else:
        more = bool(after)
    d.con.execute(
        "INSERT INTO item_listing_pulls(item_id,pulled_at,rows,pages,request_id) VALUES(?,?,?,?,NULL)",
        (iid, pass_at, seen, pages),
    )
    if log_fn:
        log_fn(f"historian snap item={iid} pages={pages} seen={seen} new={new}")
    return {"keys": keys, "pages": pages, "seen": seen, "new": new, "more": more}


def _open_pass(con, pass_no, source, started_at, quota_day, rday, n_scrolls, n_nx, thinned, skip_reason, status):
    cur = con.execute(
        """INSERT INTO historian_listing_passes(
              pass_no, source, started_at, quota_day, rank_day, n_scrolls, n_nx, n_items,
              thinned, skip_reason, status)
           VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (pass_no, source, started_at, quota_day, rday, n_scrolls, n_nx, n_scrolls + n_nx,
         thinned, skip_reason, status),
    )
    return cur.lastrowid


def _finish_pass(con, pass_id, **kw):
    if not kw:
        return
    sets = ", ".join(f"{k}=?" for k in kw)
    con.execute(f"UPDATE historian_listing_passes SET {sets}, finished_at=? WHERE id=?",
                (*kw.values(), now(), pass_id))


def run_pass(d) -> dict:
    """One scheduled hourly snapshot pass. Safe to call when not due; caller owns the schedule."""
    con = d.con
    log_fn = getattr(d, "log_fn", None)

    def log(*a):
        if log_fn:
            log_fn(*a)

    if maybe_expire(con, log_fn):
        return {"status": "expired", "calls": 0, "thinned": 2, "skip_reason": "trial expired"}

    maybe_import_pass_zero(con, log_fn)

    b = d.budget()
    remaining = int(b["q"]["remaining"])
    cap = int(cfg(con, "historian_snap_daily_cap"))
    used = snap_calls_today(con)
    cap_left = max(0, cap - used)
    n, thinned, skip_reason = pass_size(remaining, con)
    qday = M.quota_day()

    if skip_reason:
        log(f"historian snap skipped: {skip_reason}")
        _open_pass(con, next_hourly_pass_no(con), "hourly", now(), qday, rank_day(), 0, 0, 2, skip_reason, "skipped")
        pid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        _finish_pass(con, pid, calls=0, pages=0, n_listings=0)
        return {"status": "skipped", "calls": 0, "thinned": 2, "skip_reason": skip_reason, "remaining": remaining}

    if cap_left <= 0:
        skip_reason = f"daily cap {cap} reached ({used} calls today)"
        log(f"historian snap skipped: {skip_reason}")
        _open_pass(con, next_hourly_pass_no(con), "hourly", now(), qday, rank_day(), 0, 0, 2, skip_reason, "skipped")
        pid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        _finish_pass(con, pid, calls=0, pages=0)
        return {"status": "skipped", "calls": 0, "thinned": 2, "skip_reason": skip_reason, "used": used}

    # Re-rank against the full top-N even when this pass is thinned, so membership
    # is comparable day to day. Then slice to n for the actual pull.
    full_n = int(cfg(con, "historian_snap_top_n"))
    scrolls, nx, rday, events = ensure_roster(con, full_n, log_fn=log_fn)
    take_s, take_n = scrolls[:n], nx[:n]
    items = [("scrolls", it) for it in take_s] + [("nx", it) for it in take_n]
    if thinned == 1:
        log(f"historian snap thinning: remaining={remaining}, using top {n} each "
            f"({len(take_s)} scrolls + {len(take_n)} nx)")

    started = now()
    pass_no = next_hourly_pass_no(con)
    pass_id = _open_pass(con, pass_no, "hourly", started, qday, rday,
                         len(take_s), len(take_n), thinned, None, "running")
    maxp = int(cfg(con, "historian_snap_max_pages"))
    calls_before = snap_calls_today(con)
    fetched_ids = []
    seen_keys = []
    total_seen = total_new = total_pages = 0
    status = "ok"
    err = None
    retry_at = 0

    for grp, it in items:
        left = cap - snap_calls_today(con)
        if left <= 0:
            status = "partial"
            err = "daily cap reached mid-pass"
            log(f"historian snap {err}")
            break
        iid = it["item_id"]
        try:
            res = pull_and_snapshot(d, pass_id, started, iid, maxp, left)
        except ApiError as e:
            if e.status == 429:
                retry_at = now() + min(max(int(e.retry_after or 30), 5), 900)
                status = "partial"
                err = f"429 retry_after={e.retry_after}"
                log(f"historian snap 429, pausing until {M.berlin(retry_at)}")
                break
            status = "partial"
            err = str(e)[:200]
            log(f"historian snap item={iid} failed: {e}")
            break
        fetched_ids.append(iid)
        seen_keys.extend(res["keys"])
        total_seen += res["seen"]
        total_new += res["new"]
        total_pages += res["pages"]
        for k in res["keys"]:
            _upsert_presence(con, pass_id, started, k)

    n_disappeared = mark_disappeared(con, pass_id, started, fetched_ids, seen_keys)
    calls = snap_calls_today(con) - calls_before
    _finish_pass(con, pass_id, n_listings=total_seen, n_new=total_new, n_disappeared=n_disappeared,
                 calls=calls, pages=total_pages, status=status, skip_reason=err)
    log(f"historian snap pass_no={pass_no} id={pass_id} status={status} items={len(fetched_ids)} "
        f"listings={total_seen} new={total_new} disappeared={n_disappeared} calls={calls} pages={total_pages}")
    out = {
        "status": status, "pass_no": pass_no, "pass_id": pass_id, "calls": calls, "pages": total_pages,
        "n_listings": total_seen, "n_new": total_new, "n_disappeared": n_disappeared,
        "n_scrolls": len(take_s), "n_nx": len(take_n), "thinned": thinned, "rank_day": rday,
        "items": [{"grp": g, "item_id": it["item_id"], "name": it.get("name"), "rank": it.get("rank"),
                    "sales_7d": it.get("sales_7d")} for g, it in items],
        "membership_events": len(events), "remaining": remaining,
    }
    if retry_at:
        out["retry_at"] = retry_at
    if err:
        out["error"] = err
    return out


def maybe_import_pass_zero(con, log_fn=None) -> dict | None:
    """When requests 641-680 have all finished, store them as pass_no=0 (queued_oneoff)."""
    already = con.execute(
        "SELECT id FROM historian_listing_passes WHERE pass_no=0 AND source='queued_oneoff'"
    ).fetchone()
    if already:
        return None
    rows = list(con.execute(
        "SELECT id, item_id, status, calls, started_at, done_at, result FROM requests WHERE id BETWEEN ? AND ?",
        (PASS0_LO, PASS0_HI),
    ))
    if len(rows) < (PASS0_HI - PASS0_LO + 1):
        return None
    pending = [r["id"] for r in rows if r["status"] not in ("done", "error", "cancelled")]
    if pending:
        return None
    done = [r for r in rows if r["status"] == "done"]
    if not done:
        return None
    started = min(r["started_at"] or r["done_at"] or 0 for r in done)
    finished = max(r["done_at"] or 0 for r in done)
    item_ids = [r["item_id"] for r in done if r["item_id"]]
    if not item_ids or not started:
        return None
    # Listings last_seen in the pull window (plus a small slack) for these items.
    slack = 15
    q = ",".join("?" * len(item_ids))
    listings = list(con.execute(
        f"""SELECT * FROM listings
            WHERE item_id IN ({q}) AND last_seen BETWEEN ? AND ?
              AND source='item_listings'""",
        (*item_ids, started - slack, finished + slack),
    ))
    rday = rank_day(started)
    # Split into scrolls vs nx from items table.
    info = {r["item_id"]: dict(r) for r in con.execute(
        f"SELECT item_id, name, category, bucket, is_nx FROM items WHERE item_id IN ({q})", item_ids
    )}
    n_scrolls = n_nx = 0
    for iid in item_ids:
        it = info.get(iid) or {}
        if it.get("is_nx"):
            n_nx += 1
        else:
            n_scrolls += 1
    calls = sum(r["calls"] or 0 for r in done)
    cur = con.execute(
        """INSERT INTO historian_listing_passes(
              pass_no, source, started_at, finished_at, quota_day, rank_day,
              n_scrolls, n_nx, n_items, n_listings, n_new, n_disappeared, calls, pages,
              thinned, skip_reason, status)
           VALUES(0,'queued_oneoff',?,?,?,?,?,?,?,?,0,0,?,0,0,?,?)""",
        (started, finished, M.quota_day(started), rday, n_scrolls, n_nx, len(item_ids),
         len(listings), calls, f"imported from requests {PASS0_LO}-{PASS0_HI}", "ok"),
    )
    pass_id = cur.lastrowid
    seen_keys = []
    for L in listings:
        key = (
            L["world"], L["shop_id"], L["item_id"], L["variant"] or "",
            L["unit_price"], L["per_bundle"], L["listed_at"] or 0,
        )
        con.execute(
            """INSERT OR IGNORE INTO historian_listing_snapshots(
                  pass_id, pass_seen_at, item_id, name, shop_id, seq, variant,
                  unit_price, per_bundle, listed_at, price, bundles, quantity,
                  channel, room, owner, title, api_seen_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (pass_id, L["last_seen"], L["item_id"], L["name"], L["shop_id"], L["seq"], key[3],
             key[4], key[5], key[6], L["price"], L["bundles"], L["quantity"],
             L["channel"], L["room"], L["owner"], L["title"], L["seen_at"]),
        )
        _upsert_presence(con, pass_id, L["last_seen"], key)
        seen_keys.append(key)
    if log_fn:
        log_fn(
            f"historian snap pass_no=0 imported from requests {PASS0_LO}-{PASS0_HI}: "
            f"{len(item_ids)} items, {len(listings)} listings, {calls} calls, pass_id={pass_id}"
        )
    return {"status": "ok", "pass_no": 0, "pass_id": pass_id, "n_listings": len(listings),
            "calls": calls, "n_items": len(item_ids)}
