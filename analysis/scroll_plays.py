"""Scroll-opportunity scan: buy a clean equip, use every slot on one scroll family and tier, sell the finished copy.

PRE-PATCH REFERENCE ONLY. Uses the last 14 days of sales before the v3.0.0 maintenance (Dec 9 15:00 UTC). Ryan's rule
(Dec 9): no pre-patch figure counts as a post-patch number, so every result here is a candidate list. A play becomes
CALCULATED for real only after post-patch sales confirm its prices.

Model (per base item x scroll family x tier):
  cost   = clean base (median sale of clean copies at the usual roll) + slots x scroll (median sale)
  result = the scrolled stat ends at usual roll + gain; gain = per-pass gain x passes, passes ~ Binomial(slots, rate)
  value  = median sale of 0-slot copies with exactly that stat value, minus the 3% store fee (floored)
Rates from the scroll text: Lesser 100%, Intermediate 60%, Greater 10%. Chaos skipped (45% chance to destroy).
Failed Lesser/Intermediate/Greater never destroy the item and always use the slot.

Run: python3 -I analysis/scroll_plays.py   (reads data/market.db read-only; writes analysis/out/)
"""
import sys, json, math, os, sqlite3, statistics as st, time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "market.db"
OUT = ROOT / "analysis" / "out"
DAYS = int(os.environ.get("DAYS", "14"))
FEE = 0.03
MIN_N = 3            # sales needed to price a state
RATES = {"Lesser": 1.0, "Intermediate": 0.6, "Greater": 0.1}

SLOT_OF_PREFIX = {100: "hat", 103: "earring", 104: "top", 105: "overall", 106: "bottom", 107: "shoes", 108: "gloves",
                  109: "shield", 110: "cape", 130: "1h sword", 131: "1h axe", 132: "1h blunt", 133: "dagger", 137: "wand",
                  138: "staff", 140: "2h sword", 141: "2h axe", 142: "2h blunt", 143: "spear", 144: "polearm", 145: "bow",
                  146: "crossbow", 147: "claw"}
WEAPONS = {"1h sword", "1h axe", "1h blunt", "dagger", "wand", "staff", "2h sword", "2h axe", "2h blunt", "spear", "polearm",
           "bow", "crossbow", "claw"}
FULL_SLOTS = {**{w: 7 for w in WEAPONS}, "hat": 7, "top": 7, "bottom": 7, "shield": 7, "overall": 10,
              "gloves": 5, "shoes": 5, "cape": 5, "earring": 5}
# scroll name prefix -> slot
SCROLL_SLOT = [("One-Handed Sword", "1h sword"), ("One-Handed Axe", "1h axe"), ("One-Handed Blunt Weapon", "1h blunt"),
               ("One-handed Sword", "1h sword"), ("One-handed Axe", "1h axe"), ("One-handed Blunt Weapon", "1h blunt"),
               ("Two-Handed Sword", "2h sword"), ("Two-Handed Axe", "2h axe"), ("Two-Handed Blunt Weapon", "2h blunt"),
               ("Two-handed Sword", "2h sword"), ("Two-handed Axe", "2h axe"), ("Two-handed Blunt Weapon", "2h blunt"),
               ("Overall Armor", "overall"), ("Topwear", "top"), ("Bottomwear", "bottom"), ("Crossbow", "crossbow"),
               ("Polearm", "polearm"), ("Spear", "spear"), ("Dagger", "dagger"), ("Claw", "claw"), ("Wand", "wand"),
               ("Staff", "staff"), ("Bow", "bow"), ("Earring", "earring"), ("Gloves", "gloves"), ("Shoes", "shoes"),
               ("Shield", "shield"), ("Cape", "cape"), ("Hat", "hat"), ("Helmet", "hat")]
