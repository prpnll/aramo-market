#!/usr/bin/env python3
"""Scan-confirmed sales of Ryan's shop -> 🤝・trades (same 💰 SOLD card as ledger sales).

Source (official API data only, read-only): market.db table `sales` (mesos.watch /v1/items/<id>/sales,
pulled by the Market Collector), rows WHERE world='windia' AND (shop_id IN SHOP_IDS OR owner = SELLER).
mesos.watch gives a new shop_id every time a shop is reopened (8 shop_ids for owner 'Aramo' so far), so the
seller name is matched too; otherwise a reopened shop would silently stop posting.
Nothing here infers a sale from a missing listing. live.js / the website are never used.

Dedup: state/scan_sales.json, keyed by sales.id (unique on world,item_id,sold_at,shop_id,unit_price,quantity,variant).
A scan sale that already has a matching ledger SOLD row (same item, qty, price; ledger sale time within
[sold_at - MATCH_BEFORE_H, sold_at + MATCH_AFTER_H]) is never posted: the ledger flow (feeds.py trades) owns it.
If a scan card was posted first and the ledger row lands later, feeds.py trades edits that card in place
(cost, profit, cash, Tonight) instead of posting a second one (see merge_into_scan_card).
Since 2026-12-01 03:43 (Ryan: "Cost should not be unknown") a new scan sale is never posted with unknown cost:
it is HELD (state "held"), handed to log_confirmed_sales.py via confirmed_sales.jsonl, and the card is posted by
feeds.py trades from the ledger row, with the real cost. Sales the logger cannot match are listed in
/workspace/maple/chief/unmatched_sales.jsonl until a buy row appears. Older grey cards still merge in place.

POSTING IS OFF until Ryan decides a `sales` row counts as "explicitly marked SOLD":
    SCAN_SALES_POST = False   ->  only logs "would post" lines to state/scan_sales.log
Flip to True (one line, below) to post. Rows logged while it was off are never posted later.

Runs under the same flock as feeds.py trades (state/trades.lock), so it cannot race the ledger flow.
Never prints or logs webhook URLs / tokens. Never writes ledger.csv or market.db.

Usage: scan_sales.py run [--dry-run] | seed | report [--since "YYYY-MM-DD HH:MM"] | status
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import feeds  # noqa: E402
import post  # noqa: E402
import secrets_loader  # noqa: E402

SCAN_SALES_POST = True    # <- the one-line flip. True = post (Ryan approved 2026-11-27 01:00 CET via Chief); False = log only

SHOP_IDS = {"3b84616b-7805-4566-b330-2eb5c67f4b00"}   # current shop opening (title "Pookie")
SELLER = "Aramo"          # mesos.watch `owner` = Ryan's seller name; covers reopened shops (new shop_id)
WORLD = "windia"
MAX_AGE_H = 12            # a row first seen with sold_at older than this is recorded, never posted
MATCH_BEFORE_H = 6        # ledger sale time may be up to 6 h before mesos.watch's sold_at (it lags ~25-65 min)
MATCH_AFTER_H = 2         # ... or up to 2 h after it
MAX_POSTS_PER_RUN = 5
TEST_MODE = False          # set by --test-enable-post; only a local fake webhook is accepted then
BERLIN = feeds.BERLIN
STATE_NAME = "scan_sales.json"
LOG_NAME = "scan_sales.log"
HANDOFF_NAME = "confirmed_sales.jsonl"


# ---------------------------------------------------------------- data
def db_path(ctx: feeds.Ctx) -> Path:
    raw = (os.environ.get("SCAN_SALES_DB") or "").strip()
    return Path(raw) if raw else ctx.root / "data" / "market.db"


def scan_rows(ctx: feeds.Ctx) -> list[dict[str, Any]]:
    con = sqlite3.connect(f"file:{db_path(ctx)}?mode=ro", uri=True, timeout=30)
    try:
        q = ("SELECT s.id, s.item_id, COALESCE(i.name, ''), s.sold_at, s.unit_price, s.quantity, s.quantity_raw, "
             "s.time_to_sell, s.shop_id, s.owner, s.variant, s.fetched_at FROM sales s "
             "LEFT JOIN items i ON i.item_id = s.item_id "
             f"WHERE s.world = ? AND (s.shop_id IN ({','.join('?' * len(SHOP_IDS))}) OR s.owner = ?) ORDER BY s.sold_at, s.id")
        out = []
        for r in con.execute(q, (WORLD, *sorted(SHOP_IDS), SELLER)):
            out.append({"id": int(r[0]), "item_id": r[1], "name": r[2] or f"item {r[1]}", "sold_at": int(r[3]),
                        "unit": int(r[4] or 0), "qty": int(r[5] or 1), "qty_raw": r[6], "tts": r[7],
                        "shop_id": r[8], "owner": r[9], "variant": r[10] or "", "fetched_at": r[11]})
        return out
    finally:
        con.close()


def bt(ts: int) -> datetime:
    return datetime.fromtimestamp(ts, timezone.utc).astimezone(BERLIN)


def reserved_claims(st: dict[str, Any] | None) -> dict[int, int]:
    """sales.id -> ledger idx for scans whose ledger row is already recorded as claimed (state status 'ledger' or
    'merged' with a ledger_idx). These claims are permanent: a later scan can never take such a row."""
    out: dict[int, int] = {}
    for k, v in ((st or {}).get("seen") or {}).items():
        if v.get("status") in ("ledger", "merged") and v.get("ledger_idx") is not None:
            out[int(k)] = int(v["ledger_idx"])
    return out


def assign(ledger: list[dict[str, Any]], scans: list[dict[str, Any]],
           reserved: dict[int, int] | None = None) -> dict[int, int]:
    """One-to-one map scan sales.id -> ledger row index (each ledger row at most once, each sales.id at most once).
    Same item (normalized name), qty and unit price; ledger sale time within [sold_at - MATCH_BEFORE_H,
    sold_at + MATCH_AFTER_H]. Claims recorded in state (`reserved`) are honoured first. Then scans are taken
    oldest first and each takes the closest-in-time ledger row that is still UNUSED, so a later sale of an identical
    item can never be matched to an earlier row that another sale already claimed.
    A ledger row with no parseable sale time (when_known False) is matched, as a last resort, to the oldest
    still-unmatched scan of the same item/qty/price (otherwise it would post a duplicate card).
    feeds.py and this module both call this with the FULL scan list, so they always agree."""
    ledger_by_idx = {ls["idx"]: ls for ls in ledger}
    out: dict[int, int] = {}
    used: set[int] = set()
    for sid, idx in (reserved or {}).items():
        if idx in ledger_by_idx and idx not in used:
            used.add(idx)
            out[sid] = idx
    ordered = sorted(scans, key=lambda x: (x["sold_at"], x["id"]))

    def same(ls: dict[str, Any], sc: dict[str, Any]) -> bool:
        return (feeds.norm(ls["name"]) == feeds.norm(sc["name"]) and ls["qty"] == sc["qty"] and ls["sold"] == sc["unit"])

    for sc in ordered:
        if sc["id"] in out:
            continue
        t = bt(sc["sold_at"])
        best = None
        for ls in ledger:
            if ls["idx"] in used or not ls.get("when_known", True) or not same(ls, sc):
                continue
            d = (ls["when"] - t).total_seconds()
            if -MATCH_BEFORE_H * 3600 <= d <= MATCH_AFTER_H * 3600:
                key = (abs(d), ls["idx"])
                if best is None or key < best[0]:
                    best = (key, ls["idx"])
        if best:
            used.add(best[1])
            out[sc["id"]] = best[1]
    for sc in ordered:
        if sc["id"] in out:
            continue
        for ls in ledger:
            if ls["idx"] not in used and not ls.get("when_known", True) and same(ls, sc):
                used.add(ls["idx"])
                out[sc["id"]] = ls["idx"]
                break
    return out


def tonight_at(ledger: list[dict[str, Any]], when: datetime) -> int:
    # Same cutover as feeds.py (NIGHT_CUTOVER_H / night_of): trading night = Berlin date of (time - 18 h).
    night = feeds.night_of(when)
    return sum(x["profit"] for x in ledger if x["counts"] and x["night"] == night and x["when"] <= when)


# ---------------------------------------------------------------- state / log
def state_file(ctx: feeds.Ctx) -> Path:
    return ctx.state_dir / STATE_NAME


def load(ctx: feeds.Ctx) -> dict[str, Any] | None:
    p = state_file(ctx)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def save(ctx: feeds.Ctx, st: dict[str, Any]) -> None:
    feeds.ensure_state_dir(ctx)
    p = state_file(ctx)
    tmp = p.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=1, sort_keys=True)
    os.replace(tmp, p)


def _append(ctx: feeds.Ctx, name: str, line: str) -> None:
    feeds.ensure_state_dir(ctx)
    fd = os.open(ctx.state_dir / name, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as fh:
        fh.write(line.rstrip("\n") + "\n")


def log(ctx: feeds.Ctx, msg: str, dry_run: bool = False) -> None:
    d = datetime.now(BERLIN)
    line = f"{d:%Y-%m-%d %H:%M:%S} {d.tzname()} {post.redact(msg)}"
    print(("[dry-run] " if dry_run else "") + line)
    if not dry_run:
        _append(ctx, LOG_NAME, line)


def describe(sc: dict[str, Any]) -> str:
    q = f" x{sc['qty']}" if sc["qty"] != 1 else ""
    return f"{sc['name']}{q} at {sc['unit']:,} (sold_at {feeds.berlin(bt(sc['sold_at']))}, sales.id {sc['id']})"


def entry(sc: dict[str, Any], status: str, **extra: Any) -> dict[str, Any]:
    e = {"status": status, "at": feeds.iso(feeds.now_utc()), "item": sc["name"], "item_id": sc["item_id"],
         "qty": sc["qty"], "unit_price": sc["unit"], "sold_at": sc["sold_at"], "shop_id": sc["shop_id"],
         "variant": sc["variant"]}
    e.update(extra)
    return e


# ---------------------------------------------------------------- discord (webhook, wait=true, 429-aware)
def discord(method: str, url: str, body: dict[str, Any], card_path: Path | str | None = None) -> dict[str, Any]:
    """Webhook request. With card_path (POST/PATCH), salecard.png is attached as multipart/form-data and
    shown as the first embed's image (post.attach_card)."""
    ctype = "application/json"
    if method == "GET":
        data = None
    elif card_path:
        data, ctype = post.attach_card(body, card_path)
    else:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    for attempt in range(1, 6):
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": ctype, "User-Agent": post.USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as exc:
            raw = exc.read() or b""
            if exc.code == 429 and attempt < 5:
                time.sleep(post._parse_retry_after(exc.headers, raw))
                continue
            if 500 <= exc.code <= 599 and attempt < 5:
                time.sleep(min(2 ** attempt, 16))
                continue
            err = RuntimeError(f"HTTP {exc.code}: {post.redact(raw.decode('utf-8', 'replace')[:300])}")
            err.code = exc.code  # type: ignore[attr-defined]
            raise err from None
        except urllib.error.URLError as exc:
            if attempt < 5:
                time.sleep(min(2 ** attempt, 16))
                continue
            raise RuntimeError(f"request failed: {post.redact(str(exc.reason))}") from None
    raise RuntimeError("request failed")


