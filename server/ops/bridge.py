"""Ledger bridge (replaces the old box's ledger_bridge.py + ledger_add.py, which were not handed over).

Every 10 s:
  - taps on hit cards (GET /box/taps after the last handled id): "bought" writes a flip buy to the ledger at the price and qty
    Ryan entered; "missed" goes to briefs/missed_alerts.csv; "ignored" is noted only. Result shown on the card (POST /box/result).
  - "+ Log" entries (POST /box/manual/claim): buy, sell, cash, list_price, note, each written once (ref manual-<id> in the journal).
The first start does not replay old taps: it begins after the newest existing tap.
"""
from __future__ import annotations
import csv, time
from datetime import datetime
from zoneinfo import ZoneInfo
import ledger as L
from common import MAPLE, STATE, jload, jsave, log, site

BERLIN = ZoneInfo("Europe/Berlin")
MISSED = MAPLE / "briefs" / "missed_alerts.csv"
CUR = STATE / "bridge.json"


def stamp(ts, fmt="%Y-%m-%d %H:%M") -> str:
    return datetime.fromtimestamp(int(ts), BERLIN).strftime(fmt)


def handle_tap(t: dict) -> tuple[bool, str]:
    if t["action"] == "bought":
        if not t.get("price") or not t.get("qty"):
            return False, "price and quantity needed to log the buy"
        variant = " · ".join(x for x in [t.get("label") or "", f"bought ~{stamp(t['at'], '%H:%M')}", f"ch{t.get('channel')}r{t.get('room')} {t.get('owner') or ''}".strip()] if x)
        return True, L.buy(t["name"], int(t["price"]), int(t["qty"]), "flip", "OPEN", variant, None, t.get("alert_id"), stamp(t["at"]), f"tap-{t['id']}")
    if t["action"] == "missed":
        MISSED.parent.mkdir(exist_ok=True)
        with open(MISSED, "a", newline="") as f:
            csv.writer(f).writerow([stamp(t["ts"], "%Y-%m-%d %H:%M:%S"), t.get("alert_id"), t["name"], t.get("label") or "", t.get("unit_price"), t.get("cap") or "",
                                    t.get("owner"), f"ch{t.get('channel')}r{t.get('room')}", stamp(t["at"], "%Y-%m-%d %H:%M:%S"), "missed (hits page)"])
        return True, "added to missed log"
    return True, "noted, nothing written"


def handle_manual(e: dict) -> tuple[str, bool, str]:
    ref, k = f"manual-{e['id']}", e["kind"]
    try:
        if k == "buy":
            txt = L.buy(e["item"], e["price"], e["qty"], e.get("tag") or "flip", e.get("status") or "OPEN", e.get("note") or "", e.get("list_price"), None, e.get("entry_time"), ref)
        elif k == "sell":
            txt = L.sell(int(e["ledger_line"]), e["item"], e["price"], e["qty"], e.get("fee") or 3, e.get("entry_time"), ref)
        elif k == "cash":
            txt = L.cash_check(e["amount"], e.get("note") or "", e.get("entry_time"), ref)
        elif k == "list_price":
            txt = L.set_list_price(int(e["ledger_line"]), e["item"], e["price"], ref)
        elif k == "note":
            txt = L.add_note(int(e["ledger_line"]), e["item"], e["note"], ref)
        elif k == "status":
            txt = L.set_status(int(e["ledger_line"]), e["item"], e.get("status") or "", ref)
        else:
            return "rejected", False, f"unknown kind {k}"
    except ValueError as x:
        return "rejected", False, str(x)[:380]
    return "written", True, txt


def main() -> None:
    cur = jload(CUR, None)
    if cur is None:                                   # first start: skip every tap that already exists
        after = 0
        while True:
            taps = site("GET", f"/box/taps?after={after}")["taps"]
            if not taps:
                break
            after = taps[-1]["id"]
        cur = {"tap_after": after}; jsave(CUR, cur)
        log(f"bridge first start: existing taps up to id {after} left as they are")
    log("bridge started")
    while True:
        try:
            for t in site("GET", f"/box/taps?after={cur['tap_after']}")["taps"]:
                try:
                    ok, text = handle_tap(t)
                except Exception as x:
                    ok, text = False, f"bridge error: {type(x).__name__} {str(x)[:200]}"
                site("POST", "/box/result", {"tap_id": t["id"], "ok": ok, "text": text})
                cur["tap_after"] = t["id"]; jsave(CUR, cur)
                log(f"tap {t['id']} {t['action']} {t['name']}: {text}")
            for e in site("POST", "/box/manual/claim", {"limit": 20})["entries"]:
                try:
                    state, ok, text = handle_manual(e)
                except Exception as x:
                    state, ok, text = "failed", False, f"bridge error: {type(x).__name__} {str(x)[:200]}"
                site("POST", "/box/manual/result", {"id": e["id"], "state": state, "ok": ok, "text": text})
                log(f"manual {e['id']} {e['kind']} {e.get('item') or ''}: {state} {text}")
        except Exception as x:
            log("bridge error:", type(x).__name__, str(x)[:200])
        time.sleep(10)


if __name__ == "__main__":
    main()