STAT_KEY = {"STR": "str", "DEX": "dex", "INT": "int", "LUK": "luk", "Accuracy": "acc", "Attack": "watk",
            "Magic Attack": "matk", "Crit. Rate": "crit_rate", "Crit Rate": "crit_rate", "Crit. Damage": "crit_damage",
            "Crit Damage": "crit_damage", "Crit": None, "Speed": "speed", "Jump": "jump", "Avoidability": "avoid", "Evasion": "avoid",
            "Avoid": "avoid", "DEF": "wdef", "Weapon Def": "wdef", "Weapon Def.": "wdef", "W.DEF": "wdef",
            "Magic Def": "mdef", "Magic Def.": "mdef", "M.DEF": "mdef", "HP": "hp", "MP": "mp"}


def gains(slot, key):
    if key in ("hp", "mp"):
        return {"Lesser": 10, "Intermediate": 15, "Greater": 20}
    if key == "watk" and slot in WEAPONS:
        return {"Lesser": 1, "Intermediate": 2, "Greater": 4}
    if key == "matk" and slot in ("wand", "staff"):
        return {"Lesser": 2, "Intermediate": 4, "Greater": 8}
    if key in ("wdef", "mdef") or (key == "matk" and slot == "gloves"):
        return {"Lesser": 2, "Intermediate": 4, "Greater": 6}
    return {"Lesser": 1, "Intermediate": 2, "Greater": 3}


def binom(n, p):
    return {k: math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)}


def median(xs):
    return int(st.median(xs)) if xs else None


def p25(xs):
    if not xs:
        return None
    s = sorted(xs)
    return int(s[max(0, math.ceil(0.25 * len(s)) - 1)])


con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
END = con.execute("SELECT max(sold_at) FROM sales").fetchone()[0]
START = max(END - DAYS * 86400, int(os.environ.get("SINCE", "0")))  # SINCE: post-patch runs start at the patch
WEEKS = (END - START) / (7 * 86400)
names = dict(con.execute("SELECT item_id, name FROM items"))
_ops = next((p for p in (Path(__file__).resolve().parents[1] / "ops", Path(__file__).resolve().parents[1] / "server" / "ops") if (p / "sale_stats.py").exists()), None)
sys.path.insert(0, str(_ops))
import sale_stats  # sales whose crit stat went missing after the patch are left out
CRIT_BASE = sale_stats.basis(con, 1796828500)


def crit_pins(iid, sales, full):
    """{crit stat: its most common clean roll} for items whose crit roll sets the price (a 2-crit glove is worth ~500x a 1-crit
    one). A play on another stat must buy, scroll and sell copies of that one roll. `sales` are (price, stats dict, slots)."""
    need = sale_stats.needed(iid, [s for _, s, _ in sales], CRIT_BASE)
    out = {}
    for k in need:
        c = Counter(s.get(k, 0) or 0 for _, s, sl in sales if sl == full)
        if c:
            out[k] = c.most_common(1)[0][0]
    return out


def drop_unknown(iid, sales):
    """`sales` rows are (price, stats JSON, slots)."""
    need = sale_stats.needed(iid, [json.loads(s) for _, s, _ in sales], CRIT_BASE)
    return [r for r in sales if sale_stats.complete(json.loads(r[1]), need)] if need else sales

# ---- scrolls: price per (slot, key, tier)
scroll_price, unparsed = {}, []
for iid, name in con.execute("SELECT item_id, name FROM items WHERE item_id BETWEEN 2040000 AND 2049999"):
    if not name or " Scroll: " not in name:
        continue
    head, tier = name.rsplit(" Scroll: ", 1)
    tier = tier.strip()
    if tier not in RATES and tier != "Chaos":
        continue
    slot = next((s for p, s in SCROLL_SLOT if head.startswith(p + " ")), None)
    stat = head[len(next(p for p, s in SCROLL_SLOT if head.startswith(p + " "))) + 1:] if slot else None
    key = STAT_KEY.get(stat) if stat else None
    if stat == "Crit":
        key = "crit_damage" if slot == "earring" else "crit_rate"
    if not slot or not key:
        unparsed.append(name)
        continue
    if tier == "Chaos":
        continue
    px = [r[0] for r in con.execute("SELECT unit_price FROM sales WHERE item_id=? AND sold_at BETWEEN ? AND ? AND unit_price>0",
                                     (iid, START, END))]
    scroll_price[(slot, key, tier)] = {"item_id": iid, "name": name, "median": median(px), "n": len(px)}

