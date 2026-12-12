"""Scroll routes v2: the best tier before every slot, with stop-and-sell, from any clean starting roll.

PRE-PATCH REFERENCE ONLY (same rule as scroll_plays.py).

For each base item, scroll family (one stat) and clean starting roll:
  state = (slots left, stat value now). Before each slot choose: sell now, or use a Lesser / Intermediate / Greater.
  V(s, x) = max( sell(s, x), max_tier[ -scroll_price + p*V(s-1, x+gain) + (1-p)*V(s-1, x) ] );  V(0, x) = sell(0, x)
  sell(s, x) = median sale (minus the 3% fee) of copies with s slots left, this stat at x, every other stat in its clean
  range. Mid-route states need MIN_MID sales to be a sell option; at 0 slots a state with too few sales borrows the next
  lower state's price (flagged).
The start is bought at the median clean price for that roll. The policy is risk-neutral (expected value); the exact
outcome distribution of the chosen policy is enumerated to give P(loss), worst case and a low-price (p25) check.

Run: python3 -I analysis/scroll_routes.py   (DAYS env, default 14) -> analysis/out/scroll_routes_{DAYS}d.json
"""
import json, math, os, sqlite3, statistics as st, sys, time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scroll_plays as sp  # reuses scroll parsing, slot tables, gains   (runs its scan once on import; cheap)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "out"
DAYS = int(os.environ.get("DAYS", "14"))
FEE = 0.03
MIN_END = 3
MIN_MID = 5
MIN_SCROLL = 3
MIN_START = 5
RATES = sp.RATES

net = lambda v: v - math.floor(v * FEE)


def med(xs):
    return int(st.median(xs)) if xs else None


def p25(xs):
    s = sorted(xs)
    return int(s[max(0, math.ceil(0.25 * len(s)) - 1)]) if s else None


con = sqlite3.connect(f"file:{sp.DB}?mode=ro", uri=True)
END = con.execute("SELECT max(sold_at) FROM sales").fetchone()[0]
START = max(END - DAYS * 86400, int(os.environ.get("SINCE", "0")))  # SINCE: post-patch runs start at the patch
WEEKS = (END - START) / (7 * 86400)
names = dict(con.execute("SELECT item_id, name FROM items"))

# scroll prices for this window, (slot, key, tier) -> (price, n, name)
scroll = {}
for (slot, key, tier), info in sp.scroll_price.items():
    px = [r[0] for r in con.execute("SELECT unit_price FROM sales WHERE item_id=? AND sold_at BETWEEN ? AND ? AND unit_price>0",
                                     (info["item_id"], START, END))]
    if len(px) >= MIN_SCROLL:
        scroll[(slot, key, tier)] = (med(px), len(px), info["name"])

