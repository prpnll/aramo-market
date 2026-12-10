#!/usr/bin/env python3
"""Aramo / Windia Discord feeds. Posts only NEW items from team files.

Subcommands: trades | reports-daily | reports-sunday | progression | news
             seed [feed ...] | status

State lives in /workspace/maple/discord/state/ (dir 700, files 600).
First run of a feed auto-seeds its state with every existing item and posts
nothing. --dry-run never posts and never writes state. Webhook URLs are only
handled inside post.py and are never printed or logged here.
Source files owned by teammates are read-only.
"""
from __future__ import annotations

import argparse
import csv
import fcntl
import hashlib
import json
import os
import re
import sys
import time
import html
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import post  # noqa: E402  (sibling module; reuses embed defaults, redaction, 429 handling)
import secrets_loader  # noqa: E402

BERLIN = ZoneInfo("Europe/Berlin")
DEFAULT_ROOT = Path("/workspace/maple")
DEFAULT_STATE = HERE / "state"
FEEDS = ("trades", "reports-daily", "reports-sunday", "progression", "news")
CHANNEL = {"trades": "trades", "reports-daily": "reports", "reports-sunday": "reports",
           "progression": "progression", "news": "news"}
FEE = 0.03  # community-observed store fee, not official (float; card/ledger net uses sale_net())
FEE_NUM, FEE_DEN = 3, 100  # integer 3% — game floors the fee, not the residual (Ryan confirmed 2026-11-27)
NET_GAME = "game"        # gross - floor(gross * 3 / 100)
NET_LEGACY = "legacy"    # floor(gross * 0.97) = gross * 97 // 100; 1 meso lower when gross % 100 != 0
COLORS = {"buy": 3066993, "sell": 3447003, "daily": 5793266, "sunday": 10181046,
          "progression": 1752220, "news": 15158332}
BUY_STATUSES = {"HOLD", "OPEN", "LISTED", "SOLD"}   # rows that mean a purchase was recorded
DAILY_GLOBS = ["daily-brief*.md", "daily_brief*.md", "daily-report*.md", "return-report-20*.md",
               "return-brief*.md", "while-you-were-away*.md", "morning-brief*.md"]
PROGRESSION_FILES = ["progression/training.md", "progression/plans/*.md",
                     "progression/tools/*.md", "briefs/training-guide-aramo.md"]


# ---------------------------------------------------------------- helpers
def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def berlin(dt: datetime) -> str:
    d = dt.astimezone(BERLIN)
    return f"{d:%Y-%m-%d %H:%M} {d.tzname()}"