def payload(emb: dict[str, Any], secrets: dict[str, str]) -> dict[str, Any]:
    p = post.apply_channel_defaults(post.build_payloads(None, [emb])[0], "trades", secrets)
    p["allowed_mentions"] = {"parse": []}
    return p


# ---------------------------------------------------------------- run
def seed(ctx: feeds.Ctx, rows: list[dict[str, Any]], dry_run: bool) -> dict[str, Any]:
    st = {"seeded_at": feeds.iso(feeds.now_utc()), "seen": {str(r["id"]): entry(r, "seed") for r in rows}}
    log(ctx, f"seeded {len(rows)} existing scan sale(s) of {SELLER}; nothing posted", dry_run)
    if not dry_run:
        save(ctx, st)
    return st


def run(ctx: feeds.Ctx, dry_run: bool, post_enabled: bool) -> int:
    with feeds.Lock(ctx, "trades"):
        rows = scan_rows(ctx)
        st = load(ctx)
        if st is None:
            seed(ctx, rows, dry_run)
            return 0
        seen = st.setdefault("seen", {})
        new = [r for r in rows if str(r["id"]) not in seen]
        if not new:
            print("[scan-sales] no new scan sales")
            return 0
        ledger = feeds.ledger_sales(ctx, feeds.ledger_rows(ctx.root))
        amap = assign(ledger, rows, reserved_claims(st))
        now = time.time()
        rc = 0
        for sc in new:
            k = str(sc["id"])
            if now - sc["sold_at"] > MAX_AGE_H * 3600:
                seen[k] = entry(sc, "stale")
                log(ctx, f"skip (older than {MAX_AGE_H} h when first seen): {describe(sc)}", dry_run)
                continue
            if sc["id"] in amap:
                seen[k] = entry(sc, "ledger", ledger_idx=amap[sc["id"]])
                log(ctx, f"skip (ledger row {amap[sc['id']] + 2} already has this sale; the ledger card owns it): {describe(sc)}", dry_run)
                continue
            # No ledger row yet. Never post a 'cost unknown' card (Ryan 2026-12-01 03:43): HOLD it and hand the
            # sale to log_confirmed_sales.py, which closes the matching buy row. feeds.py trades then posts the
            # card once, with the real cost. Unmatched sales are listed in chief/unmatched_sales.jsonl.
            if not post_enabled:
                seen[k] = entry(sc, "disabled")
                log(ctx, f"would hold (SCAN_SALES_POST=False): {describe(sc)}", dry_run)
                continue
            if dry_run:
                log(ctx, f"would hold card + hand off to the ledger logger: {describe(sc)}", dry_run)
                continue
            seen[k] = entry(sc, "held")
            save(ctx, st)
            _append(ctx, HANDOFF_NAME, json.dumps({
                "event": "scan_sold", "item": sc["name"], "item_id": sc["item_id"], "qty": sc["qty"],
                "unit_price": sc["unit"], "sold_at_berlin": feeds.berlin(bt(sc["sold_at"])), "sold_at_unix": sc["sold_at"],
                "listing_id": sc["id"], "listing_id_kind": "market.db sales.id", "shop_id": sc["shop_id"],
                "variant": sc["variant"], "posted_message_id": "", "channel": "trades",
                "logged_at_berlin": feeds.berlin(feeds.now_utc())}, ensure_ascii=False))
            log(ctx, f"held scan sale (card posts from the ledger with real cost): {describe(sc)}")
        if not dry_run:
            save(ctx, st)
        return rc


