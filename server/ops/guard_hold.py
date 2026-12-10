"""Alert guard: which of Ryan's unsold ledger copies belong to an alert (spec: "Matching holdings to an alert").

Ledger rows are ledger.payload()["rows"] dicts. Ledger dates and times are Ryan's local time, CET (UTC+1) in winter.
"""
from __future__ import annotations
import calendar, re

from guard_price import matches
from ledger import SHOP_OWNER, norm_item  # noqa: F401  (SHOP_OWNER re-exported for guard.py)

CET = 3600
NOTE_RE = re.compile(r"(\d+)\s*(matk|att|slots?|luk|str|dex|int)\b", re.I)
KEYS = {"att": "watk", "matk": "matk", "slot": "slots", "slots": "slots", "luk": "luk", "str": "str", "dex": "dex", "int": "int"}
TIME_RE = re.compile(r"~\s*(\d{1,2}):(\d{2})")


def parse_note(note: str) -> dict:
    return {KEYS[k.lower()]: int(n) for n, k in NOTE_RE.findall(note or "")}


def _local(date: str, hh: int, mm: int) -> int:
    y, m, d = (int(x) for x in date[:10].split("-"))
    return calendar.timegm((y, m, d, hh, mm, 0)) - CET


def buy_time(date: str, note: str) -> int:
    m = TIME_RE.search(note or "")
    return _local(date, int(m.group(1)), int(m.group(2))) if m else _local(date, 12, 0)


def sale_time(sale_date):
    if not sale_date:
        return None
    s = str(sale_date).strip()
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[ T](\d{1,2}):(\d{2}))?", s)
    if not m:
        return None
    return _local(m.group(1), int(m.group(2) or 12), int(m.group(3) or 0))


def _belongs(row: dict, alert_id, name, rules) -> bool:
    if row.get("tag", "flip") != "flip":
        return False
    if row.get("alert_id") is not None:
        return row["alert_id"] == alert_id
    if name is None or norm_item(row.get("item")) != norm_item(name):
        return False
    note = parse_note(row.get("note"))
    known = {k: v for k, v in (rules or {}).items() if k in note}  # a rule the note doesn't mention: unplaceable, counts
    return matches(note, note.get("slots"), known)


def held_units(alert: dict, name, rows: list, shop_sales: list, now: int) -> int:
    rules = alert.get("rules")
    mine = [r for r in rows if _belongs(r, alert.get("id"), name, rules)]
    held = [r for r in mine if r.get("status") in ("held", "listed")]
    if not held:
        return 0
    since = min(buy_time(r["date"], r.get("note")) for r in held)
    unlogged = sum(s.get("qty") or 1 for s in shop_sales
                   if s["t"] > since and s.get("owner", SHOP_OWNER) == SHOP_OWNER and matches(s.get("stats") or {}, s.get("slots"), rules))
    logged = sum(r.get("qty") or 1 for r in mine if r.get("status") == "sold" and (sale_time(r.get("sale_date")) or 0) > since)
    sub = max(0, unlogged - logged)
    total = 0
    for r in sorted(held, key=lambda r: buy_time(r["date"], r.get("note"))):  # oldest copies are taken as the sold ones
        q = r.get("qty") or 1
        take = min(q, sub)
        sub -= take
        total += q - take
    return total


def held_at(rows: list, t: int, name: str, rules) -> int:
    """Replay: units of this item bought before t that had not sold by t."""
    n = 0
    for r in rows:
        if not _belongs({**r, "alert_id": None}, None, name, rules):   # replay matches by item name + note only
            continue
        if buy_time(r["date"], r.get("note")) >= t:
            continue
        st = sale_time(r.get("sale_date")) if r.get("status") == "sold" else None
        if st is not None and st <= t:
            continue
        n += r.get("qty") or 1
    return n
