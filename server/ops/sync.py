"""Ledger and Alerts tab sync (replaces the old box's tabs_sync.py). POST /box/tabs-sync.

Ledger: when ledger.csv or Ryan's shop in market.db changes, else every 5 min (keep-alive), same payload as before.
Alerts: the live mesos.watch alerts as the switch job last saw them (ops/state/alerts_live.json), with labels from
alerts/labels.json. Resale is post-patch only: the median of the item's sales since the patch over the last 7 days, and only
for alerts without stat rules and with at least 3 such sales. Equipment alerts (stat rules) show resale UNKNOWN (null) until
a copy-level price exists; pre-patch prices are never shown as current.
"""
from __future__ import annotations
import hashlib, json, sqlite3, statistics, time
import alert_changes as AC
import ledger as L
from common import MAPLE, PATCH_TS, STATE, jload, jsave, log, site

LIVE = STATE / "alerts_live.json"
LABELS = MAPLE / "alerts" / "labels.json"
ST = STATE / "sync.json"
GUARD = STATE / "guard.json"
GUARD_STALE = 900
PLAYS = MAPLE / "site-feeds" / "plays.json"
STAT_KEY = {"W.ATK": "watk", "M.ATK": "matk", "W.DEF": "wdef", "M.DEF": "mdef", "Accuracy": "acc", "Crit rate": "crit_rate",
            "Crit dmg": "crit_damage", "Speed": "speed", "Avoid": "avoid", "Jump": "jump", "HP": "hp", "MP": "mp", "STR": "str", "DEX": "dex", "INT": "int", "LUK": "luk"}
KEEPALIVE = 300


def h(o) -> str:
    return hashlib.sha256(json.dumps(o, sort_keys=True, default=str).encode()).hexdigest()[:16]


def shop_sig() -> str:
    con = sqlite3.connect(f"file:{L.MARKET_DB}?mode=ro", uri=True)
    try:
        return f"{con.execute('SELECT MAX(last_seen) FROM listings WHERE owner=?', (L.SHOP_OWNER,)).fetchone()[0]}:" \
               f"{con.execute('SELECT MAX(sold_at) FROM sales WHERE owner=?', (L.SHOP_OWNER,)).fetchone()[0]}"
    finally:
        con.close()


def guard_rows() -> tuple:
    """(guard alerts by id, guard_at, mode) from a fresh guard.json, else ({}, at, None)."""
    g = jload(GUARD, {}) or {}
    at = g.get("at")
    if not at or time.time() - at > GUARD_STALE:
        return {}, at, None
    return g.get("alerts") or {}, at, g.get("mode")


def guard_text(e: dict):
    if not e:
        return None
    if e.get("hold"):
        return e["hold"]
    if e.get("cap") is not None and e.get("why"):
        return f"limit {e['cap']:,}. {e['why']}"
    if e.get("cap") is not None:
        return f"limit {e['cap']:,} from {e.get('n7', 0)} sales, ~{float(e.get('rate') or 0):.1f}/day, holding {e.get('held', 0)}"
    return None


def within(v, lim: dict) -> bool:
    return v >= lim.get("min", v) and v <= lim.get("max", v)


def play_for(a: dict, plays: list):
    """The current play whose exact starting copy this alert catches (same item, starting roll and slots), RECOMMEND first.
    The alert must filter on the play's stat and on slots; otherwise it isn't aimed at that copy and nothing is claimed."""
    rules, hit = a.get("rules") or {}, []
    for p in plays:
        k = STAT_KEY.get(p.get("stat"))
        if p.get("item_id") == a.get("item_id") and k in rules and "slots" in rules and within(p.get("start_roll") or 0, rules[k]) and within(p.get("slots") or 0, rules["slots"]):
            hit.append(p)
    hit.sort(key=lambda p: p.get("label") != "RECOMMEND")
    return {"label": hit[0].get("label"), "path": hit[0].get("path"), "max_buy": hit[0].get("max_buy")} if hit else None


def alerts_payload() -> dict:
    live = jload(LIVE, {}) or {}
    plays = (jload(PLAYS, {}) or {}).get("plays") or []
    ga, g_at, g_mode = guard_rows()
    labels = {a["id"]: a for a in (jload(LABELS, {}) or {}).get("alerts", []) if "id" in a}
    since = max(PATCH_TS, int(time.time()) - 7 * 86400)
    con = sqlite3.connect(f"file:{L.MARKET_DB}?mode=ro", uri=True)
    rows = []
    try:
        for a in live.get("alerts", []):
            cap, R = int(a.get("max_price") or 0), None
            if a.get("item_id") and not a.get("rules"):
                px = [r[0] for r in con.execute("SELECT unit_price FROM sales WHERE item_id=? AND sold_at>? AND unit_price>0", (a["item_id"], since))]
                if len(px) >= 3:
                    R = int(statistics.median(px))
            profit = pct = None
            if R is not None and cap:
                profit = L.store_net(R) - cap; pct = round(profit / cap * 100, 2)
            lb = labels.get(a["id"], {})
            rows.append({"id": a["id"], "name": a.get("name") or lb.get("name"), "item_id": a.get("item_id"), "rules": a.get("rules"), "cap": cap,
                         "resale": R, "resale_src": "post-patch median" if R is not None else None, "profit": profit, "pct": pct,
                         "active": bool(a.get("active")) and not a.get("paused"), "program": lb.get("program"), "track": lb.get("track"), "play": play_for(a, plays), "plan_cap": None,
                         "label": lb.get("label"), "cap_ceiling": lb.get("cap_ceiling"), "guard_cap_now": (ga.get(str(a["id"])) or {}).get("cap") if g_mode else None,
                         "guard_reason": guard_text(ga.get(str(a["id"]))) if g_mode else None, "guard_mode": g_mode})
    finally:
        con.close()
    sw = jload(STATE / "switch.json", {}) or {}
    return {"guard_at": g_at, "alerts": rows, "changes": AC.latest(), "plan": {"plan_alerts": 0, "present": 0, "same_cap": 0, "retuned": 0, "not_live": [], "loaded": False}, "fee_pct": 3,
            "labels_updated_at": (jload(LABELS, {}) or {}).get("updated_at"), "check_at": live.get("fetched_at"), "check_source": "server switch job (mesos.watch list)",
            "operator": {"global_hold": "on" if sw.get("hold") else "off", "site_switch": None, "active": sum(1 for r in rows if r["active"]), "total": len(rows)}}