# ---------------------------------------------------------------- called by feeds.py trades (holds trades.lock)
def merge_into_scan_card(ctx: feeds.Ctx, it: dict[str, Any], dry_run: bool, url: str,
                         secrets: dict[str, str]) -> str | None:
    """If a scan card was already posted for this ledger sale, edit it in place with the full ledger card and
    return its message id (feeds.py then marks the ledger key as posted). None = no scan card, post normally."""
    st = load(ctx)
    if not st:
        return None
    seen = st.get("seen", {})
    # Only still-grey scan cards (status "posted"). Already-merged / reconciled cards are never re-rendered
    # here, so a formula change cannot rewrite their Net/Profit.
    cand = {k: v for k, v in seen.items() if v.get("status") == "posted" and v.get("message_id")}
    if not cand:
        return None
    ledger = feeds.ledger_sales(ctx, feeds.ledger_rows(ctx.root))
    # FULL scan list + recorded claims: ledger rows already owned by other sales (earlier wands, etc.) are never
    # available to a pending card. (Before 2026-11-27 only the pending cards were passed, so they could grab an
    # earlier row that another sale had already used.)
    amap = assign(ledger, scan_rows(ctx), reserved_claims(st))
    hit = next((sid for sid, idx in amap.items() if idx == it["sale_idx"] and str(sid) in cand), None)
    if hit is None:
        return None
    e = seen[str(hit)]
    mid = e["message_id"]
    card = it.get("card_path")
    if dry_run:
        print(f"[trades] would edit scan card {mid} in place for {it['embed']['title']} (no new post)"
              + (" as image only (salecard.png, text embed removed)" if card else " with the text embed"))
        return mid
    body = {"embeds": [dict(it["embed"])], "allowed_mentions": {"parse": []}}
    msg_url = f"{url.split('?')[0]}/messages/{mid}"
    try:
        try:
            discord("PATCH", msg_url, body, card_path=card)
        except RuntimeError as exc:
            if not card or getattr(exc, "code", None) == 404:
                raise
            # Image upload failed: never block the merge, edit with the plain embed (as before) and log it.
            feeds._salecard_log(ctx, f"card attach failed on merge into {mid}: {post.redact(str(exc))[:200]}")
            discord("PATCH", msg_url, body)
    except RuntimeError as exc:
        if getattr(exc, "code", None) == 404:
            e["status"], e["merge_note"] = "card_missing", "message not found at ledger merge; ledger card posted"
            save(ctx, st)
            return None
        raise SystemExit(f"[trades] in-place edit of scan card failed: {exc}")
    e.update(status="merged", ledger_key=it["key"], ledger_idx=it["sale_idx"], merged_at=feeds.iso(feeds.now_utc()))
    save(ctx, st)
    _append(ctx, HANDOFF_NAME, json.dumps({"event": "ledger_matched", "listing_id": hit, "posted_message_id": mid,
                                           "ledger_key": it["key"], "logged_at_berlin": feeds.berlin(feeds.now_utc())}))
    log(ctx, f"ledger row landed for scan card {mid} (sales.id {hit}); edited in place with cost/profit/cash")
    try:
        retotal_later_cards(ctx, url, ledger, it["sale_idx"], secrets)
    except Exception as exc:  # never let a footer fix break the merge itself (the merge is already saved)
        log(ctx, f"footer re-total after merge failed (will not retry automatically): {post.redact(str(exc))[:200]}")
    return mid