routes, ladders = [], []
for iid, name in con.execute("SELECT item_id, name FROM items WHERE item_id BETWEEN 1000000 AND 1499999").fetchall():
    slot = sp.SLOT_OF_PREFIX.get(iid // 10000)
    if not slot:
        continue
    full = sp.FULL_SLOTS[slot]
    sales = [(p, json.loads(s), sl) for p, s, sl in sp.drop_unknown(iid, con.execute(
        "SELECT unit_price, stats, slots FROM sales WHERE item_id=? AND sold_at BETWEEN ? AND ? "
        "AND stats IS NOT NULL AND slots IS NOT NULL AND unit_price>0", (iid, START, END)).fetchall())]
    clean = [(p, s) for p, s, sl in sales if sl == full]
    if len(clean) < 5:
        continue
    rng = {}
    for _, s in clean:
        for k2, v in s.items():
            lo, hi = rng.get(k2, (v or 0, v or 0))
            rng[k2] = (min(lo, v or 0), max(hi, v or 0))
    for k2 in rng:
        if any(k2 not in s for _, s in clean):
            rng[k2] = (min(0, rng[k2][0]), rng[k2][1])

    pins = sp.crit_pins(iid, sales, full)
    keys = sorted({k for (s_, k, t) in scroll if s_ == slot})
    for key in keys:
        tiers = {t: scroll[(slot, key, t)] for t in RATES if (slot, key, t) in scroll}
        if not tiers:
            continue
        g = sp.gains(slot, key)
        free = {key} | ({"wdef", "mdef"} if key in ("wdef", "mdef") else set())
        book = defaultdict(list)   # (slots_left, x) -> prices
        fixed = {k: v for k, v in pins.items() if k != key}
        same = lambda s: all((s.get(k, 0) or 0) == v for k, v in fixed.items())
        for p, s, sl in sales:
            if same(s) and all(rng.get(k2, (0, 0))[0] <= (v or 0) <= rng.get(k2, (0, 0))[1] for k2, v in s.items() if k2 not in free and k2 != "slots"):
                book[(sl, s.get(key, 0) or 0)].append(p)

        # ---- clean roll ladder for this stat
        by_roll = defaultdict(list)
        for p, s in clean:
            if same(s):
                by_roll[s.get(key, 0) or 0].append(p)
        if not by_roll:
            continue
        usual = Counter({r: len(v) for r, v in by_roll.items()}).most_common(1)[0][0]
        lad = [{"roll": r, "n": len(v), "per_wk": round(len(v) / WEEKS, 1), "median": med(v), "p25": p25(v)}
               for r, v in sorted(by_roll.items()) if len(v) >= 3]
        if len(lad) >= 2:
            ladders.append({"item_id": iid, "item": name, "slot": slot, "key": key, "usual": usual, "rolls": lad})

        end_known = sorted(x for (sl, x), v in book.items() if sl == 0 and len(v) >= MIN_END)

        def sell(s, x, which=med):
            v = book.get((s, x), [])
            if s == 0:
                if len(v) >= MIN_END:
                    return net(which(v)), "sales"
                lower = [y for y in end_known if y < x]
                if lower:
                    return net(which(book[(0, lower[-1])])), f"floor from {lower[-1]}"
                return None, None
            if len(v) >= MIN_MID:
                return net(which(v)), "sales"
            return None, None

        @lru_cache(None)
        def V(s, x):
            best = sell(s, x)[0]
            act = "sell" if best is not None else None
            if s > 0:
                for t, (price, n, _) in tiers.items():
                    a, b = V(s - 1, x + g[t])[0], V(s - 1, x)[0]
                    if a is None or (RATES[t] < 1 and b is None):
                        continue
                    val = -price + RATES[t] * a + (1 - RATES[t]) * (b or 0)
                    if best is None or val > best:
                        best, act = val, t
            return best, act

        for r in lad:
            x0 = r["roll"]
            if r["n"] < MIN_START:
                continue
            ev_end, first = V(full, x0)
            if ev_end is None or first in (None, "sell"):
                continue
            buy = r["median"]
            # enumerate outcomes under the policy
            dist = {(full, x0, 0, False): 1.0}   # (slots, x, scroll spend, borrowed) -> prob
            finals, steps = [], []
            while dist:
                nxt = defaultdict(float)
                for (s, x, spent, bor), pr in dist.items():
                    v, act = V(s, x)
                    if act == "sell" or s == 0 or act is None:
                        val, src = sell(s, x)
                        lo, _ = sell(s, x, p25)
                        finals.append({"slots": s, "x": x, "p": pr, "net": val, "net_p25": lo, "spent": spent,
                                       "borrowed": bor or (src or "").startswith("floor")})
                        continue
                    price = tiers[act][0]
                    p = RATES[act]
                    nxt[(s - 1, x + g[act], spent + price, bor)] += pr * p
                    if p < 1:
                        nxt[(s - 1, x, spent + price, bor)] += pr * (1 - p)
                dist = nxt
            profit = sum(f["p"] * (f["net"] - f["spent"]) for f in finals) - buy
            profit_lo = sum(f["p"] * ((f["net_p25"] or f["net"]) - f["spent"]) for f in finals) - buy
            p_loss = sum(f["p"] for f in finals if f["net"] - f["spent"] < buy)
            worst = min(f["net"] - f["spent"] for f in finals) - buy
            max_cash = buy + max(f["spent"] for f in finals)
            borrowed = sum(f["p"] for f in finals if f["borrowed"])
            # the plan as text: first action from the start, then the policy table along the likely path
            plan, s, x = [], full, x0
            while s > 0:
                act = V(s, x)[1]
                if act in (None, "sell"):
                    plan.append("sell")
                    break
                plan.append(act[0])          # L / I / G
                x = x + g[act] if RATES[act] == 1 or RATES[act] >= 0.5 else x
                s -= 1
            if not plan or plan[-1] != "sell":
                plan.append("sell")
            likely = max(finals, key=lambda f: f["p"])
            routes.append({
                "item_id": iid, "item": name, "slot": slot, "slots": full, "key": key, "start_roll": x0,
                "usual_roll": usual, "buy": buy, "buy_n": r["n"], "family": key, "pins": fixed,
                "scrolls": {t: {"price": v[0], "n": v[1], "name": v[2]} for t, v in tiers.items()},
                "first_action": first, "plan_likely_path": "-".join(plan),
                "ev": round(profit), "ev_p25": round(profit_lo), "p_loss": round(p_loss, 3), "worst": worst,
                "max_cash": max_cash, "borrowed_p": round(borrowed, 3),
                "likely_end": {"slots": likely["slots"], "x": likely["x"], "p": round(likely["p"], 3),
                               "per_wk": round(len(book.get((likely["slots"], likely["x"]), [])) / WEEKS, 1)},
                "jackpot": max(({"x": f["x"], "p": round(f["p"], 4), "net": f["net"]} for f in finals), key=lambda j: j["net"]),
            })

for r in routes:
    why = []
    if r["borrowed_p"] > 0.05:
        why.append(f"{r['borrowed_p']:.0%} of outcomes priced from a lower state")
    if r["p_loss"] > 0.25:
        why.append(f"{r['p_loss']:.0%} chance of a loss")
    if r["ev_p25"] <= 0:
        why.append("no profit at the low (p25) price")
    if r["likely_end"]["per_wk"] < 2:
        why.append(f"the likely result sells {r['likely_end']['per_wk']}/wk")
    if r["buy_n"] < 5:
        why.append(f"start priced on {r['buy_n']} sales")
    r["label"] = "CALCULATED*" if not why else "GAMBLE"
    r["why"] = "; ".join(why) or "low loss chance, profitable at the low price, result sells weekly"

OUT.mkdir(parents=True, exist_ok=True)
meta = {"window_utc": [time.strftime("%Y-%m-%d %H:%M", time.gmtime(START)), time.strftime("%Y-%m-%d %H:%M", time.gmtime(END))],
        "days": DAYS, "note": "PRE-PATCH REFERENCE. CALCULATED* needs post-patch confirmation."}
(OUT / f"scroll_routes_{DAYS}d.json").write_text(json.dumps({"meta": meta, "routes": routes, "ladders": ladders}, indent=1))
print(f"window {meta['window_utc']} routes {len(routes)} positive {sum(r['ev']>0 for r in routes)} "
      f"calculated* {sum(r['label']=='CALCULATED*' for r in routes)} ladders {len(ladders)}")
