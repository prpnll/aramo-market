"""Ryan's ledger on the server: /workspace/maple/ledger.csv (header: date,item,variant,qty,buy price,alert id,status,
suggested list price,sold price,sale date). Replaces the old box's ledger_lib.py / ledger_add.py, which were not handed over.

- payload(): the Ledger tab data, same shape the old tabs_sync.py sent (rows, summary, fee_pct, rows_total, shop).
- buy / sell / list_price / note / cash / set_status: write one change, append a BANKROLL row with the running cash after it, and record the
  ref in ledger_journal.jsonl so a retried entry is never written twice. Every write holds an exclusive lock on the ledger.
- Tags (flip / personal / own_pull / usd) live in ledger_tags.json by csv line; rows written here record their own tag.
Cash in BANKROLL rows is the ledger's running estimate; Ryan's confirmed cash lives on the site's Bank tab.
"""
from __future__ import annotations
import csv, fcntl, json, os, re, sqlite3, time
from contextlib import contextmanager
from pathlib import Path

MAPLE = Path(os.environ.get("MAPLE", "/workspace/maple"))
LEDGER = Path(os.environ.get("LEDGER_CSV", MAPLE / "ledger.csv"))
JOURNAL = LEDGER.with_name("ledger_journal.jsonl")
TAGS = LEDGER.with_name("ledger_tags.json")
STATUS_AT = LEDGER.with_name("ledger_status_at.json")   # line -> when Ryan last set its status by hand (beats older shop scans)
MARKET_DB = Path(os.environ.get("MARKET_DB", MAPLE / "data" / "market.db"))
HDR = ["date", "item", "variant", "qty", "buy price", "alert id", "status", "suggested list price", "sold price", "sale date"]
STATUS_MAP = {"SOLD": "sold", "LISTED": "listed", "OPEN": "held", "HOLD": "held", "CONSUMED": "consumed"}
SKIP_ITEMS = {"BANKROLL", "TRAINING FUND TRANSFER", "RECONCILIATION ADJUSTMENT"}
SHOP_OWNER = "Aramo"
FEE_PCT = 3


