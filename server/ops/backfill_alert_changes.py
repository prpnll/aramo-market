"""One-off (Dec 12 2026): fill alert_changes.jsonl from the guard's edit log and the switch log, from before reasons were saved.

A past cap's reason is recomputed from the sales up to that moment, and only used when it lands within 3% of the cap that was
really set; otherwise the entry says the reason wasn't saved. Usage: python3 backfill_alert_changes.py OUT
"""
import re, sqlite3, sys, time, calendar
from pathlib import Path
import alert_changes as AC, guard, ledger as L
from common import OPS, PATCH_TS, jload
from guard_hold import SHOP_OWNER, held_units
from guard_price import comparable, decide, price_rules

out = Path(sys.argv[1])
if AC.latest(1, out):
    sys.exit("already has entries; not touching it")
alerts = {str(a["id"]): a for a in jload(guard.LIVE, {})["alerts"]}
labels = {str(a["id"]): a for a in (jload(guard.LABELS, {}) or {}).get("alerts", []) if "id" in a}
ceil, rows, recs, ok = jload(guard.CEIL, {}), L.payload()["rows"], [], 0
con = sqlite3.connect(f"file:{guard.DB}?mode=ro", uri=True)
for e in guard._read_log(guard.EDITS):
    k, t = str(e["id"]), e["t"]; a = alerts.get(k); why = "Priced from post-patch sales. The details weren't saved before Dec 12."
    name = (a or {}).get("name") or labels.get(k, {}).get("name")
    if a:
        s = [x for x in guard._sales(con, a["item_id"], PATCH_TS) if x["t"] <= t]
        shop = [x for x in s if x["owner"] == SHOP_OWNER]
        d = decide(comparable(s, price_rules(a.get("rules"))), held_units(a, name, rows, shop, t), ceil[k]["ceiling"], t, PATCH_TS)
        if d["cap"] and abs(d["cap"] - e["new"]) / e["new"] <= 0.03:
            why, ok = AC.cap_why(d) + " (Reason worked out afterwards from the sales at that time.)", ok + 1
    recs.append(AC.rec(t, "cap", why, e["id"], name, e["old"], e["new"]))
n, prev = len(recs), None
for ln in (OPS / "logs" / "switch.log").read_text().splitlines():
    m = re.match(r"(\S+ \S+) switch (on|off), hold (on|off):", ln)
    if not m: continue
    if prev and m[3] != prev:
        recs.append(AC.rec(calendar.timegm(time.strptime(m[1], "%Y-%m-%d %H:%M:%S")), "hold_" + m[3], "From the switch log. The reason wasn't saved before Dec 12.", by="log"))
    prev = m[3]
recs.sort(key=lambda r: r["t"])
AC.add(recs, out)
print(f"{n} cap changes ({ok} with a recomputed reason), {len(recs) - n} hold changes")