NEVER_SELL = {"mokbi throwing stars": "Ryan keeps these for his own use (Dec 9)"}


def shop_feed() -> dict:
    """Shop tab: open flip items grouped by name, list price = post-patch median of the last 7 days (at least 3 sales), else
    UNKNOWN (null). Profit after the 3% fee against the average buy price."""
    led = L.payload()
    g = {}
    for x in led["rows"]:
        if x["tag"] == "flip" and x["status"] in ("held", "listed"):
            e = g.setdefault(L.norm_item(x["item"]), {"name": x["item"], "qty": 0, "cost": 0}); e["qty"] += x["qty"]; e["cost"] += x["cost"]
    since = max(PATCH_TS, int(time.time()) - 7 * 86400)
    con = sqlite3.connect(f"file:{L.MARKET_DB}?mode=ro", uri=True)
    rows = []
    try:
        for k, e in g.items():
            it = con.execute("SELECT item_id FROM items WHERE lower(replace(name,'-',' '))=? LIMIT 1", (k,)).fetchone()
            iid = it[0] if it else None
            px = [r[0] for r in con.execute("SELECT unit_price FROM sales WHERE item_id=? AND sold_at>? AND unit_price>0", (iid, since))] if iid else []
            avg = e["cost"] // max(1, e["qty"])
            lp = int(statistics.median(px)) if len(px) >= 3 else None
            pu = L.store_net(lp) - avg if lp else None
            keep = NEVER_SELL.get(k)
            rows.append({"item_id": iid, "name": e["name"], "qty": e["qty"], "avg_buy": avg, "list_price": lp, "profit_unit": pu,
                         "profit_total": pu * e["qty"] if pu is not None else None, "trend_7d": None,
                         "action": "hold" if keep else (None if pu is None else ("list" if pu > 0 else "hold")),
                         "confidence": keep or (f"post-patch median of {len(px)} sales" if lp else f"UNKNOWN: {len(px)} post-patch sales (< 3)"),
                         "source": "server sync.py (post-patch sales only)"})
    finally:
        con.close()
    return {"as_of": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()), "rows": rows}


def once(st: dict) -> str:
    now, body, did = time.time(), {}, []
    sa = L.STATUS_AT.stat().st_mtime_ns if L.STATUS_AT.exists() else 0
    lsig = f"{L.LEDGER.stat().st_mtime_ns}:{L.LEDGER.stat().st_size}:{shop_sig()}:{sa}"   # status_at: a hand-set status re-syncs at once
    if lsig != st.get("lsig") or now - st.get("l_at", 0) > KEEPALIVE:
        led = L.payload()
        if led.get("shop"):
            led["shop"].pop("listings", None)
        lh = h(led)
        if lh != st.get("lh") or now - st.get("l_at", 0) > KEEPALIVE:
            body["ledger"] = led; did.append(f"ledger {len(led['rows'])} rows"); st.update(lh=lh, l_at=now)
        st["lsig"] = lsig
    live_at = (jload(LIVE, {}) or {}).get("fetched_at")
    if live_at and (live_at != st.get("live_at") or now - st.get("a_at", 0) > KEEPALIVE):
        al = alerts_payload(); ah = h(al)
        if ah != st.get("ah") or now - st.get("a_at", 0) > KEEPALIVE:
            body["alerts"] = al; did.append(f"alerts {len(al['alerts'])}"); st.update(ah=ah, a_at=now)
        st["live_at"] = live_at
    if body:
        site("POST", "/box/tabs-sync", body)
    if now - st.get("s_at", 0) > 110:               # rebuilt every ~2 min, pushed at least every ~4 min: the Shop tab calls >5 min STALE
        sf = shop_feed(); sh = h(sf["rows"])
        if sh != st.get("sh") or now - st.get("s_push", 0) > 230:
            site("POST", "/box/shop-feed", sf); did.append(f"shop {len(sf['rows'])}"); st.update(sh=sh, s_push=now)
        st["s_at"] = now
    jsave(ST, st)
    return ", ".join(did)


def main() -> None:
    st = jload(ST, {}) or {}
    log("sync started")
    while True:
        try:
            msg = once(st)
            if msg and "ledger" in msg and st.get("logged_l", 0) < time.time() - 3600:
                log("pushed:", msg); st["logged_l"] = time.time()
        except Exception as e:
            log("sync error:", type(e).__name__, str(e)[:200])
        time.sleep(10)


if __name__ == "__main__":
    main()