def to_int(v):
    try:
        return int(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def store_net(gross: int, fee_pct: int = FEE_PCT) -> int:
    return gross - (gross * fee_pct) // 100          # e.g. 279,999 -> 271,600 (fee rounded down, as the game does)


@contextmanager
def locked():
    with open(LEDGER.with_name(".ledger.lock"), "a") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        yield


def read() -> list[list[str]]:
    with open(LEDGER, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert [h.strip() for h in rows[0]] == HDR, "unexpected ledger header"
    return [r + [""] * (len(HDR) - len(r)) for r in rows]


def write(rows: list[list[str]]) -> None:
    tmp = LEDGER.with_suffix(".csv.tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    os.replace(tmp, LEDGER)


def tags() -> dict:
    try:
        return {int(k): v for k, v in json.loads(TAGS.read_text()).items()}
    except FileNotFoundError:
        return {}


def journal_has(ref: str) -> bool:
    if not ref or not JOURNAL.exists():
        return False
    return any(json.loads(x).get("ref") == ref for x in JOURNAL.read_text().splitlines() if f'"{ref}"' in x)


def latest_cash(rows) -> int | None:
    for r in reversed(rows[1:]):
        if r[1].strip().upper() == "BANKROLL" and to_int(r[8]) is not None:
            return to_int(r[8])
    return None


def _bankroll(rows, cash: int, text: str, day: str) -> None:
    rows.append([day, "BANKROLL", f"cash {cash} {text}", "", "", "", "", "", str(cash), ""])


def _journal(rec: dict) -> None:
    with open(JOURNAL, "a") as f:
        f.write(json.dumps({"ts": int(time.time()), **rec}, ensure_ascii=False) + "\n")


def _settag(line: int, tag: str) -> None:
    t = tags(); t[line] = tag
    TAGS.write_text(json.dumps({str(k): v for k, v in sorted(t.items())}))


def _now_berlin() -> str:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d %H:%M")


def _day(when: str | None) -> str:
    return (when or _now_berlin())[:10]


# ---------------------------------------------------------------- writes (each returns a short text for the site card)
def buy(item, price, qty, tag="flip", status="OPEN", variant="", list_price=None, alert_id=None, when=None, ref="") -> str:
    with locked():
        if journal_has(ref):
            return "already in ledger"
        rows = read()
        rows.append([_day(when), item, variant or "", str(qty), str(price), str(alert_id or ""), status, str(list_price or ""), "", ""])
        line = len(rows)
        cash = latest_cash(rows)
        if cash is not None:
            cash -= price * qty
            _bankroll(rows, cash, f"after buying {qty}x {item} at {price:,} (line {line}, {ref or 'server'})", _day(when))
        write(rows); _settag(line, tag)
        _journal({"ref": ref, "action": "buy", "line": line, "item": item, "price": price, "qty": qty, "tag": tag})
    return f"logged buy on ledger line {line}" + (f", cash → {cash:,}" if cash is not None else "")


def sell(line, item, price, qty, fee=FEE_PCT, when=None, ref="") -> str:
    with locked():
        if journal_has(ref):
            return "already in ledger"
        rows = read()
        if not (2 <= line <= len(rows)) or rows[line - 1][1].strip().lower() != item.strip().lower():
            raise ValueError(f"ledger line {line} is not {item!r}; pick the row again")
        r = rows[line - 1]
        have = to_int(r[3]) or 1
        if r[6].strip().upper() in ("SOLD", "CONSUMED"):
            raise ValueError(f"ledger line {line} is already {r[6].strip()}")
        if qty > have:
            raise ValueError(f"line {line} holds {have}, not {qty}")
        if qty < have:                                    # split: the sold part becomes a new row, the rest stays open
            r[3] = str(have - qty)
            rows.append([r[0], r[1], r[2], str(qty), r[4], r[5], "SOLD", r[7], str(price), when or _now_berlin()])
            target = len(rows); _settag(target, tags().get(line, "flip"))
        else:
            r[6], r[8], r[9] = "SOLD", str(price), when or _now_berlin()
            target = line
        net = store_net(price * qty, fee)
        cash = latest_cash(rows)
        if cash is not None:
            cash += net
            _bankroll(rows, cash, f"after selling {qty}x {item} at {price:,} (net {net:,} after {fee}% fee, line {target}, {ref or 'server'})", _day(when))
        write(rows)
        _journal({"ref": ref, "action": "sell", "line": target, "from_line": line, "item": item, "price": price, "qty": qty, "fee": fee, "net": net})
    return f"logged sale on ledger line {target}, net {net:,}"


def set_list_price(line, item, price, ref="") -> str:
    with locked():
        if journal_has(ref):
            return "already in ledger"
        rows = read()
        if not (2 <= line <= len(rows)) or rows[line - 1][1].strip().lower() != item.strip().lower():
            raise ValueError(f"ledger line {line} is not {item!r}; pick the row again")
        rows[line - 1][7] = str(price); write(rows)
        _journal({"ref": ref, "action": "list_price", "line": line, "price": price})
    return f"list price set on line {line}"


def add_note(line, item, note, ref="") -> str:
    with locked():
        if journal_has(ref):
            return "already in ledger"
        rows = read()
        if not (2 <= line <= len(rows)) or rows[line - 1][1].strip().lower() != item.strip().lower():
            raise ValueError(f"ledger line {line} is not {item!r}; pick the row again")
        old = rows[line - 1][2].strip()
        rows[line - 1][2] = (old + "; " if old else "") + note; write(rows)
        _journal({"ref": ref, "action": "note", "line": line, "note": note})
    return f"note added to line {line}"


STATUS_SET = {"OPEN": "held", "LISTED": "listed", "CONSUMED": "used up"}


def set_status(line, item, status, ref="") -> str:
    """Ryan's manual status change (Ledger "+ Log" -> Status). Held / Listed / Used up only: a sale needs its price, so it goes
    through sell(). A SOLD row is left alone (its sale price and date would no longer match)."""
    if status not in STATUS_SET:
        raise ValueError(f"status must be one of {', '.join(STATUS_SET)}")
    with locked():
        if journal_has(ref):
            return "already in ledger"
        rows = read()
        if not (2 <= line <= len(rows)) or rows[line - 1][1].strip().lower() != item.strip().lower():
            raise ValueError(f"ledger line {line} is not {item!r}; pick the row again")
        old = rows[line - 1][6].strip()
        if old.upper() == "SOLD":
            raise ValueError(f"line {line} is sold; log a correcting entry or ask Claude to fix a sold row")
        sa = status_at(); sa[str(line)] = int(time.time())
        tmp = STATUS_AT.with_suffix(".tmp"); tmp.write_text(json.dumps(sa)); os.replace(tmp, STATUS_AT)
        if old.upper() == status or (old.upper() == "HOLD" and status == "OPEN"):
            _journal({"ref": ref, "action": "status", "line": line, "from": old, "to": status, "same": True})
            return f"line {line} stays {STATUS_SET[status]}; this now wins over older shop scans"
        rows[line - 1][6] = status; write(rows)
        _journal({"ref": ref, "action": "status", "line": line, "from": old, "to": status})
    return f"line {line} status {STATUS_MAP.get(old.upper(), old.lower() or 'held')} -> {STATUS_SET[status]}"


def status_at() -> dict:
    try:
        return json.loads(STATUS_AT.read_text())
    except (OSError, ValueError):
        return {}


def cash_check(amount, note="", when=None, ref="") -> str:
    with locked():
        if journal_has(ref):
            return "already in ledger"
        rows = read()
        prev = latest_cash(rows)
        _bankroll(rows, amount, f"in-game cash check per Ryan{' (' + note + ')' if note else ''}" + (f" (gap {amount - prev:+,} vs ledger {prev:,})" if prev is not None else ""), _day(when))
        write(rows)
        _journal({"ref": ref, "action": "cash", "amount": amount, "prev": prev})
    return f"cash {amount:,} recorded" + (f" (ledger said {prev:,})" if prev is not None else "")


# ---------------------------------------------------------------- Ledger tab payload
ROLL_KEYS = ("slots", "str", "dex", "int", "luk", "hp", "mp", "watk", "matk", "wdef", "mdef", "acc", "avoid", "speed", "jump")
ROLL_RE = re.compile(r"\b(" + "|".join(ROLL_KEYS) + r")\s*[:=]?\s*(\d+)", re.I)


def norm_item(s) -> str:
    return " ".join(str(s or "").lower().replace("-", " ").split())


def shop_scan() -> dict:
    """Ryan's shop now: newest shop_id of owner Aramo in market.db listings; a row counts only if no later Aramo sale of the
    same item + roll exists. (Same rule as the old tabs_sync.py.)"""
    con = sqlite3.connect(f"file:{MARKET_DB}?mode=ro", uri=True); con.row_factory = sqlite3.Row
    try:
        sh = con.execute("SELECT shop_id, MAX(last_seen) m, MIN(listed_at) l FROM listings WHERE owner=? GROUP BY shop_id ORDER BY m DESC LIMIT 1", (SHOP_OWNER,)).fetchone()
        if not sh:
            return {"shop_id": None, "scan_at": None, "listings": []}
        out = []
        for r in con.execute("SELECT item_id, name, unit_price, quantity, last_seen, listed_at, stats FROM listings WHERE owner=? AND shop_id=?", (SHOP_OWNER, sh["shop_id"])):
            st = {}
            if r["stats"]:
                try:
                    st = {k.lower(): int(v) for k, v in json.loads(r["stats"]).items() if isinstance(v, (int, float))}
                except (ValueError, TypeError, AttributeError):
                    st = {}
            sold = con.execute("SELECT COALESCE(SUM(quantity),0) FROM sales WHERE owner=? AND item_id=? AND sold_at>? AND (stats IS ? OR stats=?)",
                               (SHOP_OWNER, r["item_id"], r["last_seen"], r["stats"], r["stats"])).fetchone()[0]
            units = (r["quantity"] or 1) - (sold or 0)
            if units > 0:
                out.append({"item_id": r["item_id"], "name": r["name"], "price": r["unit_price"], "units": units, "stats": st, "seen": r["last_seen"], "listed_at": r["listed_at"]})
        return {"shop_id": sh["shop_id"], "scan_at": sh["m"], "listed_at": sh["l"], "listings": out}
    finally:
        con.close()


def apply_shop(out: list[dict], scan: dict) -> dict:
    pool = [dict(x, left=x["units"]) for x in scan["listings"]]
    extra = []
    sa = status_at()
    for row in sorted([x for x in out if x["status"] in ("held", "listed")], key=lambda x: ({"flip": 0}.get(x["tag"], 1), -x["line"])):
        row["ledger_status"] = row["status"]; row["shop_listed_units"] = 0
        want = {m.group(1).lower(): int(m.group(2)) for m in ROLL_RE.finditer(row.get("note") or "")}
        left, prices, seens = row["qty"], set(), []
        for p in sorted(pool, key=lambda p: -len(set(p["stats"].items()) & set(want.items()))):
            if p["left"] <= 0 or norm_item(p["name"]) != norm_item(row["item"]):
                continue
            if want and any(p["stats"].get(k) != v for k, v in want.items() if k in p["stats"]):
                continue
            take = min(left, p["left"]); p["left"] -= take; left -= take
            prices.add(p["price"]); seens.append(p["seen"])
            if left == 0:
                break
        n = row["qty"] - left
        man = sa.get(str(row["line"]))
        if man and (not scan.get("scan_at") or man >= scan["scan_at"]):
            row["manual_status_at"] = man      # Ryan set this by hand after the scan: his status stands
            continue
        row["shop_listed_units"] = n
        if n > 0:
            row.update(status="listed", sell=sorted(prices)[0] if prices else row["sell"], sell_kind="shop", shop_scan_at=max(seens) if seens else None)
            if left > 0:
                h = dict(row); h.update(qty=left, cost=row["buy"] * left, status="held", shop_listed_units=0, split="held part", sell=None, sell_kind=None, shop_scan_at=None)
                row.update(qty=n, cost=row["buy"] * n, split="listed part"); extra.append(h)
        elif row["status"] == "listed":
            row["status"] = "held"; row["not_in_shop"] = True
    out.extend(extra)
    return {"shop_id": (scan.get("shop_id") or "")[:8], "scan_at": scan.get("scan_at"), "listed_at": scan.get("listed_at"),
            "shop_units": sum(x["units"] for x in scan["listings"]), "matched_units": sum(x.get("shop_listed_units", 0) for x in out),
            "unmatched": [{"name": p["name"], "price": p["price"], "units": p["left"], "stats": p["stats"]} for p in pool if p["left"] > 0],
            "scan_hm": time.strftime("%m-%d %H:%M", time.localtime(scan["scan_at"])) if scan.get("scan_at") else None}


def sale_fees() -> dict:
    """ledger line -> fee % of sales logged through the server (sell() records it in the journal). Older rows: 3%."""
    fees = {}
    if JOURNAL.exists():
        for x in JOURNAL.read_text().splitlines():
            try:
                j = json.loads(x)
            except ValueError:
                continue
            if j.get("action") == "sell" and j.get("line") and j.get("fee") in (3, 5):
                fees[int(j["line"])] = j["fee"]
    return fees


def payload() -> dict:
    rows, tg, fees = read(), tags(), sale_fees()
    out = []
    for i, r in enumerate(rows[1:], start=2):
        item, raw = r[1].strip(), r[6].strip().upper()
        if item.upper() in SKIP_ITEMS or raw in ("TRANSFER", "ADJUSTMENT"):
            continue
        qty, buy_, sold, listp = to_int(r[3]) or 1, to_int(r[4]) or 0, to_int(r[8]), to_int(r[7])
        status = STATUS_MAP.get(raw, raw.lower() or "held")
        net = profit = None
        fee = fees.get(i, FEE_PCT)
        if status == "sold" and sold is not None:
            net = store_net(sold * qty, fee); profit = net - buy_ * qty
        out.append({"line": i, "date": r[0].strip(), "item": item, "note": r[2].strip(), "qty": qty, "buy": buy_, "cost": buy_ * qty, "status": status,
                    "tag": tg.get(i, "flip"), "alert_id": to_int(r[5]), "sell": sold if status == "sold" else listp,
                    "sell_kind": "sold" if status == "sold" else ("list" if listp else None), "sale_date": r[9].strip() or None, "net": net, "profit": profit, "fee_pct": fee})
    try:
        shop = apply_shop(out, shop_scan())
    except Exception as e:
        print("shop scan failed:", type(e).__name__, str(e)[:120], flush=True); shop = None
    flips = [x for x in out if x["tag"] == "flip"]
    summ = {"spent": sum(x["cost"] for x in flips if x["status"] != "consumed"),
            "realized_profit": sum(x["profit"] for x in flips if x["profit"] is not None),
            "open_cost": sum(x["cost"] for x in flips if x["status"] in ("held", "listed")),
            "sold_rows": sum(1 for x in flips if x["status"] == "sold"),
            "open_rows": sum(1 for x in flips if x["status"] in ("held", "listed")),
            "other_realized": sum(x["profit"] for x in out if x["tag"] != "flip" and x["profit"] is not None),
            "cash": latest_cash(rows)}
    out.sort(key=lambda x: (x["sale_date"] if x["status"] == "sold" and x["sale_date"] else x["date"], x["line"]), reverse=True)
    return {"rows": out, "summary": summ, "fee_pct": FEE_PCT, "rows_total": len(out), "shop": shop}
