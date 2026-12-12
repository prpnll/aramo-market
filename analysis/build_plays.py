"""Builds the aramoflips Plays feed (site-feeds/plays.json) from the scroll analysis outputs.

Inputs : analysis/out/scroll_routes_{14,7}d.json, analysis/out/scroll_plays_14d.json (meta), analysis/lucky-roll-alerts.json
Output : site-feeds/plays.json  (copied to the server, which pushes it to aramoflips.com/box/plays)
Run    : python3 -I analysis/build_plays.py

Labels follow the SOP: RECOMMEND (evidence supports it), GAMBLE (worth showing, materially uncertain, with the reason).
Every play also carries `basis`: "pre-patch" while the analysis window ends before the Dec 9 patch. The site shows those
as history, never as current prices.
"""
import json, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "out"
DEST = ROOT / "site-feeds" / "plays.json"
PATCH_TS = 1796828500  # Dec 9 2026 15:01:40 UTC, maintenance start; data before this is pre-patch
FEE = 0.03
SKIP_NAMES = {("Work Gloves", "acc", 0)}  # Work Gloves + 1 Greater ACC then sell: data artifact (failed glove priced above clean); recheck post-patch

r14 = json.loads((OUT / "scroll_routes_14d.json").read_text())
r7 = json.loads((OUT / "scroll_routes_7d.json").read_text())
meta = r14["meta"]
end_ts = int(time.mktime(time.strptime(meta["window_utc"][1], "%Y-%m-%d %H:%M"))) - time.timezone
basis = "pre-patch" if end_ts <= PATCH_TS else "post-patch"
k7 = {(r["item_id"], r["key"], r["start_roll"]): r for r in r7["routes"]}

TIER = {"L": "Lesser", "I": "Intermediate", "G": "Greater"}
STAT = {"watk": "W.ATK", "matk": "M.ATK", "wdef": "W.DEF", "mdef": "M.DEF", "acc": "Accuracy", "avoid": "Avoid", "speed": "Speed",
        "jump": "Jump", "str": "STR", "dex": "DEX", "int": "INT", "luk": "LUK", "hp": "HP", "mp": "MP", "crit_damage": "Crit dmg", "crit_rate": "Crit rate"}
WEAPONS = {"1h sword", "1h axe", "1h blunt", "dagger", "wand", "staff", "2h sword", "2h axe", "2h blunt", "spear", "polearm",
           "bow", "crossbow", "claw"}


def gains(slot, key):  # same table as scroll_plays.gains: stat added per passed scroll, by tier
    if key in ("hp", "mp"):
        return {"L": 10, "I": 15, "G": 20}
    if key == "watk" and slot in WEAPONS:
        return {"L": 1, "I": 2, "G": 4}
    if key == "matk" and slot in ("wand", "staff"):
        return {"L": 2, "I": 4, "G": 8}
    if key in ("wdef", "mdef") or (key == "matk" and slot == "gloves"):
        return {"L": 2, "I": 4, "G": 6}
    return {"L": 1, "I": 2, "G": 3}


def path_text(p):
    steps = [s for s in p.split("-") if s != "sell"]
    out, i = [], 0
    while i < len(steps):
        j = i
        while j < len(steps) and steps[j] == steps[i]:
            j += 1
        out.append(f"{j - i} {TIER.get(steps[i], steps[i])}")
        i = j
    return (", then ".join(out) + ", then sell") if out else "sell as is"


def route_play(r, label, why):
    other = k7.get((r["item_id"], r["key"], r["start_roll"]))
    max_buy = r["buy"] + r["ev_p25"] if r["ev_p25"] is not None and r["ev_p25"] > 0 else None
    sc = {t: {"name": v["name"], "price": v["price"], "n": v["n"]} for t, v in r["scrolls"].items()}
    used = sorted({TIER[s] for s in r["plan_likely_path"].split("-") if s in TIER})
    return {
        "kind": "scroll", "label": label, "why": why, "basis": basis,
        "item_id": r["item_id"], "item": r["item"], "slot": r["slot"], "slots": r["slots"],
        "stat": STAT.get(r["key"], r["key"]), "start_roll": r["start_roll"], "usual_roll": r["usual_roll"],
        "pins": r.get("pins") or {}, "buy": r["buy"], "buy_n": r["buy_n"], "max_buy": max_buy,
        "path": path_text(r["plan_likely_path"]), "first": r["first_action"],
        "steps": [x for x in r["plan_likely_path"].split("-") if x in TIER], "gains": gains(r["slot"], r["key"]),
        "all_scrolls": {t[0]: {"name": v["name"], "price": v["price"]} for t, v in r["scrolls"].items()},
        "scrolls": {t: sc[t] for t in used if t in sc},
        "cash": r["max_cash"], "ev": r["ev"], "ev_low": r["ev_p25"], "ret": round(r["ev"] / r["max_cash"], 3) if r["max_cash"] else None,
        "p_loss": r["p_loss"], "worst": r["worst"],
        "end": r["likely_end"], "jackpot": r.get("jackpot"),
        "check_7d": None if not other else {"label": other["label"], "ev": other["ev"], "ev_low": other["ev_p25"]},
    }