# ---- equips
rows = []
for iid, name in con.execute("SELECT item_id, name FROM items WHERE item_id BETWEEN 1000000 AND 1499999"):
    slot = SLOT_OF_PREFIX.get(iid // 10000)
    if not slot:
        continue
    full = FULL_SLOTS[slot]
    sales = con.execute("SELECT unit_price, stats, slots FROM sales WHERE item_id=? AND sold_at BETWEEN ? AND ? "
                        "AND stats IS NOT NULL AND slots IS NOT NULL AND unit_price>0", (iid, START, END)).fetchall()
    sales = drop_unknown(iid, sales)
    pins = crit_pins(iid, [(p, json.loads(s), sl) for p, s, sl in sales], full)
    clean = [(p, json.loads(s)) for p, s, sl in sales if sl == full]
    done = [(p, json.loads(s)) for p, s, sl in sales if sl == 0]
    if len(clean) < 5:
        continue
    rng = {}
    for _, s in clean:
        for k2, v in s.items():
            lo, hi = rng.get(k2, (v or 0, v or 0))
            rng[k2] = (min(lo, v or 0), max(hi, v or 0))
    for k2 in rng:   # stats missing on some clean copies count as 0
        if any(k2 not in s for _, s in clean):
            rng[k2] = (min(0, rng[k2][0]), rng[k2][1])
    for (sslot, key, tier), sp in scroll_price.items():
        if sslot != slot:
            continue
        same = lambda s: all((s.get(k, 0) or 0) == v for k, v in pins.items() if k != key)
        if not any(same(s) for _, s in clean):
            continue
        roll = Counter(s.get(key, 0) or 0 for _, s in clean if same(s)).most_common(1)[0][0]
        base_px = [p for p, s in clean if same(s) and (s.get(key, 0) or 0) == roll]
        base = median(base_px)
        by_val = defaultdict(list)
        # A finished copy is a price reference only if every OTHER stat is still inside the clean range for this item,
        # i.e. no other scroll family was used on it. DEF scrolls (Inter+) also add the partner DEF, so both are free.
        free = {key} | ({"wdef", "mdef"} if key in ("wdef", "mdef") else set())
        for p, s in done:
            if same(s) and all(rng.get(k2, (0, 0))[0] <= (v or 0) <= rng.get(k2, (0, 0))[1] for k2, v in s.items()
                   if k2 not in free and k2 != "slots"):
                by_val[s.get(key, 0) or 0].append(p)
        g = gains(slot, key)[tier]
        dist = binom(full, RATES[tier])
        outcomes, ev_val, ev_cons, covered, worst = [], 0.0, 0.0, 0.0, None
        known = sorted(v for v, ps in by_val.items() if len(ps) >= MIN_N)
        for k, pr in dist.items():
            if pr < 1e-6:
                continue
            target = roll + g * k
            ps = by_val.get(target, [])
            if len(ps) >= MIN_N:
                val, cons, src = median(ps), p25(ps), "sales"
                covered += pr
            else:
                lower = [v for v in known if v < target]
                if lower:
                    ps2 = by_val[lower[-1]]
                    val, cons, src = median(ps2), p25(ps2), f"floor from {lower[-1]}"
                else:
                    val, cons, src = None, None, "UNKNOWN"
            outcomes.append({"passes": k, "p": pr, "stat": target, "value": val, "p25": cons, "n": len(ps), "src": src})
        if base is None or sp["median"] is None or any(o["value"] is None for o in outcomes):
            ev = None
        else:
            cost = base + full * sp["median"]
            net = lambda v: v - math.floor(v * FEE)
            ev = sum(o["p"] * net(o["value"]) for o in outcomes) - cost
            ev_cons = sum(o["p"] * net(o["p25"]) for o in outcomes) - cost
            ev_m20 = sum(o["p"] * net(int(o["value"] * 0.8)) for o in outcomes) - cost
            p_loss = sum(o["p"] for o in outcomes if net(o["value"]) < cost)
            worst = min(net(o["value"]) for o in outcomes) - cost
            best = max(outcomes, key=lambda o: o["value"])
        top = outcomes[-1] if outcomes else None
        rows.append({
            "item_id": iid, "item": names.get(iid), "slot": slot, "slots": full, "key": key, "roll": roll,
            "scroll": sp["name"], "scroll_id": sp["item_id"], "tier": tier, "scroll_px": sp["median"], "scroll_n": sp["n"],
            "base_px": base, "base_n": len(base_px), "clean_per_wk": round(len(clean) / WEEKS, 1),
            "done_per_wk": round(len(done) / WEEKS, 1), "cost": (base + full * sp["median"]) if ev is not None else None,
            "ev": round(ev) if ev is not None else None,
            "ev_p25": round(ev_cons) if ev is not None else None,
            "ev_m20": round(ev_m20) if ev is not None else None,
            "p_loss": round(p_loss, 3) if ev is not None else None, "worst": worst,
            "coverage": round(covered, 3),
            "jackpot": {"stat": best["stat"], "p": round(best["p"], 4), "value": best["value"]} if ev is not None else None,
            "outcomes": outcomes,
            "main_n": max((o["n"] for o in outcomes if o["p"] == max(x["p"] for x in outcomes)), default=0),
            "main_per_wk": round(max((o["n"] for o in outcomes if o["p"] == max(x["p"] for x in outcomes)), default=0) / WEEKS, 1),
        })

for r in rows:
    if r["ev"] is None:
        r["label"], r["why"] = "UNKNOWN", "missing price (base, scroll or a result state)"
        continue
    why = []
    if r["coverage"] < 0.95:
        why.append(f"only {r['coverage']:.0%} of outcomes have their own sales")
    if r["p_loss"] > 0.25:
        why.append(f"{r['p_loss']:.0%} chance of a loss")
    if r["main_per_wk"] < 2:
        why.append(f"the likely result sells {r['main_per_wk']}/wk")
    if r["base_n"] < 5:
        why.append(f"clean base priced on {r['base_n']} sales")
    if r["scroll_n"] < 5:
        why.append(f"scroll priced on {r['scroll_n']} sales")
    if r["ev_p25"] is not None and r["ev_p25"] <= 0 < r["ev"]:
        why.append("profit disappears at the low (p25) sale price")
    r["label"] = "CALCULATED*" if not why else "GAMBLE"
    r["why"] = "; ".join(why) if why else "all outcomes priced from own sales; low loss chance"

OUT.mkdir(parents=True, exist_ok=True)
meta = {"window_utc": [time.strftime("%Y-%m-%d %H:%M", time.gmtime(START)), time.strftime("%Y-%m-%d %H:%M", time.gmtime(END))],
        "days": DAYS, "fee": FEE, "rates": RATES, "min_n": MIN_N, "unparsed_scrolls": unparsed,
        "note": "PRE-PATCH REFERENCE. CALCULATED* = would be a calculated play on pre-patch prices; needs post-patch confirmation."}
(OUT / f"scroll_plays_{DAYS}d.json").write_text(json.dumps({"meta": meta, "rows": rows}, indent=1))
ok = [r for r in rows if r["ev"] is not None]
print(f"window {meta['window_utc']}  scroll families priced {len(scroll_price)}  unparsed {len(unparsed)}")
print(f"plays {len(rows)}  priced {len(ok)}  calculated* {sum(r['label']=='CALCULATED*' for r in rows)}  "
      f"positive EV {sum(r['ev']>0 for r in ok)}")
