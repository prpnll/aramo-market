"""Alert switch job (replaces the old box's site_switch_loop / runner, whose code was not handed over).

Every 10 s it reads Ryan's on/off button and the global hold from the site (GET /api/alert-switch). It lists the mesos.watch
alerts when the button or the hold changes, and otherwise every 60 s while ON or every 10 min while OFF. Then it makes
mesos.watch match:
  - OFF, or hold active (Ryan's hold or the automatic one on unusable data): every alert paused.
  - ON and no hold: alerts that pass the policy below are resumed; the rest stay paused with a reason.
It reports what it applied with POST /api/alert-switch/ack, so the site opens phone pushes only after this job confirmed it.
Policy (each held alert gets a reason, never silently):
  - lucky-roll alerts whose cap came from pre-patch prices, until ops/state/caps_ok.json lists them as reset;
  - alerts whose item had fewer than 3 post-patch sales in the last 24 h (thin evidence; the old runner's rule, by item).
  - live guard (ops/state/guard_mode = "live", see guard.py): alerts the guard holds stay held with its reason; alerts it
    prices skip the thin-evidence rule; if guard.json is missing, older than 15 min or written in watch mode, every alert is
    held ("guard not reporting"). In watch mode the guard is ignored here.
Only alerts whose state differs are changed, so a quiet hour while OFF costs 6 list calls.
"""
from __future__ import annotations
import json, sqlite3, time
from pathlib import Path
import alert_changes as AC
from common import MAPLE, PATCH_TS, STATE, jload, jsave, log, mw, site

GUARD = STATE / "guard.json"
GUARD_MODE = STATE / "guard_mode"
GUARD_STALE = 900

LIVE = STATE / "alerts_live.json"
LUCKY = MAPLE / "analysis" / "lucky-roll-alerts.json"
CAPS_OK = STATE / "caps_ok.json"
DB = MAPLE / "data" / "market.db"


def is_on(a: dict) -> bool:
    return bool(a.get("active")) and not a.get("paused")


def list_alerts() -> list[dict]:
    s, j = mw("GET", "/v1/alerts")
    if s != 200:
        raise RuntimeError(f"GET /v1/alerts -> {s}")
    return j.get("alerts", j if isinstance(j, list) else [])


def item_sales_24h(item_ids: set) -> dict:
    since = max(PATCH_TS, int(time.time()) - 86400)
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return {i: con.execute("SELECT COUNT(*) FROM sales WHERE item_id=? AND sold_at>?", (i, since)).fetchone()[0] for i in item_ids}
    finally:
        con.close()


def guard_view(now: int, guard_path: Path = GUARD, mode_path: Path = GUARD_MODE):
    """None unless the guard is live; then {"stale": True} or {"stale": False, "alerts": {...}}."""
    try:
        if Path(mode_path).read_text().strip() != "live":
            return None
    except FileNotFoundError:
        return None
    try:
        g = json.loads(Path(guard_path).read_text())
    except (FileNotFoundError, ValueError):
        return {"stale": True}
    if g.get("mode") != "live" or now - int(g.get("at") or 0) > GUARD_STALE:
        return {"stale": True}
    return {"stale": False, "alerts": g.get("alerts") or {}}


def policy(alerts: list, hold: dict, gv: dict | None = None) -> tuple[set, list]:
    if hold.get("active"):
        parts = (["set by Ryan" + (": " + hold["manual"]["reason"] if hold["manual"].get("reason") else "")] if hold.get("manual") else []) + list(hold.get("auto") or [])
        why = ("global hold: " + "; ".join(parts))[:120]
        return set(), [{"id": str(a["id"]), "reason": why} for a in alerts][:100]
    if gv and gv.get("stale"):
        return set(), [{"id": str(a["id"]), "reason": "guard not reporting"} for a in alerts][:100]
    ga = (gv or {}).get("alerts") or {}
    lucky = {x["alert_id"] for x in (jload(LUCKY, []) or []) if x.get("alert_id")}
    ok_caps = set((jload(CAPS_OK, {}) or {}).get("ids", []))
    counts = item_sales_24h({a["item_id"] for a in alerts if a.get("item_id")})
    want, held = set(), []
    for a in alerts:
        if a["id"] in lucky and a["id"] not in ok_caps:
            held.append({"id": str(a["id"]), "reason": "cap from pre-patch prices; reset pending"}); continue
        g = ga.get(str(a["id"]))
        if g is not None:
            if g.get("hold"):
                held.append({"id": str(a["id"]), "reason": str(g["hold"])[:120]}); continue
            if g.get("cap") is not None:
                if int(a.get("max_price") or 0) > g["cap"] * 1.03 or not a.get("max_price"):
                    held.append({"id": str(a["id"]), "reason": f"guard limit {g['cap']:,} not applied yet"}); continue
                want.add(a["id"]); continue
        n = counts.get(a.get("item_id"), 0)
        if n < 3:
            held.append({"id": str(a["id"]), "reason": f"only {n} post-patch sales of this item in 24h (< 3)"}); continue
        want.add(a["id"])
    return want, held[:100]


def apply(alerts: list, want: set) -> tuple[int, list]:
    fails = []
    for a in alerts:
        should = a["id"] in want
        if is_on(a) == should:
            continue
        s, j = mw("POST", f"/v1/alerts/{a['id']}/{'enable' if should else 'disable'}")
        if s == 200 and j.get("ok"):
            a.update(j.get("alert") or {"active": should, "paused": None if should else "user"})
        else:
            fails.append({"id": a["id"], "want": "on" if should else "off", "status": s, "error": str(j.get("error", ""))[:60]})
    jsave(LIVE, {"fetched_at": int(time.time()), "alerts": alerts})
    return sum(1 for a in alerts if is_on(a)), fails


def main() -> None:
    st = jload(STATE / "switch.json", {}) or {}
    log("switch job started")
    while True:
        try:
            sw = site("GET", "/api/alert-switch", key="switch.secret")
            hold = sw.get("hold") or {"active": True, "auto": ["site did not report the hold"]}
            now, held_now = int(time.time()), bool(hold.get("active"))
            changed = sw["nonce"] != st.get("nonce") or held_now != st.get("hold")
            if changed or now - st.get("listed_at", 0) >= (60 if sw["state"] == "on" else 600):
                alerts = list_alerts()
                want, held = policy(alerts, hold, guard_view(now)) if sw["state"] == "on" else (set(), [])
                active, fails = apply(alerts, want)
                site("POST", "/api/alert-switch/ack", {"nonce": sw["nonce"], "state": sw["state"], "applied": not fails, "applied_at": now,
                                                        "active": active, "total": len(alerts), "held": held, "fails": fails}, key="switch.secret")
                if changed or active != st.get("active") or fails:
                    log(f"switch {sw['state']}, hold {'on' if held_now else 'off'}: {active}/{len(alerts)} alerts on, {len(held)} held, {len(fails)} failed")
                AC.add(AC.switch_changes(st, sw["state"], hold, now))
                st.update(state=sw["state"], nonce=sw["nonce"], hold=held_now, listed_at=now, active=active)
                jsave(STATE / "switch.json", st)
        except Exception as e:
            log("switch error:", type(e).__name__, str(e)[:200])
        time.sleep(10)


if __name__ == "__main__":
    main()