def _clean_embed(e: dict[str, Any]) -> dict[str, Any]:
    """Embed as fetched from Discord -> embed fit to send back (drop read-only keys)."""
    out = {k: v for k, v in e.items() if k in ("title", "description", "color", "fields", "footer", "timestamp",
                                               "thumbnail", "url", "author", "image")}
    for k in ("thumbnail", "image"):
        if k in out:
            out[k] = {"url": out[k].get("url")}
    # A sale card image is a message attachment; keep pointing at it (the CDN URL Discord returns is signed and
    # expires). Attachments are kept on a JSON PATCH that omits the `attachments` field.
    img = (out.get("image") or {}).get("url") or ""
    if "/attachments/" in img and img.split("?")[0].endswith("/" + post.CARD_FILENAME):
        out["image"] = {"url": "attachment://" + post.CARD_FILENAME}
    if "footer" in out:
        out["footer"] = {"text": out["footer"].get("text", "")}
    return out


def retotal_later_cards(ctx: feeds.Ctx, url: str, ledger: list[dict[str, Any]], new_idx: int,
                        secrets: dict[str, str]) -> None:
    """A ledger sale that lands late sits earlier in the night than cards that are already posted, so their
    footer 'Tonight: +N' (running total) is now short by its profit. Edit those footers IN PLACE (PATCH only; never a
    repost or a delete). Only the footer text is changed — never Net, Profit, or Cash after (pre-fix cards keep
    the net/profit they were reconciled with). Only scan-tracked cards (state/scan_sales.json has their message id)
    are touched, only the ones later than the new sale in the same trading night, and only when the footer total
    actually differs. The running total comes from feeds.ledger_sales (game formula)."""
    import re
    st = load(ctx) or {}
    seen = st.get("seen", {})
    new_sale = next((x for x in ledger if x["idx"] == new_idx), None)
    if not new_sale:
        return
    amap = assign(ledger, scan_rows(ctx), reserved_claims(st))
    by_idx = {x["idx"]: x for x in ledger}
    for sid, e in sorted(seen.items(), key=lambda kv: kv[1].get("sold_at", 0)):
        mid = e.get("message_id")
        if not mid or e.get("status") not in ("merged", "posted"):
            continue
        li = amap.get(int(sid))
        if li is not None and li in by_idx:
            ls = by_idx[li]
            when, key = ls["when"], (ls["when"], ls["idx"])
            expect = sum(x["profit"] for x in ledger if x["counts"] and x["night"] == ls["night"]
                         and (x["when"], x["idx"]) <= key)
        else:
            when = bt(int(e["sold_at"]))
            key = None
            expect = tonight_at(ledger, when)
        if feeds.night_of(when) != new_sale["night"] or (when, 10**9 if key is None else key[1]) <= (new_sale["when"], new_idx):
            continue
        msg_url = f"{url.split('?')[0]}/messages/{mid}"
        try:
            cur = discord("GET", msg_url, {})
        except RuntimeError as exc:
            log(ctx, f"footer re-total: cannot read card {mid}: {exc}")
            continue
        embeds = [_clean_embed(x) for x in cur.get("embeds") or []]
        # Image-only sale cards (no embed) have no footer text to re-total, and the picture carries no Tonight
        # total, so they are skipped (never PATCHed, so text is never brought back). Only old text cards change.
        if not embeds or "footer" not in embeds[0]:
            continue
        old_text = embeds[0]["footer"]["text"]
        new_text, n = re.subn(r"Tonight: [+-][\d,]+", f"Tonight: {feeds.signed(expect)}", old_text)
        if not n or new_text == old_text:
            continue
        embeds[0]["footer"]["text"] = new_text
        discord("PATCH", msg_url, {"embeds": embeds, "allowed_mentions": {"parse": []}})
        log(ctx, f"footer re-total in place on card {mid} (sales.id {sid}): '{old_text.split('·')[-1].strip()}' -> '{new_text.split('·')[-1].strip()}'")