plays = []
# RECOMMEND: passes every check in both the 14-day and the last-7-day window.
for r in r14["routes"]:
    k = (r["item_id"], r["key"], r["start_roll"])
    if (r["item"], r["key"], r["start_roll"]) in SKIP_NAMES or not r["label"].startswith("CALC"):
        continue
    o = k7.get(k)
    if o and o["label"].startswith("CALC"):
        plays.append(route_play(r, "RECOMMEND", f"profit at the low resale price in both windows; loss chance {round(r['p_loss'] * 100)}%; result sells ~{r['likely_end']['per_wk']:g}/wk"))
# GAMBLE: best expected value among the rest, positive on average but uncertain. Reason always stated.
g = [r for r in r14["routes"] if (r["item"], r["key"], r["start_roll"]) not in SKIP_NAMES and r["ev"] and r["ev"] > 0
     and not any(p["item_id"] == r["item_id"] and p["start_roll"] == r["start_roll"] and p["stat"] == STAT.get(r["key"], r["key"]) for p in plays)]
for r in sorted(g, key=lambda r: -r["ev"])[:10]:
    o = k7.get((r["item_id"], r["key"], r["start_roll"]))
    why = r["why"] if r["label"] == "GAMBLE" else "did not pass in the last-7-day window"
    if "chance of a loss" not in why:
        why += f"; {round(r['p_loss'] * 100)}% chance of a loss"
    why += f"; worst case {r['worst']:,}"
    if not o:
        why += "; no last-7-day data"
    plays.append(route_play(r, "GAMBLE", why))

# Lucky clean rolls: alerts that watch for an underpriced copy (no scrolling).
lucky = []
for a in json.loads((ROOT / "analysis" / "lucky-roll-alerts.json").read_text()):
    net = int(a["lucky_p25"] * (1 - FEE))
    lucky.append({"kind": "lucky", "label": "RECOMMEND", "basis": basis, "item_id": a["item_id"], "item": a["item"],
                  "stat": STAT.get(a["key"], a["key"]), "min_roll": a["min_roll"], "usual_roll": a["usual_roll"],
                  "max_buy": a["max_price"], "usual_price": a["usual_median"], "resale": a["lucky_median"], "resale_low": a["lucky_p25"],
                  "per_wk": a["lucky_per_wk"], "ev_low": net - a["max_price"], "alert_id": a["alert_id"],
                  "why": f"clean copy at {STAT.get(a['key'], a['key'])} {a['min_roll']}+ sold ~{a['lucky_per_wk']:g}/wk; profit is the gap when one is listed near the normal price"})

locked = [{"kind": "locked", "label": "RECOMMEND", "basis": basis, "item_id": 1082000, "item": "Work Gloves",
           "title": "Work Gloves + 5 Gloves Attack Lesser from the citizenship shop",
           "cash": 202000, "resale": 2960000, "ev": 2760000, "ev_low": 2600000, "per_wk": 60,
           "needs": "Grade 9 citizenship (Guardian of the Village, Lv 52). Aramo: Lv 40, grade 3 (Helpful Stranger, 58.75%), Dec 10.",
           "why": "Ben (Kerning) sells the scroll for 40k at grade 9; on the market it costs ~650k, which makes the same play lose money. Shop purchase limit: UNKNOWN."}]

feed = {"built_at": int(time.time()), "basis": basis, "window_utc": meta["window_utc"],
        "note": "Pre-patch history (Nov 25 – Dec 9). Not current prices: every number gets re-run once post-patch sales exist." if basis == "pre-patch" else "",
        "fee": FEE, "rates": {"Lesser": 1.0, "Intermediate": 0.6, "Greater": 0.1},
        "plays": plays, "lucky": lucky, "locked": locked}
DEST.parent.mkdir(parents=True, exist_ok=True)
DEST.write_text(json.dumps(feed, separators=(",", ":")))
print("wrote", DEST, DEST.stat().st_size, "bytes:", sum(p["label"] == "RECOMMEND" for p in plays), "recommend,",
      sum(p["label"] == "GAMBLE" for p in plays), "gamble,", len(lucky), "lucky,", len(locked), "locked; basis", basis)