def clip(s: Any, n: int) -> str:
    s = str(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def mesos(n: int | float) -> str:
    return f"{int(round(n)):,} mesos"


def to_int(v: Any) -> int | None:
    try:
        return int(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def sha(*parts: Any) -> str:
    return hashlib.sha1("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:16]


def fld(name: str, value: Any, inline: bool = False) -> dict[str, Any]:
    v = clip(value, 1024).strip() or "—"
    return {"name": clip(name, 256), "value": v, "inline": inline}


class Ctx:
    def __init__(self, root: Path, state_dir: Path, settle_min: float, now: datetime | None = None):
        self.root, self.state_dir, self.settle_min = root, state_dir, settle_min
        self.now = now or now_utc()
        self.seeding = False
        self.news_settle_min = 2.0
        self.cash_wait_s = float(CASH_WAIT_S) if "CASH_WAIT_S" in globals() else 60.0
        self.notes: list[str] = []
        self.held_sales: list[dict[str, Any]] = []   # trades: SOLD rows held (no buy price yet)


# ---------------------------------------------------------------- state
def state_path(ctx: Ctx, feed: str) -> Path:
    return ctx.state_dir / f"{feed}.json"


def ensure_state_dir(ctx: Ctx) -> None:
    ctx.state_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(ctx.state_dir, 0o700)


def load_state(ctx: Ctx, feed: str) -> dict[str, Any] | None:
    p = state_path(ctx, feed)
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def save_state(ctx: Ctx, feed: str, st: dict[str, Any]) -> None:
    ensure_state_dir(ctx)
    p = state_path(ctx, feed)
    tmp = p.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=1, sort_keys=True)
    os.chmod(tmp, 0o600)
    os.replace(tmp, p)


class Lock:
    def __init__(self, ctx: Ctx, feed: str):
        ensure_state_dir(ctx)
        self.path = ctx.state_dir / f"{feed}.lock"

    def __enter__(self):
        self.fh = open(self.path, "a")
        os.chmod(self.path, 0o600)
        try:
            fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print(f"another {self.path.stem} run holds the lock; exiting", file=sys.stderr)
            raise SystemExit(0)
        return self

    def __exit__(self, *a):
        fcntl.flock(self.fh, fcntl.LOCK_UN)
        self.fh.close()


# An item: {"key", "order", "embed", "extra_text": [str], "commit": fn(state)}
Item = dict[str, Any]


def mark(state: dict[str, Any], key: str, how: str) -> None:
    state.setdefault("seen", {})[key] = {"at": iso(now_utc()), "how": how}


# ---------------------------------------------------------------- sale card image (salecard/render.py)
# Pure local Python (Pillow); no model or bot usage. Icons come from salecard/icons (maplestory.io, name-verified;
# a mismatch renders a blank tile, never a guessed icon). Ryan approved 2026-12-01 07:20: "Go live on those".
SALECARD_DIR = HERE.parent / "salecard"
SALECARD_LOG = "salecard.log"


def _salecard_log(ctx: "Ctx", msg: str) -> None:
    try:
        ensure_state_dir(ctx)
        d = datetime.now(BERLIN)
        fd = os.open(ctx.state_dir / SALECARD_LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as fh:
            fh.write(f"{d:%Y-%m-%d %H:%M:%S} {d.tzname()} {post.redact(msg)}\n")
    except Exception:
        pass


def card_sale(it: "Item") -> dict[str, Any] | None:
    """The ledger sale behind a sale Item, with Net/Profit in the card's own formula (matches the embed text)."""
    s = it.get("sale")
    if not s or s.get("cost") is None:
        return None
    sale = dict(s)
    net = it.get("net")
    if net is not None:
        sale["net"] = int(net)
        sale["profit"] = int(net) - int(sale["cost"])
    return sale


def buy_fingerprint(buy: dict[str, Any] | None) -> str | None:
    """Fields drawn on a BOUGHT card (time comes from the stored card_when, not the ledger)."""
    if not buy or not buy.get("price"):
        return None
    return json.dumps({"name": buy["name"], "qty": int(buy["qty"]), "price": int(buy["price"]),
                       "variant": clean_variant(buy.get("variant") or ""), "cash": buy.get("cash")},
                      sort_keys=True, separators=(",", ":"))


def render_buy_card_for(ctx: "Ctx", it: "Item", when: Any, dry_run: bool = False,
                        out_name: str | None = None) -> Path | None:
    """Draw salecard.png for a buy Item (image-only BOUGHT card, Ryan 2026-12-01 08:03 "purchases too").
    Returns None on any error, so the caller posts the old text embed instead (never blocks a buy post)."""
    b = it.get("buy")
    if not b:
        return None
    try:
        if str(SALECARD_DIR) not in sys.path:
            sys.path.insert(0, str(SALECARD_DIR))
        from render import render_buy_card  # noqa: E402
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", out_name or str(it.get("key") or b.get("idx")))
        out_dir = Path("/tmp/salecards-dryrun") if dry_run else ctx.state_dir / "salecards"
        out_dir.mkdir(parents=True, exist_ok=True)
        return Path(render_buy_card(dict(b, when=when), out_dir / f"{safe}.png"))
    except Exception as exc:
        msg = f"buy card render failed for {it.get('key')} ({b.get('name')}): {type(exc).__name__}: {exc}"
        print(f"[trades] {msg}; posting the plain embed", file=sys.stderr)
        if not dry_run:
            _salecard_log(ctx, msg)
        return None


def record_buy_card(entry: dict[str, Any], it: "Item", when: str) -> None:
    b = it.get("buy") or {}
    entry["buy_idx"] = b.get("idx")
    entry["card_when"] = when
    fp = buy_fingerprint(b)
    if fp:
        entry["fingerprint"] = fp


def refresh_posted_buy_cards(ctx: "Ctx", st: dict[str, Any], items: list["Item"], dry_run: bool,
                             max_edits: int = 10) -> int:
    """Keep already-posted BOUGHT cards stable.

    A buy card shows the original buy (qty, unit price, Cash after) as first posted.
    Selling or splitting that row, or any later sale logging, must never PATCH the
    Discord message and must never overwrite the stored fingerprint (the snapshot
    taken at post time). If the buy row's key changes because a split reduced qty,
    claim the new key in state so a second BOUGHT card is never posted, but leave
    the message and the original snapshot alone.

    Corrections are an explicit restore/fix, not this auto-refresh.
    `max_edits` is unused (kept so callers stay unchanged). Returns 1 when state
    changed (a new key was claimed)."""
    del max_edits
    seen = st.setdefault("seen", {})
    by_idx = {i["buy"]["idx"]: i for i in items if i.get("buy")}
    changed = 0
    for key, e in list(seen.items()):
        if not key.startswith("buy2:") or not isinstance(e, dict) or not e.get("message_id"):
            continue
        if e.get("how") == "deleted" or e.get("deleted_at"):
            continue
        if e.get("buy_idx") is None:
            continue
        cand = by_idx.get(e["buy_idx"])
        if cand is None:
            continue
        new_key = cand["key"]
        if new_key == key or new_key in seen:
            continue
        try:
            snap = json.loads(e["fingerprint"]) if e.get("fingerprint") else {}
        except (TypeError, ValueError):
            snap = {}
        if snap.get("name") and snap["name"] != cand["buy"]["name"]:
            continue
        mid, name = str(e["message_id"]), cand["buy"]["name"]
        if dry_run:
            print(f"[trades] would claim buy key {new_key} for already-posted card {mid} "
                  f"({name}); Discord message and original fingerprint left unchanged")
            continue
        # Keep message_id, card_when, and the original fingerprint (qty/price/cash as posted).
        seen[new_key] = dict(e, how="key-migrated")
        changed = 1
        _salecard_log(ctx, f"claimed new buy key {new_key} for posted card {mid} ({name}); "
                      f"message not edited (original buy snapshot kept)")
    return changed


def render_sale_card(ctx: "Ctx", it: "Item", dry_run: bool = False) -> Path | None:
    """Draw salecard.png for a sale Item. Returns the PNG path, or None (cost unknown, or render error).
    Never raises: a failed render only means the plain embed posts as before (error logged)."""
    sale = card_sale(it)
    if sale is None:
        return None
    try:
        if str(SALECARD_DIR) not in sys.path:
            sys.path.insert(0, str(SALECARD_DIR))
        from render import render_card  # noqa: E402
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(it.get("key") or sale.get("idx")))
        out_dir = Path("/tmp/salecards-dryrun") if dry_run else ctx.state_dir / "salecards"
        out_dir.mkdir(parents=True, exist_ok=True)
        # Cash-after layout: Ryan approved 2026-12-01 ~16:00 ("go, keep it"). Cash after is the Flip Scout's
        # BANKROLL figure for this sale (ledger cash as-is); the box is omitted when no row matches.
        return Path(render_card(sale, out_dir / f"{safe}.png", show_cash=True))
    except Exception as exc:
        msg = f"render failed for {it.get('key')} ({sale.get('name')}): {type(exc).__name__}: {exc}"
        print(f"[trades] sale card {msg}; posting the plain embed", file=sys.stderr)
        if not dry_run:
            _salecard_log(ctx, msg)
        return None


# ---------------------------------------------------------------- trades
def ledger_file(root: Path) -> Path:
    """Return the ledger path. LEDGER_PATH (if set) wins; otherwise <root>/ledger.csv.

    The ledger is always opened read-only; this module never writes it.
    """
    raw = (os.environ.get("LEDGER_PATH") or "").strip()
    return Path(raw) if raw else root / "ledger.csv"


def ledger_rows(root: Path) -> list[dict[str, str]]:
    p = ledger_file(root)
    with p.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# ---- trades: embeds (2026-11-26 21:40 restyle; see FORMATS.md §2-3 and LEDGER-SPEC.md) -------------
BLUE, GREEN, RED, GREY = 0x3498DB, 0x2ECC71, 0xE74C3C, 0x95A5A6
NIGHT_CUTOVER_H = 18         # trading night = Berlin date of (time - 18:00); a night runs 18:00 to 18:00 Berlin (Ryan via Chief, 2026-11-27 01:27 CET)
COUNT_OWN_PULLS = True       # include cost-0 NX own-pull sales in "Tonight" (Chief, 2026-11-26 21:28)
CASH_WAIT_S = 60             # wait up to this long for the Flip Scout's BANKROLL row before posting without it
ICON_URLS = ("https://mesos.watch/art/icons/{id}.png",)  # embed thumbnail only; we never fetch or HEAD these
VARIANT_MAX = 40


def sale_net(gross: int, formula: str = NET_GAME) -> int:
    """Store proceeds after the 3% fee, integer math only. gross = unit price * qty.

    Game (and the ledger since 01:29 CET 2026-11-27): net = gross - floor(gross * 3 / 100).
    Legacy (cards posted before this change, already reconciled to Ryan's cash): floor(gross * 0.97).
    They differ by 1 meso whenever gross is not a multiple of 100; the game figure is the higher one.
    Footer 'Tonight' totals always use the game formula so they match the ledger. A card's own
    Net/Profit fields use `formula` so a re-render cannot rewrite a pre-fix reconciled card.
    """
    g = int(gross)
    if formula == NET_LEGACY:
        return g * (FEE_DEN - FEE_NUM) // FEE_DEN
    return g - (g * FEE_NUM // FEE_DEN)


def net_formula_for(state: dict[str, Any] | None, key: str) -> str:
    """New unsaved sales use the game formula. Already-seen keys keep the formula recorded on
    the state entry; an older entry with no flag keeps the legacy net (do not retroactively
    re-render pre-fix cards). Entries may be flipped to game only by an explicit state write."""
    e = ((state or {}).get("seen") or {}).get(key) or {}
    f = e.get("net_formula")
    if f in (NET_GAME, NET_LEGACY):
        return f
    if key in ((state or {}).get("seen") or {}):
        return NET_LEGACY
    return NET_GAME


def signed(n: int) -> str:
    return f"{'+' if n > 0 else '-' if n < 0 else '+'}{abs(int(n)):,}"


def night_of(dt: datetime) -> str:
    return (dt.astimezone(BERLIN) - timedelta(hours=NIGHT_CUTOVER_H)).strftime("%Y-%m-%d")


def hhmm(dt: datetime) -> str:
    d = dt.astimezone(BERLIN)
    return f"{d:%H:%M} {d.tzname()}"


def parse_sale_ts(sale_date: str, row_date: str, ctx: "Ctx") -> datetime:
    """Sale time (Europe/Berlin) from the ledger 'sale date' cell, e.g. '2026-11-26 21:15' or
    '2026-11-26 03:00 CET'. Falls back to the row date (12:00) or, for today's row, to now."""
    s = re.sub(r"\s*(CET|CEST)\s*$", "", (sale_date or "").strip(), flags=re.I)
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            d = datetime.strptime(s, fmt)
            if fmt == "%Y-%m-%d":
                d = d.replace(hour=12)
            return d.replace(tzinfo=BERLIN)
        except ValueError:
            pass
    try:
        d = datetime.strptime((row_date or "").strip()[:10], "%Y-%m-%d").replace(tzinfo=BERLIN)
        if d.date() == ctx.now.astimezone(BERLIN).date():
            return ctx.now
        return d.replace(hour=12)
    except ValueError:
        return ctx.now


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def bank_item_pat(name: str) -> str:
    """Regex for an item name in a BANKROLL note: case-insensitive, flexible spaces and apostrophes."""
    s = re.sub(r"\s+", " ", name.strip())
    parts = []
    for ch in s:
        if ch in ("'", "’"):
            parts.append(r"['’]")
        elif ch.isspace():
            parts.append(r"\s+")
        else:
            parts.append(re.escape(ch))
    return "".join(parts)


def bank_prefix_re(kind: str, name: str, price: int) -> re.Pattern[str]:
    """BANKROLL notes must START with the LEDGER-SPEC prefix, so a later reconcile that merely mentions
    'sold <price>' cannot match. Sales: 'cash <N> after <item> sold <price>'.
    Buys: 'cash <N> after <item> <price> buy' (optional second/third/fourth before the name, as used in the ledger)."""
    item = bank_item_pat(name)
    n, p = r"[\d,]+", re.escape(str(price))
    if kind == "sale":
        return re.compile(rf"^cash\s+{n}\s+after\s+{item}\s+sold\s+{p}\b", re.I)
    return re.compile(rf"^cash\s+{n}\s+after\s+(?:(?:the\s+)?(?:first|second|third|fourth)\s+)?{item}\s+{p}\s+buy\b", re.I)


def assign_bank_cash(rows: list[dict[str, str]], kind: str,
                     events: list[tuple[int, str, int]]) -> dict[int, int]:
    """Map each trade-row index to Cash after. First matching BANKROLL *after* that row in file order;
    each BANKROLL row is used for at most one event of this kind."""
    used: set[int] = set()
    out: dict[int, int] = {}
    for idx, name, price in sorted(events, key=lambda e: e[0]):
        pat = bank_prefix_re(kind, name, price)
        for i, r in enumerate(rows):
            if i <= idx or i in used or (r.get("item") or "").strip().upper() != "BANKROLL":
                continue
            note = (r.get("variant") or "").strip()
            cash = to_int(r.get("sold price"))
            if cash is None or not pat.match(note):
                continue
            used.add(i)
            out[idx] = cash
            break
    return out


def icon_ids(ctx: "Ctx", name: str) -> list[int]:
    try:
        import sqlite3
        con = sqlite3.connect(f"file:{ctx.root / 'market.db'}?mode=ro", uri=True, timeout=5)
        try:
            rows = con.execute("select item_id from items where lower(name)=lower(?)", (name,)).fetchall()
        finally:
            con.close()
    except Exception:
        return []
    ids = sorted({int(r[0]) for r in rows})
    return ids if len(ids) == 1 else []     # ambiguous names get no icon rather than a wrong one


def icon_url(ctx: "Ctx", name: str, write: bool = True) -> str | None:
    """Thumbnail URL for an item name. Cache-only: never fetch or HEAD mesos.watch.

    Prefer a url already in state/item_icons.json. If there isn't one, look up a unique
    item_id in market.db (read-only) and return https://mesos.watch/art/icons/{id}.png
    without requesting it — Discord loads the image, we do not. Ambiguous or unknown
    names get no thumbnail. `write` is kept for call-site compatibility; this function
    no longer writes the cache (there is no new network fact to record).
    """
    p = ctx.state_dir / "item_icons.json"
    try:
        cache = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except Exception:
        cache = {}
    key = name.strip().lower()
    c = cache.get(key) or {}
    if c.get("url"):
        return c.get("url")
    ids = icon_ids(ctx, name)
    if ids:
        return ICON_URLS[0].format(id=ids[0])
    return None


_OPS_NOTE = re.compile(r"^(shop live|pulled from shop|listed\b|realized-loss|shop setup|resa)", re.I)


def clean_variant(variant: str) -> str:
    """Ledger 'variant' cells also carry Flip Scout shop notes ('; shop live 03:35 Nov 28', '; pulled from shop ...').
    Those are not part of the item, so they never go on a card. Keeps the item description segments only."""
    segs = [x.strip() for x in (variant or "").split(";")]
    return "; ".join(x for x in segs if x and not _OPS_NOTE.match(x))


def buy_embed(name: str, variant: str, qty: int, buy: int, cash: int | None, tonight: int, when: datetime) -> dict[str, Any]:
    variant = clean_variant(variant)
    fields = [fld("Price", mesos(buy), True)]
    if qty > 1:
        fields.append(fld("Qty", f"×{qty}  ({mesos(buy * qty)})", True))
    if cash is not None:
        fields.append(fld("Cash after", mesos(cash), True))
    emb: dict[str, Any] = {"title": clip(f"🛒 BOUGHT · {name}", 256), "color": BLUE, "fields": fields,
                           "timestamp": iso(when),
                           "footer": {"text": f"Aramo · Windia · {hhmm(when)} · Tonight: {signed(tonight)} mesos realized"}}
    if variant and len(variant) <= VARIANT_MAX:
        emb["description"] = f"*{variant}*"
    return emb


def sale_embed(name: str, variant: str, qty: int, sold: int, cost: int, cash: int | None,
               tonight: int, when: datetime, own_pull: bool = False,
               formula: str = NET_GAME) -> dict[str, Any]:
    variant = clean_variant(variant)
    gross = sold * qty
    net = sale_net(gross, formula)
    desc = []
    # A sale card always has a real cost (Ryan 2026-12-01 03:43: "Cost should not be unknown"). Sales without a
    # matched buy row are HELD (chief/unmatched_sales.jsonl) and never reach this function. cost 0 = own pull.
    if cost is None:
        raise ValueError(f"sale_embed: {name} has no cost; hold the card instead of posting it")
    profit = net - cost
    color = GREEN if profit > 0 else RED if profit < 0 else GREY
    pct = f" ({profit / cost * 100:+.1f}%)" if cost > 0 else ""
    icon = "🟢" if profit > 0 else "🔴" if profit < 0 else "⚪"
    # Field order (Ryan 2026-12-05 15:45): Cost, Listed at, Net, Profit, Cash after. Shop price is
    # "Listed at"; the old "Price" / "Net after 3%" labels are gone. Buy alerts still use "Price".
    fields = [
        fld("Cost", mesos(cost) if cost else "0 mesos (own pull)", True),
        fld("Listed at", mesos(sold) if qty == 1 else f"{mesos(sold)} ×{qty}", True),
        fld("Net", mesos(net), True),
        fld("Profit", f"{icon} {signed(profit)} mesos{pct}", True),
    ]
    if own_pull and not COUNT_OWN_PULLS:
        desc.append("Own pull, not counted in Tonight's total.")
    if cash is not None:
        fields.append(fld("Cash after", mesos(cash), True))
    if variant and len(variant) <= VARIANT_MAX:
        desc.insert(0, f"*{variant}*")
    emb: dict[str, Any] = {"title": clip(f"💰 SOLD · {name}", 256), "color": color, "fields": fields,
                           "timestamp": iso(when),
                           "footer": {"text": f"Aramo · Windia · {hhmm(when)} · Tonight: {signed(tonight)} mesos realized"}}
    if desc:
        emb["description"] = "\n".join(desc)
    return emb


def ledger_sales(ctx: Ctx, rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Every SOLD ledger row with a sold price: time, cost and profit, sorted by (sale time, ledger order).
    Shared with scan_sales.py so both sides match ledger rows the same way."""
    sales: list[dict[str, Any]] = []
    for idx, r in enumerate(rows):
        name = (r.get("item") or "").strip()
        status = (r.get("status") or "").strip().upper()
        sold = to_int(r.get("sold price")) or 0
        if not name or name.upper() == "BANKROLL" or status != "SOLD" or sold <= 0:
            continue
        qty = to_int(r.get("qty")) or 1
        buy_raw = (r.get("buy price") or "").strip()
        buy = to_int(buy_raw)
        cost = None if buy is None else buy * qty
        when = parse_sale_ts(r.get("sale date") or "", r.get("date") or "", ctx)
        when_known = bool(re.match(r"\d{4}-\d{2}-\d{2}\s+\d{1,2}:\d{2}", (r.get("sale date") or "").strip()))
        # Profit / Tonight always use the game formula (matches Flip Scout / in-game cash).
        net = sale_net(sold * qty, NET_GAME)
        own = cost == 0
        profit = None if cost is None else net - cost
        counts = profit is not None and (COUNT_OWN_PULLS or not own)
        sales.append({"idx": idx, "name": name, "qty": qty, "sold": sold, "cost": cost, "when": when,
                      "profit": profit, "net": net, "counts": counts, "own": own, "night": night_of(when),
                      "when_known": when_known, "variant": (r.get("variant") or "").strip()})
    sales.sort(key=lambda s: (s["when"], s["idx"]))
    return sales


def collect_trades(ctx: Ctx, state: dict[str, Any]) -> list[Item]:
    items: list[Item] = []
    occ: dict[str, int] = {}
    rows = ledger_rows(ctx.root)
    # Pass 1: sales with time, cost and profit, so "Tonight" can be a running total in sale order.
    sales = ledger_sales(ctx, rows)

    def tonight_through(s: dict[str, Any] | None) -> int:
        if s is None:
            night = night_of(ctx.now)
            return sum(x["profit"] for x in sales if x["counts"] and x["night"] == night)
        return sum(x["profit"] for x in sales if x["counts"] and x["night"] == s["night"]
                   and (x["when"], x["idx"]) <= (s["when"], s["idx"]))
    by_idx = {s["idx"]: s for s in sales}
    # Sale key occurrence = rank among identical sales (item + qty + sold price) in SALE-TIME order (ties: ledger
    # order), not file order. `sales` is already sorted by (sale time, ledger idx). A later sale of an identical item
    # therefore always gets the next, new number, even if the Flip Scout marks an earlier-positioned buy row SOLD.
    # (2026-11-27 DM-13; for every sale in the ledger today file order and sale-time order give the same keys.)
    sale_occ: dict[str, int] = {}
    sale_n: dict[int, tuple[str, int]] = {}
    for s in sorted(sales, key=lambda x: (not x["when_known"], x["when"], x["idx"])):  # undated SOLD rows rank last (newest)
        b = "sale2:" + sha(s["name"], s["qty"], s["sold"])
        sale_occ[b] = sale_occ.get(b, 0) + 1
        sale_n[s["idx"]] = (b, sale_occ[b])
    sale_cash = assign_bank_cash(rows, "sale", [(s["idx"], s["name"], s["sold"]) for s in sales])
    buy_events: list[tuple[int, str, int]] = []
    for i, r in enumerate(rows):
        nm = (r.get("item") or "").strip()
        st = (r.get("status") or "").strip().upper()
        bp = to_int(r.get("buy price"))
        if nm and nm.upper() != "BANKROLL" and st in BUY_STATUSES and bp is not None and bp > 0:
            buy_events.append((i, nm, bp))
    buy_cash = assign_bank_cash(rows, "buy", buy_events)

    for idx, r in enumerate(rows):
        name = (r.get("item") or "").strip()
        status = (r.get("status") or "").strip().upper()
        if not name or name.upper() == "BANKROLL" or status not in BUY_STATUSES:
            continue
        variant = (r.get("variant") or "").strip()
        qty = to_int(r.get("qty")) or 1
        buy_raw = (r.get("buy price") or "").strip()
        buy = to_int(buy_raw)
        sold = to_int(r.get("sold price")) or 0
        # Keys deliberately exclude date, status and variant, so HOLD -> SOLD edits never re-post a buy.
        # Cost-0 / empty buy price (own pulls, "own pull, cost 0") must NEVER produce a 🛒 BOUGHT card.
        # When the same row later turns SOLD with a sold price, it still gets exactly one 💰 SOLD post.
        if buy is not None and buy > 0 and not re.search(r"remainder of L\d+", variant, flags=re.I):
            # Buy key = item + qty + buy price + occurrence among identical rows (ledger order).
            # The old key (incl. variant + alert id) stays a legacy alias for state written before 20:15.
            # Split remainders are not a new purchase; the original buy card already covered those units.
            base = "buy2:" + sha(name, qty, buy)
            n = occ[base] = occ.get(base, 0) + 1
            lbase = "buy:" + sha(name, variant, qty, buy, (r.get("alert id") or "").strip())
            ln = occ[lbase] = occ.get(lbase, 0) + 1
            cash = buy_cash.get(idx)
            emb = buy_embed(name, variant, qty, buy, cash, tonight_through(None), ctx.now)
            items.append({"key": f"{base}#{n}", "legacy_keys": [f"{lbase}#{ln}"], "order": idx, "embed": emb,
                          "thumb_for": name, "wait_cash": cash is None,
                          "buy": {"idx": idx, "name": name, "qty": qty, "price": buy, "variant": variant,
                                  "cash": cash}})
        if status == "SOLD" and sold > 0:
            s = by_idx[idx]
            # Sale key = item + qty + sold price + occurrence (ledger order). Notes, variant, dates, cost,
            # list price and buy-row edits never change it. Old plain sell key kept as a legacy alias.
            base, n = sale_n[idx]
            obase = "sell:" + sha(name, variant, qty, buy, sold)
            on = occ[obase] = occ.get(obase, 0) + 1
            cash = sale_cash.get(idx)
            key = f"{base}#{n}"
            formula = net_formula_for(state, key)
            if s["cost"] is None:
                # Never post 'cost unknown': hold the card until the buy price lands in the ledger.
                ctx.notes.append(f"HELD: sale of {name} at {sold:,} has no buy price in the ledger; card held until it does")
                ctx.held_sales.append({"key": key, "item": name, "variant": clean_variant(variant), "qty": qty,
                                       "sale_price": sold, "sale_time_berlin": berlin(s["when"]), "listing_id": None,
                                       "reason": f"ledger line {idx + 2} is SOLD with an empty buy price"})
                continue
            emb = sale_embed(name, variant, qty, sold, s["cost"], cash, tonight_through(s), s["when"], s["own"],
                             formula=formula)
            items.append({"key": key, "legacy_keys": [f"{obase}#{on}"], "order": idx + 0.5, "embed": emb,
                          "thumb_for": name, "wait_cash": cash is None, "sale_idx": idx, "sale": dict(s, cash=cash),
                          "net": sale_net(sold * qty, formula), "net_formula": formula})
    return items


# ---------------------------------------------------------------- news
# Sources (all official, all public, no auth):
#   1. Nexon CMS JSON  https://g.nexonstatic.com/maplestory/cms/v1/news  (primary, near real time)
#   2. Steam news RSS  https://store.steampowered.com/feeds/news/app/216150/ (fallback, strict MSCW filter)
#   3. News Analyst    /workspace/maple/news/timeline.json (read-only; adds market analysis, may lag)
NEXON_INDEX = "https://g.nexonstatic.com/maplestory/cms/v1/news"
NEXON_DETAIL = "https://g.nexonstatic.com/maplestory/cms/v1/news/{id}"
NEXON_MEDIA = "https://g.nexonstatic.com"
NEXON_ARTICLE = "https://www.nexon.com/maplestory/news/{cat}/{id}/{slug}"
STEAM_RSS = "https://store.steampowered.com/feeds/news/app/216150/"
NEWS_CUTOFF = "2026-10-01"          # MSCW Founder's Access prep; nothing older is ever considered
NEWS_MAX_AGE_H = 24 * 7             # an unseen direct item older than this is never posted (no backfill)
STEAM_GRACE_MIN = 15                # Steam-only items wait this long for the Nexon CMS to list them first
OTHER_WORLDS = ("zenith",)          # other MSCW worlds; an item naming one of these but not Windia is skipped
GMS_MARKERS = ("v.272", "quanah", "classic world will not be affected", "classic world is not affected")
UA = "Mozilla/5.0 (compatible; AramoNewsFeed/1.0; +discord-feeds)"


def http_get(url: str, timeout: int = 15, tries: int = 2) -> str:
    last: Exception | None = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as exc:  # network/HTTP errors: retry once, then give up for this run
            last = exc
            time.sleep(1.5)
    raise RuntimeError(f"{type(last).__name__}: {last}")


def norm_title(t: str) -> str:
    """Lower-case title without [Completed]/[Update ..] tags, punctuation and extra spaces."""
    t = re.sub(r"\[[^\]]*\]", " ", t or "")
    t = re.sub(r"[^a-z0-9]+", " ", html.unescape(t).lower())
    return t.strip()


def is_done(title: str) -> bool:
    return bool(re.match(r"\s*\[completed\]", title or "", re.I))


def slugify(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(t or "").lower()).strip("-")


def plain(h: str) -> str:
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h or "", flags=re.S | re.I)
    h = re.sub(r"</(p|div|li|h\d|tr)>|<br\s*/?>", "\n", h, flags=re.I)
    h = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return "\n".join(re.sub(r"[ \t\u00a0]+", " ", l).strip() for l in h.splitlines() if l.strip())


def nkeys(title: str) -> list[str]:
    return ["news:t:" + sha(norm_title(title))] if norm_title(title) else []


def world_ok(title: str, summary: str) -> bool:
    low = f"{title} {summary}".lower()
    if any(w in low for w in OTHER_WORLDS) and "windia" not in low and "all worlds" not in low:
        return False
    return True


def mscw_nexon(x: dict[str, Any]) -> bool:
    low = f"{x.get('name','')} {x.get('summary') or ''}".lower()
    if any(m in low for m in GMS_MARKERS) and x.get("isMSCW") is not True:
        return False
    return bool(x.get("isMSCW") is True or "classic world" in low)


def analyst_embed(e: dict[str, Any]) -> dict[str, Any]:
    try:
        pub = datetime.fromisoformat(e["published_at"])
    except Exception:
        pub = None
    aff = [f"{a.get('name','?')} ({a.get('direction','?')})" for a in (e.get("affected_items") or [])[:6]]
    more = len(e.get("affected_items") or []) - 6
    if more > 0:
        aff.append(f"+{more} more")
    impl, ends = e.get("implemented_at"), e.get("ends_at")
    fields = [fld("Published", berlin(pub) if pub else e.get("published_at", "—"), True)]
    if impl or ends:
        fields.append(fld("Implemented / ends",
                          " / ".join(x for x in [
                              ("live " + berlin(datetime.fromisoformat(impl))) if impl else "",
                              ("ends " + berlin(datetime.fromisoformat(ends))) if ends else ""] if x), True))
    if aff:
        fields.append(fld("Affected items", "; ".join(aff)))
    fields.append(fld("Confidence", e.get("confidence", "—"), True))
    src = e.get("source_url") or ""
    if e.get("gcmaple_url"):
        src += f"\n{e['gcmaple_url']}"
    fields.append(fld("Source", src or "—"))
    emb: dict[str, Any] = {
        "title": clip(f"{e.get('category','notice')}: {e.get('title','(untitled)')}", 256),
        "description": clip(e.get("summary", ""), 1500), "color": COLORS["news"], "fields": fields}
    if e.get("source_url"):
        emb["url"] = e["source_url"]
    if pub:
        emb["timestamp"] = pub.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return emb


def direct_embed(x: dict[str, Any], done_followup: bool = False) -> dict[str, Any]:
    title, cat, nid = x["name"].strip(), x.get("category") or "general", x["id"]
    pub = datetime.fromisoformat(x["liveDate"].replace("Z", "+00:00"))
    url = NEXON_ARTICLE.format(cat=cat, id=nid, slug=slugify(title))
    desc = plain(x.get("summary") or "")
    if len(desc) < 40:   # maintenance posts often have a one-line summary; add the start of the article
        try:
            body = plain(json.loads(http_get(NEXON_DETAIL.format(id=nid), 10, 1)).get("body") or "")
            desc = clip((desc + "\n" + body).strip(), 700)
        except Exception:
            pass
    head = f"{cat}: {title}"
    if done_followup:
        head = f"{cat}: update — {title}"
    fields = [fld("Published", berlin(pub), True), fld("Category", cat, True),
              fld("World", "Global MSCW — applies to Windia", True),
              fld("Source", f"{url}\nNexon official news (posted directly; market analysis follows in the team's news timeline)")]
    emb: dict[str, Any] = {"title": clip(head, 256), "url": url, "description": clip(desc, 1500),
                           "color": COLORS["news"], "fields": fields,
                           "timestamp": pub.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if x.get("imageThumbnail"):
        emb["thumbnail"] = {"url": NEXON_MEDIA + x["imageThumbnail"]}
    return emb


def collect_news(ctx: Ctx, state: dict[str, Any]) -> list[Item]:
    seen = state.get("seen", {})
    seeding = ctx.seeding
    items: list[Item] = []
    claimed: set[str] = set()      # in-run dedupe on id and normalized title

    def dup(key_id: str | None, title: str) -> bool:
        ks = ([key_id] if key_id else []) + nkeys(title)
        return any(k in claimed for k in ks)

    def claim(key_id: str | None, title: str) -> None:
        claimed.update(([key_id] if key_id else []) + nkeys(title))

    # --- 3. analyst timeline first (richest embed wins when both know an id)
    tl_path = ctx.root / "news/timeline.json"
    try:
        timeline = json.loads(tl_path.read_text(encoding="utf-8"))
    except Exception as exc:
        timeline = []
        ctx.notes.append(f"news: timeline.json unreadable ({exc}); direct sources only")
    for e in timeline:
        nid = str(e.get("id", "")).strip()
        if not nid:
            continue
        title = e.get("title", "")
        key = f"news:{nid}"
        if not seeding and any(k in seen for k in nkeys(title)) and key not in seen:
            continue   # already posted/seen from another source under the same title
        if dup(key, title):
            continue
        claim(key, title)
        try:
            pub = datetime.fromisoformat(e["published_at"])
        except Exception:
            pub = None
        also = nkeys(title) + ([f"news:{nid}:done"] if is_done(title) else [])
        items.append({"key": key, "also_keys": also, "order": pub.timestamp() if pub else 0, "embed": analyst_embed(e)})

    # --- 1. Nexon CMS (primary, direct)
    now = ctx.now
    direct_ok = True
    try:
        index = json.loads(http_get(NEXON_INDEX))
    except Exception as exc:
        index, direct_ok = [], False
        ctx.notes.append(f"news: Nexon CMS unreachable this run ({exc}); steam + timeline only")
    nexon_titles: set[str] = set()
    for x in index:
        try:
            if x.get("liveDate", "") < NEWS_CUTOFF or not mscw_nexon(x):
                continue
            nid, title = str(x["id"]), (x.get("name") or "").strip()
            live = datetime.fromisoformat(x["liveDate"].replace("Z", "+00:00"))
        except Exception:
            continue
        nexon_titles.add(norm_title(title))
        if not world_ok(title, x.get("summary") or ""):
            continue
        key, done_key = f"news:{nid}", f"news:{nid}:done"
        if live > now:
            continue   # scheduled for later
        if not seeding and (now - live).total_seconds() < ctx.news_settle_min * 60:
            continue   # settle window: let a brand-new article finish being edited
        done = is_done(title)
        if key in seen or any(k in seen for k in nkeys(title)):
            # already known. Follow up once when a maintenance we announced is now [Completed].
            if (not seeding and done and done_key not in seen and seen.get(key, {}).get("how") == "posted"
                    and not dup(done_key, "")):
                claim(done_key, "")
                items.append({"key": done_key, "also_keys": [], "order": live.timestamp(),
                              "embed": direct_embed(x, done_followup=True)})
            continue
        if dup(key, title):
            continue   # the timeline already supplies this id/title in this run
        if not seeding and (now - live).total_seconds() > NEWS_MAX_AGE_H * 3600:
            continue
        claim(key, title)
        items.append({"key": key, "also_keys": nkeys(title) + ([done_key] if done else []),
                      "order": live.timestamp(), "embed": direct_embed(x) if not seeding else {"title": title}})

    # --- 2. Steam RSS (fallback; strict MSCW filter; only if Nexon has no matching title yet)
    try:
        root = ET.fromstring(http_get(STEAM_RSS))
        for it in root.findall(".//item"):
            title = (it.findtext("title") or "").strip()
            desc = plain(it.findtext("description") or "")
            link = (it.findtext("link") or "").strip()
            low = f"{title} {desc}".lower()
            if "classic world" not in low or any(m in low for m in GMS_MARKERS) or not world_ok(title, desc):
                continue
            try:
                pub = datetime.strptime(it.findtext("pubDate") or "", "%a, %d %b %Y %H:%M:%S %z")
            except Exception:
                continue
            if pub.strftime("%Y-%m-%d") < NEWS_CUTOFF:
                continue
            key = "news:steam:" + sha(link or title)
            if key in seen or dup(key, title) or (not seeding and any(k in seen for k in nkeys(title))):
                continue
            if norm_title(title) in nexon_titles and not seeding:
                continue   # Nexon lists it: handled above
            if not seeding and (now - pub).total_seconds() < STEAM_GRACE_MIN * 60 and direct_ok:
                continue
            if not seeding and (now - pub).total_seconds() > NEWS_MAX_AGE_H * 3600:
                continue
            claim(key, title)
            emb = {"title": clip(f"news: {title}", 256), "url": link, "description": clip(desc, 1200),
                   "color": COLORS["news"], "timestamp": pub.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "fields": [fld("Published", berlin(pub), True), fld("World", "Global MSCW — applies to Windia", True),
                              fld("Source", f"{link}\nSteam news (official, posted directly)")]}
            items.append({"key": key, "also_keys": nkeys(title), "order": pub.timestamp(), "embed": emb})
    except Exception as exc:
        ctx.notes.append(f"news: Steam RSS unreachable this run ({exc})")
    return items


# ---------------------------------------------------------------- file helpers
def settled(ctx: Ctx, p: Path) -> bool:
    return ctx.seeding or (time.time() - p.stat().st_mtime) >= ctx.settle_min * 60


def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def md_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return fallback


def date_from_name(name: str) -> str | None:
    m = re.search(r"(20\d\d-\d\d-\d\d)", name)
    return m.group(1) if m else None


# ---------------------------------------------------------------- reports-daily
def collect_daily(ctx: Ctx, state: dict[str, Any]) -> list[Item]:
    items: list[Item] = []
    seen_paths: set[Path] = set()
    for g in DAILY_GLOBS:
        for p in sorted((ctx.root / "briefs").glob(g)):
            if p in seen_paths or not p.is_file():
                continue
            seen_paths.add(p)
            if not settled(ctx, p):
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            mt = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)
            day = date_from_name(p.name) or f"{mt.astimezone(BERLIN):%Y-%m-%d}"
            body = text.strip()
            first = re.split(r"\n\s*\n", body, maxsplit=1)
            summary = clip(re.sub(r"^#+\s*", "", body)[:1800], 1800)
            rel = p.relative_to(ctx.root)
            chunks = post.chunk_text(body)
            extra = chunks[:3] if len(body) > 1500 else []
            if len(chunks) > 3:
                extra[-1] = clip(extra[-1], 1850) + f"\n[truncated, full text: {rel}]"
            emb = {"title": f"Daily report — {day}", "color": COLORS["daily"],
                   "description": clip(summary, 1500),
                   "fields": [fld("Source file", str(rel), True), fld("Updated", berlin(mt), True),
                              fld("Length", f"{len(body):,} chars; full text follows" if extra else "—", True)]}
            items.append({"key": f"daily:{rel}:{file_sha(p)}", "order": mt.timestamp(), "embed": emb,
                          "extra_text": extra})
    return items


# ---------------------------------------------------------------- reports-sunday
def iso_week(dt: datetime) -> tuple[int, int, datetime]:
    d = dt.astimezone(BERLIN)
    y, w, _ = d.isocalendar()
    monday = (d - timedelta(days=d.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    return y, w, monday


def read_text(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def collect_sunday(ctx: Ctx, state: dict[str, Any]) -> list[Item]:
    d = ctx.now.astimezone(BERLIN)
    y, w, monday = iso_week(ctx.now)
    key = f"week:{y}-W{w:02d}"
    if ctx.seeding:
        return []  # nothing existing to backfill; the current week is posted live on Sunday
    due = d.weekday() == 6 and d.hour >= ctx.sunday_hour
    if not due and not ctx.force:
        ctx.notes.append(f"scorecard not due (Berlin {d:%A %H:%M}; posts Sunday >= {ctx.sunday_hour}:00); use --force to override")
        return []
    sunday = monday + timedelta(days=6)
    rows = ledger_rows(ctx.root)
    wk_start, wk_end = monday.date().isoformat(), sunday.date().isoformat()
    sells = buys = 0
    gross = net = cost = 0.0
    holds = []
    for r in rows:
        name = (r.get("item") or "").strip()
        st = (r.get("status") or "").strip().upper()
        if not name or name.upper() == "BANKROLL":
            continue
        # SOLD rows group by sale date (YYYY-MM-DD prefix) when present; else row date.
        sale_date = (r.get("sale date") or "").strip()
        date = (sale_date[:10] if sale_date else (r.get("date") or "").strip())
        qty = to_int(r.get("qty")) or 1
        buy = to_int(r.get("buy price")) or 0
        sold = to_int(r.get("sold price")) or 0
        if st in {"HOLD", "OPEN", "LISTED"}:
            holds.append(f"{name} ({qty}x, bought {mesos(buy)})")
        if date and wk_start <= date <= wk_end:
            if buy > 0 and st in BUY_STATUSES:
                buys += 1
            if st == "SOLD" and sold > 0:
                sells += 1
                g = sold * qty
                gross += g
                net += sale_net(g, NET_GAME)
                cost += buy * qty
    pl = net - cost
    bank_rows = [r for r in rows if (r.get("item") or "").strip().upper() == "BANKROLL"]
    bank_ledger = ""
    if bank_rows:
        b = bank_rows[-1]
        bank_ledger = f"{mesos(to_int(b.get('sold price')) or 0)} (ledger row dated {b.get('date')})"
    bank_policy = ""
    try:
        pol = json.loads(read_text(ctx.root / "alerts/policy.json"))
        bank_policy = mesos(pol["bankroll_mesos"])
    except Exception:
        pass
    hist = read_text(ctx.root / "historian/REPORT.md")
    hist_title = md_title(hist, "Market Historian report")
    gen = re.search(r"^Generated:\s*(.+)$", hist, re.M)
    flip = read_text(ctx.root / "flip-scout/latest.md")
    fgen = re.search(r"\*\*Generated:\*\*\s*(.+)", flip)
    fflags = re.search(r"\*\*Active flags:\*\*\s*(.+)", flip)
    fcalls = re.search(r"## Ranked BUY Calls \((\d+)\)", flip)
    labels = {}
    try:
        labels = json.loads(read_text(ctx.root / "alerts/labels.json"))
    except Exception:
        pass
    upcoming_raw = []
    try:
        for e in json.loads(read_text(ctx.root / "news/timeline.json")):
            if e.get("ends_at"):
                endt = datetime.fromisoformat(e["ends_at"])
                if endt > ctx.now:
                    upcoming_raw.append((endt, f"{clip(e.get('title',''), 90)} (ends {berlin(endt)})"))
    except Exception:
        pass
    upcoming = [s for _, s in sorted(upcoming_raw)]
    # The ledger's last BANKROLL row is the bankroll (Ryan ruling 2026-11-26 22:14; policy.json goes stale).
    if bank_ledger:
        bank_field = bank_ledger
    elif bank_policy:
        bank_field = f"{bank_policy} (alerts/policy.json; no ledger BANKROLL row)"
    else:
        bank_field = "—"
    fields = [
        fld("Week", f"{wk_start} to {wk_end} (ISO {y}-W{w:02d}, Europe/Berlin)", True),
        fld("Sells / buys this week", f"{sells} sells / {buys} buys (sells by sale date when set, else row date)", True),
        fld("Week P/L (estimate)", f"gross {mesos(gross)}; net after 3% fee {mesos(net)}; "
            f"minus cost {mesos(cost)} = ~{mesos(pl)}"),
        fld("Bankroll", bank_field),
        fld("Open holds", "; ".join(holds)[:1000] if holds else "none"),
        fld("Alerts", labels.get("live_summary", "—")),
        fld("Flip Scout", f"scan generated {fgen.group(1).strip() if fgen else '—'}; ranked BUY calls "
            f"{fcalls.group(1) if fcalls else '—'}; active flags {fflags.group(1).strip() if fflags else '—'}"),
        fld("Historian", f"{hist_title} — generated {gen.group(1).split(' (')[0].split('. ')[0].strip() if gen else '—'}"),
        fld("Upcoming (news timeline)", "\n".join(upcoming[:3]) if upcoming else "no dated events in news/timeline.json"),
        fld("Basis", "Auto-built from ledger.csv (SOLD rows use `sale date` when set, otherwise `date`), "
            "alerts/policy.json, flip-scout/latest.md, historian/REPORT.md, news/timeline.json. Estimates, not audited."),
    ]
    emb = {"title": f"Sunday scorecard — week of {wk_start}", "color": COLORS["sunday"],
           "description": clip(f"Week {w} wrap-up for Aramo on Windia. P/L is estimated from confirmed ledger rows.", 400),
           "fields": fields}
    return [{"key": key, "order": 0, "embed": emb}]


# ---------------------------------------------------------------- progression
LEVEL_RE = [("character/aramo.md", re.compile(r"^-\s*Level:\s*(\d+)", re.M)),
            ("progression/README.md", re.compile(r"\*\*Level:\*\*\s*\*\*(\d+)\*\*")),
            ("progression/training.md", re.compile(r"current level:\*\*\s*\*\*(\d+)\*\*", re.I))]


def current_level(root: Path) -> tuple[int | None, str]:
    for rel, rx in LEVEL_RE:
        m = rx.search(read_text(root / rel))
        if m:
            return int(m.group(1)), rel
    return None, ""


def line_hashes(text: str) -> list[str]:
    return sorted({sha(l.strip()) for l in text.splitlines() if l.strip()})



_TITLE_TS = re.compile(
    r"(?:\s*[—–-]\s*|\s+)\(?20\d{2}-\d{2}-\d{2}"
    r"(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?"
    r"(?:\s*(?:Europe/\w+|CET|CEST|UTC(?:[+-]\d{1,2})?))?\)?\s*$",
    re.I,
)
_MD_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
_CODE_SPAN = re.compile(r"`([^`]*)`")
_PAGE_URL = re.compile(r"https://cursor\.com/canvas/[A-Za-z0-9_./-]+")
_ABS_PATH = re.compile(r"/(?:workspace|home|Users)/[^\s,;:]+")
_REL_PATH = re.compile(r"\b(?:knowledge|progression|character|briefs|discord)/[^\s,;:]+")
_MD_EMPH = re.compile(r"[*_~]{1,3}")


def clean_plan_title(text: str, fallback: str) -> str:
    title = md_title(text, fallback)
    title = _TITLE_TS.sub("", title).strip(" —–-")
    title = _CODE_SPAN.sub(r"\1", title)
    title = _MD_EMPH.sub("", title)
    return title.strip() or fallback


def plan_page_url(text: str) -> str | None:
    m = re.search(r"(?i)page:\s*\[[^\]]*\]\((https://cursor\.com/canvas/[^)\s]+)\)", text)
    if m:
        return m.group(1).rstrip(".,")
    m = _PAGE_URL.search(text)
    return m.group(0).rstrip(".,") if m else None


def _strip_md_and_paths(s: str) -> str:
    s = _MD_LINK.sub(r"\1", s)

    def _code(m: re.Match[str]) -> str:
        inner = m.group(1)
        if "/" in inner or inner.endswith(".md"):
            return ""
        return inner

    s = _CODE_SPAN.sub(_code, s)
    s = _ABS_PATH.sub("", s)
    s = _REL_PATH.sub("", s)
    s = _MD_EMPH.sub("", s)
    s = re.sub(r"\s+([.,;:])", r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip(" \t-—–")


def _is_meta_line(line: str) -> bool:
    s = line.strip()
    if not s or s.startswith("#"):
        return True
    return bool(re.match(r"(?i)^(page|source of truth)\s*:", s))


def plan_summary(text: str) -> str:
    """First useful paragraph as 1-3 plain-English sentences. No markdown or paths."""
    para: list[str] = []
    started = False
    for line in text.splitlines():
        if _is_meta_line(line):
            if started:
                break
            continue
        if not line.strip():
            if started:
                break
            continue
        started = True
        para.append(line.strip())
    blob = re.sub(r"\s{2,}", " ", _strip_md_and_paths(" ".join(para))).strip()
    if not blob:
        return ""
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", blob) if p.strip()]
    return " ".join(parts[:3]).strip()


def plan_kind_label(rel: str, kind: str) -> str:
    if kind == "updated":
        return "Training update"
    if rel.startswith("progression/plans/"):
        return "New plan"
    if rel.startswith("progression/tools/"):
        return "New tool"
    return "New guide"


def progression_file_embed(text: str, rel: str, kind: str, fallback_name: str) -> dict[str, Any]:
    title = clean_plan_title(text, fallback_name)
    summary = plan_summary(text)
    url = plan_page_url(text)
    desc = summary
    if url:
        link = f"[{title}]({url})"
        desc = f"{desc}\n\n{link}".strip() if desc else link
    emb: dict[str, Any] = {
        "title": clip(f"{plan_kind_label(rel, kind)}: {title}", 256),
        "color": COLORS["progression"],
    }
    if desc:
        emb["description"] = clip(desc, 4096)
    if url:
        emb["url"] = url
    return emb


def collect_progression(ctx: Ctx, state: dict[str, Any]) -> list[Item]:
    items: list[Item] = []
    lvl, src = current_level(ctx.root)
    max_seen = max([int(k.split(":")[1]) for k in state.get("seen", {}) if k.startswith("level:")] or [0])
    if lvl is not None and (ctx.seeding or lvl > max_seen):
        emb = {"title": f"Progression: level-up — Aramo reached Lv. {lvl}", "color": COLORS["progression"],
               "fields": [fld("Character", "Aramo", True), fld("World", "Windia", True),
                          fld("Level", f"{max_seen or '?'} → {lvl}" if max_seen else str(lvl), True),
                          fld("Signal", f"`Level` field in {src} changed", False)]}
        items.append({"key": f"level:{lvl}", "order": lvl, "embed": emb})
    paths: list[Path] = []
    for g in PROGRESSION_FILES:
        paths += sorted(ctx.root.glob(g))
    for p in paths:
        if not p.is_file() or not settled(ctx, p):
            continue
        rel = str(p.relative_to(ctx.root))
        text = read_text(p)
        h = file_sha(p)
        prev_lines = state.get("lines", {}).get(rel)
        mt = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)
        cur = line_hashes(text)

        def commit(st, rel=rel, cur=cur):
            st.setdefault("lines", {})[rel] = cur

        kind = "new file" if prev_lines is None else "updated"
        emb = progression_file_embed(text, rel, kind, p.name)
        items.append({"key": f"file:{rel}:{h}", "order": mt.timestamp(), "embed": emb, "commit": commit})
    return items


COLLECT: dict[str, Callable[[Ctx, dict[str, Any]], list[Item]]] = {
    "trades": collect_trades, "reports-daily": collect_daily, "reports-sunday": collect_sunday,
    "progression": collect_progression, "news": collect_news}



# ---------------------------------------------------------------- sale card fingerprints
# A posted sale's Discord card is stale when the ledger row later changes (cost fixed, price
# corrected, row merged). Each trades pass (and the watcher, which runs `feeds.py trades` under
# the same lock) compares a small fingerprint of qty/sold/cost/net/profit/name/variant from
# ledger_sales. On a mismatch the existing webhook message is re-rendered and PATCHed in place
# (never a new post). The first pass only backfills fingerprints; a card is edited only when
# it is actually stale. Cap 10 edits per pass; leftovers wait for the next run.
MAX_SALE_CARD_EDITS = 10


def sale_fingerprint(sale: dict[str, Any] | None) -> str | None:
    """Canonical fingerprint of the fields drawn on a sale card, from a ledger_sales() dict.
    None when cost is unknown: those sales are held (unmatched_sales.jsonl) and never posted."""
    if not sale or sale.get("cost") is None or sale.get("profit") is None:
        return None
    return json.dumps({"qty": int(sale["qty"]), "sold": int(sale["sold"]), "cost": int(sale["cost"]),
                       "net": int(sale["net"]), "profit": int(sale["profit"]), "name": sale["name"],
                       "variant": sale.get("variant") or "", "cash": sale.get("cash")},
                      sort_keys=True, separators=(",", ":"))


def record_sale_card(entry: dict[str, Any], it: Item) -> None:
    """Write fingerprint + sale_idx (and net fields) onto a trades.json seen entry."""
    if it.get("sale_idx") is not None:
        entry["sale_idx"] = it["sale_idx"]
    fp = sale_fingerprint(it.get("sale"))
    if fp:
        entry["fingerprint"] = fp
    if it.get("net") is not None:
        entry["net"] = it["net"]
    if it.get("net_formula"):
        entry["net_formula"] = it["net_formula"]


def _net_says_stale(entry: dict[str, Any], it: Item) -> bool:
    """First-run hint: a stored game-formula net that no longer matches means the card is stale.
    Legacy cards are skipped so a 1-meso game/legacy gap is not treated as a mass-edit."""
    stored = entry.get("net")
    if stored is None or entry.get("net_formula") != NET_GAME:
        return False
    cur = it.get("net")
    if cur is None:
        sale = it.get("sale") or {}
        cur = sale.get("net")
    try:
        return int(stored) != int(cur)
    except (TypeError, ValueError):
        return False


def plan_sale_card_updates(seen: dict[str, Any], items: list[Item],
                           max_edits: int = MAX_SALE_CARD_EDITS) -> dict[str, list]:
    """Decide backfills / in-place edits / deferred edits for already-posted sale cards."""
    by_key: dict[str, Item] = {}
    by_idx: dict[int, Item] = {}
    for it in items:
        if it.get("sale_idx") is None or not it.get("sale"):
            continue
        by_key[it["key"]] = it
        for k in it.get("legacy_keys") or []:
            by_key.setdefault(k, it)
        by_idx[it["sale_idx"]] = it
    backfills: list[dict[str, Any]] = []
    edits: list[dict[str, Any]] = []
    deferred: list[dict[str, Any]] = []
    skipped_unknown: list[dict[str, Any]] = []
    seen_mids: set[str] = set()
    for key, entry in list(seen.items()):
        if not isinstance(entry, dict):
            continue
        if not (key.startswith("sale2:") or key.startswith("sell:")):
            continue
        mid = entry.get("message_id")
        if not mid or entry.get("deleted_at"):
            continue
        mid = str(mid)
        if mid in seen_mids:
            continue
        seen_mids.add(mid)
        it = by_key.get(key)
        if it is None and entry.get("sale_idx") is not None:
            try:
                it = by_idx.get(int(entry["sale_idx"]))
            except (TypeError, ValueError):
                it = None
        if it is None:
            continue
        fp = sale_fingerprint(it.get("sale"))
        if fp is None:
            skipped_unknown.append({"key": key, "message_id": mid, "it": it, "entry": entry})
            continue
        job = {"key": key, "new_key": it["key"], "message_id": mid, "it": it,
               "entry": entry, "fp": fp, "old_fp": entry.get("fingerprint")}
        stale = job["old_fp"] is not None and job["old_fp"] != fp
        if job["old_fp"] is None and _net_says_stale(entry, it):
            stale = True
        needs_backfill = (job["old_fp"] is None or entry.get("sale_idx") != it["sale_idx"]
                          or job["new_key"] != job["key"])
        if stale:
            (edits if len(edits) < max_edits else deferred).append(job)
        elif needs_backfill:
            backfills.append(job)
    return {"backfills": backfills, "edits": edits, "deferred": deferred,
            "skipped_unknown": skipped_unknown}


def refresh_posted_sale_cards(ctx: Ctx, st: dict[str, Any], items: list[Item], dry_run: bool,
                              url: str = "", secrets: dict[str, Any] | None = None) -> dict[str, int]:
    """Backfill fingerprints and PATCH stale sale cards in place. Never posts a new message."""
    seen = st.setdefault("seen", {})
    plan = plan_sale_card_updates(seen, items)
    counts = {"backfilled": 0, "edited": 0, "deferred": len(plan["deferred"]),
              "skipped_unknown": len(plan["skipped_unknown"])}
    verb = "would " if dry_run else ""
    for job in plan["skipped_unknown"]:
        name = (job["it"].get("sale") or {}).get("name") or job["key"]
        msg = (f"held stale-check for {job['key']} ({name}): cost is now unknown; "
               f"card {job['message_id']} left unchanged (no 'cost unknown' rewrite)")
        print(f"[trades] {msg}")
        if not dry_run:
            _salecard_log(ctx, msg)
    # Keys that already have a posted message under a previous sale2/sell key (price/row change).
    # run_feed must not treat the new key as a new post.
    for job in plan["backfills"] + plan["edits"] + plan["deferred"]:
        if job["new_key"] != job["key"] and job["new_key"] not in seen:
            # Claim the new key now so a later post loop cannot duplicate the message.
            if not dry_run:
                seen[job["new_key"]] = dict(job["entry"])
                seen[job["new_key"]]["how"] = "key-migrated"
                job["entry"] = seen[job["new_key"]]
    for job in plan["backfills"]:
        name = (job["it"].get("sale") or {}).get("name") or job["key"]
        if dry_run:
            print(f"[trades] would backfill fingerprint for {job['key']} ({name})")
        else:
            record_sale_card(job["entry"], job["it"])
            if job["new_key"] != job["key"]:
                job["entry"]["how"] = "key-migrated"
            _salecard_log(ctx, f"backfill fingerprint for {job['key']} ({name})")
        counts["backfilled"] += 1
    if plan["edits"] and not dry_run and not url:
        secrets = secrets or secrets_loader.load_secrets()
        if not post.webhook_configured(secrets, "trades"):
            print("[trades] no webhook configured for #trades; stale sale cards not edited", file=sys.stderr)
            counts["deferred"] += len(plan["edits"])
            plan["edits"] = []
        else:
            url = post.webhook_url(secrets, "trades")
    for job in plan["edits"]:
        it = job["it"]
        name = (it.get("sale") or {}).get("name") or job["key"]
        mid = job["message_id"]
        note = (f"stale card {mid} for {job['key']} ({name}): fingerprint changed; "
                f"re-render and edit in place (no new post)")
        if dry_run:
            print(f"[trades] would {note}")
            counts["edited"] += 1
            continue
        it["card_path"] = render_sale_card(ctx, it, dry_run=False)
        if not it.get("card_path"):
            _salecard_log(ctx, f"render failed for stale card {mid} ({name}); left unchanged for next pass")
            counts["deferred"] += 1
            continue
        secrets = secrets or secrets_loader.load_secrets()
        payload = post.apply_channel_defaults(build_payload("trades", it), "trades", secrets)
        try:
            post.edit_webhook(url, mid, payload, dry_run=False, card_path=it["card_path"])
        except RuntimeError as exc:
            _salecard_log(ctx, f"in-place edit failed for {mid} ({name}): {post.redact(str(exc))[:200]}")
            print(f"[trades] in-place edit failed for {name}; card left unchanged", file=sys.stderr)
            counts["deferred"] += 1
            continue
        record_sale_card(job["entry"], it)
        job["entry"]["salecard"] = iso(now_utc())
        if job["new_key"] != job["key"]:
            job["entry"]["how"] = "key-migrated"
        _salecard_log(ctx, note)
        counts["edited"] += 1
        time.sleep(1.0)
    if plan["deferred"]:
        left = ", ".join((j["it"].get("sale") or {}).get("name") or j["key"] for j in plan["deferred"])
        msg = f"edit cap {MAX_SALE_CARD_EDITS} reached; {len(plan['deferred'])} stale card(s) left for next pass: {left}"
        print(f"[trades] {msg}")
        if not dry_run:
            _salecard_log(ctx, msg)
    if any(counts[k] for k in counts):
        print(f"[trades] sale cards: {verb}backfill {counts['backfilled']} fingerprint(s); "
              f"{verb}edit {counts['edited']} stale card(s)"
              + (f"; {counts['deferred']} deferred" if counts["deferred"] else ""))
    counts["changed"] = int(counts["backfilled"] + counts["edited"] > 0 or bool(plan["deferred"])
                            or any(j["new_key"] != j["key"] for j in plan["backfills"] + plan["edits"] + plan["deferred"]))
    return counts


# ---------------------------------------------------------------- engine
def empty_state(feed: str) -> dict[str, Any]:
    return {"feed": feed, "seeded_at": iso(now_utc()), "seen": {}}


def seed(ctx: Ctx, feed: str, quiet: bool = False) -> int:
    ctx.seeding = True
    st = empty_state(feed)
    items = COLLECT[feed](ctx, st)
    for it in items:
        mark(st, it["key"], "seed")
        for k in it.get("also_keys", []):
            mark(st, k, "seed")
        if it.get("commit"):
            it["commit"](st)
    save_state(ctx, feed, st)
    ctx.seeding = False
    if not quiet:
        print(f"seeded {feed}: {len(items)} existing item(s) recorded, nothing posted")
    return len(items)


def build_payload(feed: str, it: Item, text: str | None = None) -> dict[str, Any]:
    embeds = [it["embed"]] if text is None else []
    payloads = post.build_payloads(text, embeds)
    return payloads[0]


def run_feed(ctx: Ctx, feed: str, dry_run: bool, max_posts: int) -> int:
    channel = CHANNEL[feed]
    with Lock(ctx, feed):
        st = load_state(ctx, feed)
        if st is None:
            if dry_run:
                print(f"[{feed}] not seeded yet; a live run would auto-seed (nothing posted). "
                      f"Showing what is currently in the source: {len(COLLECT[feed](ctx, empty_state(feed)))} item(s) considered 'new' before seeding.")
                return 0
            seed(ctx, feed)
            print(f"[{feed}] first run: auto-seeded, nothing posted")
            return 0
        ctx.notes = []
        ctx.held_sales = []
        all_items = sorted(COLLECT[feed](ctx, st), key=lambda i: i["order"])
        new = all_items
        if feed == "trades":
            import unmatched_sales  # noqa: E402  (sibling module)
            if dry_run:
                print(f"[{feed}] would hold {len(ctx.held_sales)} sale card(s) with no buy price")
            else:
                unmatched_sales.sync("ledger", ctx.held_sales)
        seen = st.get("seen", {})
        if not dry_run:
            # An item already recorded under a legacy key also gets its current key (so later edits of the
            # fields the legacy key hashed can never turn it into a "new" item).
            adopted = False
            for i in new:
                if i["key"] not in seen:
                    for k in i.get("legacy_keys", []):
                        if k in seen:
                            mark(st, i["key"], "migrated:" + str(seen[k].get("how", "seen")))
                            adopted = True
                            break
            if adopted:
                save_state(ctx, feed, st)
                seen = st.get("seen", {})
        new = [i for i in new if i["key"] not in seen and not any(k in seen for k in i.get("legacy_keys", []))]
        if feed == "trades" and ctx.cash_wait_s > 0:
            # Give the Flip Scout up to CASH_WAIT_S to log the matching BANKROLL row ("Cash after").
            pend = st.setdefault("pending", {})
            nowt = time.time()
            keep, waiting = [], 0
            for i in new:
                if i.get("wait_cash"):
                    first = pend.get(i["key"])
                    if first is None:
                        if not dry_run:
                            pend[i["key"]] = first = nowt
                        else:
                            first = nowt - ctx.cash_wait_s
                    if nowt - first < ctx.cash_wait_s:
                        waiting += 1
                        continue
                keep.append(i)
            if waiting:
                print(f"[{feed}] deferred {waiting} item(s) up to {int(ctx.cash_wait_s)}s waiting for the BANKROLL row (Cash after)")
                if not dry_run:
                    save_state(ctx, feed, st)
            new = keep
        for n in ctx.notes:
            print(f"[{feed}] {n}")
        if feed == "trades":
            # Already-posted sale cards: backfill fingerprints and PATCH stale ones in place.
            # Must run even when there is nothing new to post (a cost fix is not a new sale).
            sc = refresh_posted_sale_cards(ctx, st, all_items, dry_run)
            if not dry_run and sc.get("changed"):
                save_state(ctx, feed, st)
            if refresh_posted_buy_cards(ctx, st, all_items, dry_run) and not dry_run:
                save_state(ctx, feed, st)
            # A sale whose key changed (price correction / row merge) was claimed in refresh;
            # do not post a second message for it.
            new = [i for i in new if i["key"] not in st.get("seen", {})
                   and not any(k in st.get("seen", {}) for k in i.get("legacy_keys", []))]
        if not new:
            print(f"[{feed}] no new items")
            return 0
        batch, rest = new[:max_posts], new[max_posts:]
        secrets = secrets_loader.load_secrets()
        if not dry_run and not post.webhook_configured(secrets, channel):
            print(f"[{feed}] no webhook configured for #{channel}; nothing posted", file=sys.stderr)
            return 1
        url = "" if dry_run else post.webhook_url(secrets, channel)
        posted = 0
        for it in batch:
            if feed == "trades" and it.get("sale_idx") is not None and not ctx.seeding:
                it["card_path"] = render_sale_card(ctx, it, dry_run)
            elif feed == "trades" and it.get("buy") and not ctx.seeding:
                it["card_when"] = it["embed"].get("timestamp") or iso(ctx.now)
                it["card_path"] = render_buy_card_for(ctx, it, it["card_when"], dry_run)
            if it.get("thumb_for") and not it.get("card_path"):
                tu = icon_url(ctx, it["thumb_for"], write=not dry_run) if not ctx.seeding else None
                if tu:
                    it["embed"]["thumbnail"] = {"url": tu}
            if feed == "trades" and it.get("sale_idx") is not None:
                # A scan-confirmed card (scan_sales.py) may already exist for this sale: edit it in place, never repost.
                import scan_sales  # noqa: E402  (sibling module; no-op unless a scan card was posted)
                mid = scan_sales.merge_into_scan_card(ctx, it, dry_run, url, secrets)
                if mid:
                    if not dry_run:
                        mark(st, it["key"], "merged-scan-card")
                        st["seen"][it["key"]]["message_id"] = mid
                        record_sale_card(st["seen"][it["key"]], it)
                        st.get("pending", {}).pop(it["key"], None)
                        save_state(ctx, feed, st)
                    posted += 1
                    continue
            sends = [build_payload(feed, it)] + [build_payload(feed, it, t) for t in it.get("extra_text", [])]
            sends = [post.apply_channel_defaults(p, channel, secrets) for p in sends]
            first_msg: dict[str, Any] | None = None
            try:
                for j, p in enumerate(sends, 1):
                    card = it.get("card_path") if j == 1 else None
                    try:
                        res = post.execute_webhook(url, p, dry_run, j, len(sends), card_path=card)
                    except SystemExit:
                        if not card:
                            raise
                        # The image upload failed: never block a sale post, send the plain embed instead.
                        _salecard_log(ctx, f"card upload failed for {it.get('key')}; posting plain embed")
                        print(f"[{feed}] card upload failed; posting the plain embed", file=sys.stderr)
                        it["card_path"] = None
                        res = post.execute_webhook(url, p, dry_run, j, len(sends))
                    if j == 1:
                        first_msg = res
                    if not dry_run:
                        time.sleep(1.0)
            except SystemExit:
                print(f"[{feed}] post failed for one item; state left unchanged for it; stopping run", file=sys.stderr)
                return 1
            if not dry_run:
                mark(st, it["key"], "posted")
                if first_msg and first_msg.get("id"):
                    st["seen"][it["key"]]["message_id"] = str(first_msg["id"])
                if it.get("sale_idx") is not None:
                    record_sale_card(st["seen"][it["key"]], it)
                elif it.get("buy") and it.get("card_path"):
                    record_buy_card(st["seen"][it["key"]], it, it["card_when"])
                elif it.get("net_formula") or it.get("net") is not None:
                    if it.get("net_formula"):
                        st["seen"][it["key"]]["net_formula"] = it["net_formula"]
                    if it.get("net") is not None:
                        st["seen"][it["key"]]["net"] = it["net"]
                st.get("pending", {}).pop(it["key"], None)
                for k in it.get("also_keys", []):
                    mark(st, k, "posted")
                if it.get("commit"):
                    it["commit"](st)
                save_state(ctx, feed, st)
            posted += 1
        if rest:
            note = f"{len(rest)} more {feed} item(s) queued; they will post on the next run."
            if dry_run:
                print(f"[{feed}] would add note: {note}")
            else:
                try:
                    post.execute_webhook(url, post.apply_channel_defaults(post.build_payloads(note, [])[0], channel, secrets), False, 1, 1)
                except SystemExit:
                    pass
        verb = "would post" if dry_run else "posted"
        print(f"[{feed}] {verb} {posted} item(s); {len(rest)} left for next run")
        return 0


def status(ctx: Ctx) -> None:
    secrets = secrets_loader.load_secrets()
    for f in FEEDS:
        st = load_state(ctx, f)
        cfg = "yes" if post.webhook_configured(secrets, CHANNEL[f]) else "no"
        if st is None:
            print(f"{f}: not seeded; webhook for #{CHANNEL[f]} configured: {cfg}")
        else:
            seen = st.get("seen", {})
            posted = sum(1 for v in seen.values() if v.get("how") == "posted")
            print(f"{f}: seeded {st.get('seeded_at')}; tracked {len(seen)}; posted since seed {posted}; "
                  f"webhook for #{CHANNEL[f]} configured: {cfg}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Post only NEW team items to Aramo Discord feeds.")
    ap.add_argument("command", choices=list(FEEDS) + ["seed", "status"])
    ap.add_argument("feeds", nargs="*", help="for 'seed': feed names (default all)")
    ap.add_argument("--dry-run", action="store_true", help="print payloads; never post, never write state")
    ap.add_argument("--max-posts", type=int, default=5, help="cap per run (default 5); rest carry to next run")
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="source root (default /workspace/maple)")
    ap.add_argument("--state-dir", default=str(DEFAULT_STATE))
    ap.add_argument("--settle-min", type=float, default=10.0,
                    help="ignore watched files modified in the last N minutes (default 10)")
    ap.add_argument("--news-settle-min", type=float, default=2.0,
                    help="news: wait N min after an article's publish time before posting it (default 2)")
    ap.add_argument("--cash-wait", type=float, default=None,
                    help="trades: seconds to wait for the BANKROLL row before posting without 'Cash after' (default 60; 0 = no wait)")
    ap.add_argument("--force", action="store_true", help="sunday: post even if not Sunday evening")
    ap.add_argument("--sunday-hour", type=int, default=18, help="sunday: earliest Berlin hour (default 18)")
    args = ap.parse_args(argv)
    ctx = Ctx(Path(args.root), Path(args.state_dir), args.settle_min)
    ctx.force, ctx.sunday_hour, ctx.notes = args.force, args.sunday_hour, []
    ctx.news_settle_min = args.news_settle_min
    if args.cash_wait is not None:
        ctx.cash_wait_s = args.cash_wait
    if args.command == "status":
        status(ctx)
        return 0
    if args.command == "seed":
        names = args.feeds or list(FEEDS)
        bad = [n for n in names if n not in FEEDS]
        if bad:
            ap.error(f"unknown feed(s): {bad}")
        if args.dry_run:
            for n in names:
                ctx.seeding = True
                print(f"[{n}] dry-run: would seed {len(COLLECT[n](ctx, empty_state(n)))} item(s), nothing posted")
            return 0
        for n in names:
            seed(ctx, n)
        return 0
    return run_feed(ctx, args.command, args.dry_run, args.max_posts)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        raise SystemExit(0)