# ---------------------------------------------------------------- report
def report(ctx: feeds.Ctx, since: datetime) -> None:
    rows = [r for r in scan_rows(ctx) if bt(r["sold_at"]) >= since]
    ledger = feeds.ledger_sales(ctx, feeds.ledger_rows(ctx.root))
    amap = assign(ledger, scan_rows(ctx))
    tstate = feeds.load_state(ctx, "trades") or {"seen": {}}
    items = {i["sale_idx"]: i for i in feeds.collect_trades(ctx, tstate) if i.get("sale_idx") is not None}
    st = load(ctx) or {"seen": {}}
    for r in rows:
        idx = amap.get(r["id"])
        if idx is None:
            led = "no matching ledger SOLD row"
        else:
            ls = next(x for x in ledger if x["idx"] == idx)
            it = items.get(idx)
            how = (tstate["seen"].get(it["key"]) or {}).get("how") if it else None
            led = f"ledger row {idx + 2} (sale date {feeds.berlin(ls['when'])}); ledger card: {how or 'not posted'}"
        print(f"{describe(r)} | shop {r['shop_id'][:8]} | state: {(st['seen'].get(str(r['id'])) or {}).get('status', 'new')} | {led}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Scan-confirmed sales of Ryan's shop -> #trades")
    ap.add_argument("command", choices=["run", "seed", "report", "status"])
    ap.add_argument("--dry-run", action="store_true", help="print only; no Discord, no state, no handoff")
    ap.add_argument("--root", default=str(feeds.DEFAULT_ROOT))
    ap.add_argument("--state-dir", default=str(feeds.DEFAULT_STATE))
    ap.add_argument("--since", default="2026-11-26 06:00", help="report: Berlin time")
    ap.add_argument("--test-enable-post", action="store_true",
                    help="tests only: post even though SCAN_SALES_POST is False (refused with the live state dir)")
    a = ap.parse_args(argv)
    ctx = feeds.Ctx(Path(a.root), Path(a.state_dir), 10)
    enabled = SCAN_SALES_POST
    if a.test_enable_post:
        if Path(a.state_dir).resolve() == feeds.DEFAULT_STATE.resolve():
            ap.error("--test-enable-post is refused with the live state dir")
        enabled = True
        global TEST_MODE
        TEST_MODE = True
    if a.command == "run":
        return run(ctx, a.dry_run, enabled)
    if a.command == "seed":
        with feeds.Lock(ctx, "trades"):
            if load(ctx) is not None and not a.dry_run:
                print("already seeded; nothing changed")
                return 0
            seed(ctx, scan_rows(ctx), a.dry_run)
        return 0
    if a.command == "report":
        report(ctx, datetime.strptime(a.since, "%Y-%m-%d %H:%M").replace(tzinfo=BERLIN))
        return 0
    st = load(ctx)
    if st is None:
        print("scan-sales: not seeded")
    else:
        c: dict[str, int] = {}
        for v in st["seen"].values():
            c[v["status"]] = c.get(v["status"], 0) + 1
        print(f"scan-sales: seeded {st['seeded_at']}; posting {'ON' if SCAN_SALES_POST else 'OFF'}; {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
