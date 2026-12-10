#!/usr/bin/env python3
"""Push the Ledger and Alerts tab data to the relay (POST /box/tabs-sync -> D1 kv keys 'tab_ledger' / 'tab_alerts').
READ-ONLY on the box: ledger.csv (via ledger_lib), alerts/labels.json, alerts/schedules.json, alerts/state/site_switch.json,
alerts/cap_profit_check.json (profit after fee at live resale), proposals/*.json (plan caps only), data/market.db (mode=ro, via shop_guard.evaluate). Never writes any of them, never calls mesos.watch,
never touches the switch/PIN. Pushes only when the content changed (ledger: file change; alerts: labels/schedule change or
resale moved) plus a keep-fresh push every 5 min. Never prints secrets.

  tabs_sync.py            loop (check every 10 s)
  tabs_sync.py --once     one pass, push if changed
  tabs_sync.py --dump     print summary of what would be pushed (no network)
"""
from __future__ import annotations
import hashlib, json, sys, time
from pathlib import Path
from common import HERE, MAPLE, relay

sys.path.insert(0, str(MAPLE))
sys.path.insert(0, str(MAPLE / "alerts"))
import ledger_lib as L

LABELS = MAPLE / "alerts" / "labels.json"
SCHED = MAPLE / "alerts" / "schedules.json"
SITE = MAPLE / "alerts" / "state" / "site_switch.json"
CHECK = MAPLE / "alerts" / "cap_profit_check.json"      # Market Operator: per-cap profit after fee at shop_guard live resale
PLAN = MAPLE / "proposals" / "alert-caps-margin-2026-12-08.json"
TABLE = MAPLE / "proposals" / "cap-profit-table-2026-12-08.json"
STATE = HERE / "run" / "tabs_sync_state.json"
KEEPALIVE_S, CHECK_S, ALERT_EVERY_S = 300, 10, 60


def jload(p: Path, default=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return default


# ---------------------------------------------------------------- shop scan (Ryan's own shop = Aramo), read-only market.db
MARKET_DB = MAPLE / "data" / "market.db"
SHOP_OWNER = "Aramo"
ROLL_KEYS = ("slots", "str", "dex", "int", "luk", "hp", "mp", "watk", "matk", "wdef", "mdef", "acc", "avoid", "speed", "jump")
ROLL_RE = __import__("re").compile(r"\b(" + "|".join(ROLL_KEYS) + r")\s*[:=]?\s*(\d+)", __import__("re").I)


def norm_item(s: str) -> str:
    return " ".join(str(s or "").lower().replace("-", " ").split())


def shop_scan() -> dict:
    """Current contents of Ryan's shop: the newest shop_id of owner Aramo in market.db `listings`.
    A listing row is 'currently in the shop' only if no Aramo sale of the same item + roll happened after the row's last_seen
    (sold-out rows linger in the table with an old last_seen). Stacks: the row's quantity is the units still in the stack."""
    import json as _j, sqlite3
    con = sqlite3.connect(f"file:{MARKET_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        sh = con.execute("SELECT shop_id, MAX(last_seen) m, MIN(listed_at) l FROM listings WHERE owner=? GROUP BY shop_id ORDER BY m DESC LIMIT 1",
                         (SHOP_OWNER,)).fetchone()
        if not sh:
            return {"shop_id": None, "scan_at": None, "listings": []}
        sid = sh["shop_id"]
        out = []
        for r in con.execute("SELECT item_id, name, unit_price, quantity, last_seen, listed_at, stats FROM listings WHERE owner=? AND shop_id=?", (SHOP_OWNER, sid)):
            st = {}
            if r["stats"]:
                try:
                    st = {k.lower(): int(v) for k, v in _j.loads(r["stats"]).items() if isinstance(v, (int, float))}
                except (ValueError, TypeError, AttributeError):
                    st = {}
            sold = con.execute("SELECT COALESCE(SUM(quantity),0) FROM sales WHERE owner=? AND item_id=? AND sold_at>? AND (stats IS ? OR stats=?)",
                               (SHOP_OWNER, r["item_id"], r["last_seen"], r["stats"], r["stats"])).fetchone()[0]
            units = (r["quantity"] or 1) - (sold or 0)
            if units <= 0:
                continue
            out.append({"item_id": r["item_id"], "name": r["name"], "price": r["unit_price"], "units": units, "stats": st,
                        "seen": r["last_seen"], "listed_at": r["listed_at"]})
        return {"shop_id": sid, "scan_at": sh["m"], "listed_at": sh["l"], "listings": out}
    finally:
        con.close()


def ledger_roll(note: str) -> dict:
    """Roll stats written in a ledger note, e.g. 'wdef 46 · 7 slots' or 'luk 3 · wdef 22 · acc 4'."""
    out = {}
    for m in ROLL_RE.finditer(note or ""):
        out[m.group(1).lower()] = int(m.group(2))
    return out


def apply_shop(out: list[dict], scan: dict) -> dict:
    """Display-only: held/listed ledger rows that are in the shop scan -> listed (shop price + scan time). Ledger LISTED rows that
    are not in the scan -> held. One shop unit marks one ledger unit; a row with qty>1 can be split into a listed part and a held part.
    Rows tagged flip are matched before personal/own-pull/usd rows."""
    pool = [dict(x, left=x["units"]) for x in scan["listings"]]
    tagrank = {"flip": 0}
    cand = sorted([x for x in out if x["status"] in ("held", "listed")],
                  key=lambda x: (tagrank.get(x["tag"], 1), -x["line"]))
    extra = []
    for row in cand:
        row["ledger_status"] = row["status"]
        row["shop_listed_units"] = 0
        want = ledger_roll(row.get("note"))
        left = row["qty"]
        prices, seens = set(), []
        for p in sorted(pool, key=lambda p: -len(set(p["stats"].items()) & set(want.items()))):
            if p["left"] <= 0 or norm_item(p["name"]) != norm_item(row["item"]):
                continue
            if want and any(p["stats"].get(k) != v for k, v in want.items() if k in p["stats"]):
                continue
            take = min(left, p["left"])
            p["left"] -= take; left -= take
            prices.add(p["price"]); seens.append(p["seen"])
            if left == 0:
                break
        listed_units = row["qty"] - left
        row["shop_listed_units"] = listed_units
        if listed_units > 0:
            row["status"] = "listed"
            row["sell"] = sorted(prices)[0] if prices else row["sell"]
            row["sell_kind"] = "shop"
            row["shop_scan_at"] = max(seens) if seens else None
            if left > 0:                                   # partial: split off the held remainder (display only)
                h = dict(row)
                h.update(qty=left, cost=row["buy"] * left, status="held", shop_listed_units=0, split="held part",
                         sell=None, sell_kind=None, shop_scan_at=None)
                row.update(qty=listed_units, cost=row["buy"] * listed_units, split="listed part")
                extra.append(h)
        elif row["status"] == "listed":
            row["status"] = "held"                         # ledger says LISTED but the shop scan no longer shows it
            row["not_in_shop"] = True
    out.extend(extra)
    unmatched = [{"name": p["name"], "price": p["price"], "units": p["left"], "stats": p["stats"]} for p in pool if p["left"] > 0]
    return {"shop_id": (scan.get("shop_id") or "")[:8], "scan_at": scan.get("scan_at"), "listed_at": scan.get("listed_at"),
            "shop_units": sum(x["units"] for x in scan["listings"]), "matched_units": sum(x.get("shop_listed_units", 0) for x in out),
            "unmatched": unmatched, "listings": scan["listings"],
            "scan_hm": time.strftime("%m-%d %H:%M", time.localtime(scan["scan_at"])) if scan.get("scan_at") else None}


# ---------------------------------------------------------------- ledger
STATUS_MAP = {"SOLD": "sold", "LISTED": "listed", "OPEN": "held", "HOLD": "held", "CONSUMED": "consumed"}


def ledger_payload() -> dict:
    rows = L.read_rows()
    tags = L.journal_tags()
    out, cash = [], None
    for i, r in enumerate(rows, start=2):                      # i = 1-based csv line
        item = L.col(r, "item")
        if item.upper() == "BANKROLL":
            continue
        raw = L.col(r, "status").upper()
        if item.upper() in L.SPECIAL or raw in ("TRANSFER", "ADJUSTMENT"):
            continue
        qty = L.to_int(L.col(r, "qty")) or 1
        buy = L.to_int(L.col(r, "buy price")) or 0
        sold = L.to_int(L.col(r, "sold price"))
        listp = L.to_int(L.col(r, "suggested list price"))
        status = STATUS_MAP.get(raw, raw.lower() or "held")
        tag = L.classify(r, tags)
        net = profit = None
        if status == "sold" and sold is not None:
            net = L.store_net(sold * qty)
            profit = net - buy * qty
        out.append({"line": i, "date": L.col(r, "date"), "item": item, "note": L.col(r, "variant"), "qty": qty, "buy": buy,
                    "cost": buy * qty, "status": status, "tag": tag, "alert_id": L.to_int(L.col(r, "alert id")),
                    "sell": sold if status == "sold" else listp, "sell_kind": "sold" if status == "sold" else ("list" if listp else None),
                    "sale_date": L.col(r, "sale date") or None, "net": net, "profit": profit})
    try:
        shop = apply_shop(out, shop_scan())
    except Exception as e:
        print("shop scan failed:", type(e).__name__, str(e)[:120], flush=True); shop = None
    try:
        cash = L.latest_cash()[0]
    except Exception:
        cash = None
    flips = [x for x in out if x["tag"] == "flip"]
    summ = {"spent": sum(x["cost"] for x in flips if x["status"] != "consumed"),
            "realized_profit": sum(x["profit"] for x in flips if x["profit"] is not None),
            "open_cost": sum(x["cost"] for x in flips if x["status"] in ("held", "listed")),
            "sold_rows": sum(1 for x in flips if x["status"] == "sold"),
            "open_rows": sum(1 for x in flips if x["status"] in ("held", "listed")),
            "other_realized": sum(x["profit"] for x in out if x["tag"] != "flip" and x["profit"] is not None),
            "cash": cash}
    out.sort(key=lambda x: (x["sale_date"] if x["status"] == "sold" and x["sale_date"] else x["date"], x["line"]), reverse=True)
    return {"rows": out, "summary": summ, "fee_pct": 3, "rows_total": len(out), "shop": shop}


# ---------------------------------------------------------------- alerts
def live_alerts(labels: dict) -> list[dict]:
    return [a for a in labels.get("alerts", []) if not str(a.get("state", "")).startswith("deleted") and not a.get("deleted") and not a.get("deleted_at")]


def alerts_payload() -> dict:
    labels = jload(LABELS, {}) or {}
    live = live_alerts(labels)
    names = {a.get("name"): a["id"] for a in live}
    plan = {}
    for p in (jload(TABLE, []) or []):                           # three split alerts have id null in the table: match them by name
        pid = p.get("id") or names.get(p.get("name"))
        if pid:
            plan[pid] = p
    plan_total = len(jload(TABLE, []) or [])
    chk = jload(CHECK, {}) or {}
    crow = {r["id"]: r for r in chk.get("rows", [])}             # authoritative profit-after-fee numbers (live resale), NOT the proposal table
    resale, src = {}, {}
    if len(crow) < len(live):                                    # alerts missing from the check file: same live resale via shop_guard (read-only)
        try:
            import shop_guard as sg
            al = [{"id": a["id"], "item_id": a.get("item_id"), "kind": a.get("kind") or "item", "rules": a.get("rules"),
                   "max_price": a.get("max_price"), "name": a.get("name")} for a in live if a.get("item_id") and a["id"] not in crow]
            for r in sg.evaluate(al, labels, L.latest_cash()[0]):
                if r.get("resale"):
                    resale[r["id"]], src[r["id"]] = int(r["resale"]), "guard"
        except Exception as e:
            print("resale compute failed:", type(e).__name__, str(e)[:120], flush=True)
    rows = []
    for a in live:
        i, cap = a["id"], int(a.get("max_price") or 0)
        c = crow.get(i)
        if c and c.get("loaded_cap") == cap:
            R, s, profit, pct = c.get("resale_live"), "check", c.get("profit_after_fee"), c.get("pct")
        else:                                                    # check file older than a cap change (or missing): recompute from live resale
            R, s = (c or {}).get("resale_live") or resale.get(i), "guard"
            if R is None and c is None:
                s = None
            profit = pct = None
            if R is not None and cap:
                profit = L.store_net(R) - cap
                pct = round(profit / cap * 100, 2)
        pl = plan.get(i)
        rows.append({"id": i, "name": a.get("name"), "item_id": a.get("item_id"), "rules": a.get("rules"), "cap": cap, "resale": R, "resale_src": s,
                     "profit": profit, "pct": pct, "active": bool(a.get("active")), "program": a.get("program"),
                     "plan_cap": pl["cap"] if pl else None, "label": a.get("label"), "cap_ceiling": a.get("cap_ceiling"),
                     "guard_cap_now": c.get("guard_cap_now") if c else None})
    plan_ids = set(plan)
    live_ids = {r["id"] for r in rows}
    plan_status = {"plan_alerts": plan_total, "present": len(plan_ids & live_ids), "same_cap": sum(1 for r in rows if r["plan_cap"] == r["cap"]),
                   "retuned": sum(1 for r in rows if r["plan_cap"] is not None and r["plan_cap"] != r["cap"]),
                   "not_live": sorted(plan_ids - live_ids), "loaded": len(plan_ids & live_ids) >= max(1, int(plan_total * 0.8))}
    sc = jload(SCHED, {}) or {}
    return {"alerts": rows, "plan": plan_status, "fee_pct": 3, "labels_updated_at": labels.get("updated_at"), "check_at": chk.get("at"), "check_source": chk.get("resale_source"),
            "operator": {"global_hold": (sc.get("global_hold") or {}).get("state"), "site_switch": (sc.get("site_switch") or {}).get("state"),
                         "active": sum(1 for r in rows if r["active"]), "total": len(rows)}}


def h(o) -> str:
    return hashlib.sha256(json.dumps(o, sort_keys=True, default=str).encode()).hexdigest()[:16]


def once(force: bool = False) -> str:
    st = jload(STATE, {}) or {}
    now = time.time()
    body, did = {}, []
    lpath = L.LEDGER
    ssig = ""
    try:                                                          # shop scan changes (new listing sighting / Aramo sale) also trigger a ledger push
        import sqlite3
        con = sqlite3.connect(f"file:{MARKET_DB}?mode=ro", uri=True)
        ssig = str(con.execute("SELECT MAX(last_seen) FROM listings WHERE owner=?", (SHOP_OWNER,)).fetchone()[0]) + ":" + \
            str(con.execute("SELECT MAX(sold_at) FROM sales WHERE owner=?", (SHOP_OWNER,)).fetchone()[0])
        con.close()
    except Exception:
        pass
    lsig = f"{lpath.stat().st_mtime_ns}:{lpath.stat().st_size}:{ssig}"
    if force or lsig != st.get("lsig") or now - st.get("l_at", 0) > KEEPALIVE_S:
        led = ledger_payload()
        if led.get("shop"):
            led["shop"].pop("listings", None)
        lh = h(led)
        if force or lh != st.get("lh") or now - st.get("l_at", 0) > KEEPALIVE_S:
            body["ledger"] = led; did.append(f"ledger {len(led['rows'])} rows"); st.update(lh=lh, l_at=now)
        st["lsig"] = lsig
    asig = f"{LABELS.stat().st_mtime_ns}:{SCHED.stat().st_mtime_ns}:{CHECK.stat().st_mtime_ns if CHECK.exists() else 0}"
    if force or asig != st.get("asig") or now - st.get("a_try", 0) > ALERT_EVERY_S:
        st["a_try"] = now
        al = alerts_payload(); ah = h(al)
        if force or ah != st.get("ah") or now - st.get("a_at", 0) > KEEPALIVE_S:
            body["alerts"] = al; did.append(f"alerts {len(al['alerts'])}"); st.update(ah=ah, a_at=now)
        st["asig"] = asig
    if body:
        r = relay("POST", "/box/tabs-sync", body)
        if not r.get("ok"):
            raise RuntimeError("relay refused")
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(st))
    return ", ".join(did) or "unchanged"


def main() -> int:
    if "--dump" in sys.argv:
        led, al = ledger_payload(), alerts_payload()
        print(json.dumps({"ledger_summary": led["summary"], "ledger_rows": len(led["rows"]), "alerts": len(al["alerts"]), "plan": al["plan"], "operator": al["operator"],
                          "min_profit": min((r["profit"] for r in al["alerts"] if r["profit"] is not None), default=None),
                          "no_profit": [r["id"] for r in al["alerts"] if r["profit"] is None]}, indent=1))
        return 0
    if "--once" in sys.argv:
        print(time.strftime("%F %T"), once(force="--force" in sys.argv)); return 0
    print(time.strftime("%F %T"), "tabs_sync started", flush=True)
    while True:
        try:
            msg = once()
            if msg != "unchanged":
                print(time.strftime("%F %T"), "pushed:", msg, flush=True)
        except Exception as e:
            print(time.strftime("%F %T"), "sync error:", type(e).__name__, str(e)[:160], flush=True)
        time.sleep(CHECK_S)


if __name__ == "__main__":
    sys.exit(main())
