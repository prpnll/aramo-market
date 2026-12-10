#!/usr/bin/env python3
"""Once-nightly 24h relist sheet (CoS 2026-12-06 18:58 CET; Ryan 16:03: relists once before bed, shop up ~24h).

Prices come from relist_sheet.build() with RELIST_HORIZON_H=24 (research_rules.session_horizon_hours override):
list = p75 ceiling walked down only as far as hours_to_clear <= 24h, then max(that, clean 24h median, break-even).
Pins (relist-overrides.json) are kept as-is and only flagged. Read-only on market.db and ledger.
Usage: python3 relist_24h.py [--out relist-sheet-2026-12-06.md] [--plan-block plan-block.md] [--json rows24.json]
"""
import os, sys, json, argparse
os.environ["RELIST_HORIZON_H"] = "24"
from pathlib import Path
from datetime import datetime
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import relist_sheet as rs, research_rules as rr

HORIZON = 24.0
RING_PRICE = 3_499_999
LBL = {"wdef": "W.DEF", "watk": "W.ATK", "mdef": "M.DEF", "matk": "MATK", "luk": "LUK", "int": "INT", "str": "STR", "dex": "DEX",
       "hp": "HP", "crit_rate": "Crit", "crit_damage": "Crit Dmg"}
ORDER = ["str", "dex", "int", "luk", "hp", "watk", "matk", "wdef", "mdef", "crit_rate", "crit_damage"]
N = lambda x: "—" if x is None else f"{int(x):,}"

def label(r):
    st = dict(r["key"]) if isinstance(r.get("key"), dict) and r["key"] else dict(r["known"])
    ks = [k for k in ORDER if k in st] + [k for k in st if k not in ORDER]
    bits = [f"{LBL.get(k, k)} {st[k]}" for k in ks]
    if r["cat"] in ("equips", "weapons") and r.get("slots"):
        bits.append(f"{r['slots']} slots")
    return r["name"] + (f" ({', '.join(bits)})" if bits else "")

def hrs(h):
    return rr.hrs_txt(h) if h is not None and h == h else "n/a"

def analyse(r):
    clear = r["clear_h"]
    typ = r["typical24"]
    fl = []
    if r.get("flag"): fl.append(r["flag"])
    thin = typ is None
    if thin and not any("THIN" in f for f in fl):
        fl.append("THIN: no clean 24h median")
    if r["floor_bound"] == "pin":
        fl.append("pin")
        if typ is not None and r["list"] < typ:
            fl.append(f"PIN BELOW CLEAN MEDIAN ({N(r['list'])} < {N(typ)}), pin kept")
    elif r["floor_bound"] == "typical":
        fl.append(f"raised to clean 24h median {N(typ)}")
    elif r["floor_bound"] == "break-even":
        fl.append("at break-even")
    if typ is not None and r["break_even"] and r["break_even"] > typ:
        fl.append(f"BREAK-EVEN ABOVE MEDIAN ({N(r['break_even'])} > {N(typ)}): listed at break-even")
    if clear is not None and clear == clear and clear > HORIZON:
        fl.append(f"SLOW: {hrs(clear)} to clear (>24h)")
    if r["wall_h"] and r["wall_h"] > HORIZON:
        fl.append("THICK WALL")
    if r.get("patch"): fl.append(r["patch"])
    o = r.get("onerule") or {}
    op = o.get("price") if isinstance(o, dict) else None
    if op and not r["pinned"] and op > r["list"] * 1.03 and "slow seller" not in (o.get("reason") or ""):
        fl.append(f"one-rule alt {N(op)} (24h sales at/above it)")
    for f in r.get("flags") or []:
        fl.append(f)
    return fl

def exp24(r):
    c = r["clear_h"]
    if c is None or c != c or c <= 0: return r["net"] or 0
    return (r["net"] or 0) * min(1.0, HORIZON / c) * r["qty"] / max(1, r["qty"])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None); ap.add_argument("--plan-block", default=None); ap.add_argument("--json", default=None)
    a = ap.parse_args()
    mk, pricer = rs.setup(30)
    res = rs.build(mk, pricer)
    now = datetime.fromtimestamp(mk.now, rr.BERLIN)
    units = []   # one record per slot/unit
    for r in res["rows"]:
        r["_fl"] = analyse(r); r["_exp"] = exp24(r)
        units.append(r)
    stackable = lambda r: (r["cat"] not in ("equips", "weapons")) and rr.is_stackable(r["iid"], r["cat"])
    slot_of = lambda r: 1 if stackable(r) else r["qty"]
    # fill 23 slots (ring reserved): rank by expected 24h net per slot, drop the lowest
    ranked = sorted(res["rows"], key=lambda r: -(r["_exp"] / max(1, slot_of(r))))
    cap, shop, held, used = 23, [], [], 0
    for r in ranked:
        if used + slot_of(r) <= cap: shop.append(r); used += slot_of(r)
        else: held.append(r)
    shop.sort(key=lambda r: -r["list"])
    L = []; w = L.append
    w(f"# Relist sheet, once-nightly 24h cadence — {now:%Y-%m-%d %H:%M} CET (re-priced 18:58 request)")
    w("**Cadence:** Ryan relists ONCE, before bed; the shop then stays up ~24 h (Ryan 16:03). No 09:00 / 15:00 / 21:00 pushes. Horizon for every line = **24 h**. Order the 24 lines below by price, highest first, when you reopen.")
    w(f"Read-only: ledger.csv flip rows, market.db (asks seen in the last 30 min; dirty/typo asks dropped), patch_dates.json, relist-overrides.json pins. Prices rebuilt with RELIST_HORIZON_H=24 (`relist_24h.py`).")
    w("")
    w("**Rule per line:** list = highest price whose hours-to-clear ≤ 24 h ((clean live asks ≤ price + our qty) / exact-copy sales per day × 24), starting from the exact-copy p75 ceiling (3h n≥5, else 6h, else 24h) and walking down 1-under live asks only as far as needed; then floored at the clean 24 h exact-stat median (deduped, 3+ sellers, no single-seller majority) and at break-even after the floored 3% fee (store_net(g) = g − floor(g×0.03)). Never capped at the median, never undercut below those floors. If break-even > median, list at break-even and FLAG. No clean median = THIN, break-even only. Pins are kept; a pin below the clean median is flagged, not changed. Ring is reserved at 3,499,999 (Ryan's price). Kumbi / Mokbi and the personal 38 W.ATK 0-slot Steel Avarice never listed.")
    w(f"**Patch:** next patch 2026-12-09 (Hearth and Hollow): the 24 h shop ends before it; anything unsold after tonight's relist should be re-priced after the patch.")
    w("")
    w("## Shop (24/24 slots), highest price first")
    w("| # | Item (stats) | Qty | **List** | Clean 24h median (n, sellers) | Break-even | Hours to clear (24h) | Net each | Exp. 24h net/slot | Flags |")
    w("|---:|---|---:|---:|---|---:|---|---:|---:|---|")
    k = 1
    w(f"| {k} | Ink-and-Wash Thought Bubble Ring (1112227) | 1 | **{N(RING_PRICE)}** | reserved, Ryan's price | — | — | {N(rr.store_net(RING_PRICE))} | — | reserved slot, not priced by this sheet |"); k += 1
    lines_for_plan = [("Ink-and-Wash Thought Bubble Ring", 1, RING_PRICE, "Ryan's price, reserved slot")]
    changed = []
    for r in shop:
        copies = 1 if stackable(r) else r["qty"]
        for c in range(copies):
            q = r["qty"] if stackable(r) else 1
            typ = r["typical24"]
            med = f"{N(typ)} (n={r['n24_deduped']}, {r['n24_sellers']} sellers)" if typ is not None else f"none clean (n={r['n24_deduped'] or 0}, {r['n24_sellers'] or 0} sellers) THIN"
            be = N(r["break_even"]) if r["break_even"] else "0 (no cost)"
            w(f"| {k} | {label(r)}{' (stack)' if stackable(r) and r['qty']>1 else ''} | {q} | **{N(r['list'])}** | {med} | {be} | {hrs(r['clear_h'])}{' (pair)' if r['qty']>1 and not stackable(r) else ''} | {N(r['net'])} | {N(r['_exp'])} | {'; '.join(r['_fl']) or '—'} |")
            lines_for_plan.append((label(r), q, r["list"], "; ".join(f for f in r["_fl"] if any(t in f for t in ("BREAK-EVEN", "PIN BELOW", "THIN", "SLOW", "THICK", "one-rule")))))
            k += 1
    assert k - 1 == 24, k - 1
    w("")
    w("## Held back")
    for r in held:
        w(f"- {label(r)} x{r['qty']}: pin/list {N(r['list'])}, net {N(r['net'])}, clears in {hrs(r['clear_h'])}, expected 24h net per slot {N(r['_exp'])}; lowest value per slot of the 24 (shop's lowest is {N(min(s['_exp'] for s in shop))}). List it in the first slot that frees up after a sale.")
    if not held: w("- Nothing held back.")
    w("")
    if res.get("flagged"):
        w(""); w("## FLAGGED: not priced, not on this list (phantom-copy guard)")
    for f in res.get("flagged") or []:
        w(f"- {f['name']} {f['known']} / {f['slots']} slots x{f['qty']} ({f['source']} row): {f['reason']}")
    w("")
    w("## Flags summary")
    for r in shop + held:
        for f in r["_fl"]:
            if f.startswith(("BREAK-EVEN", "PIN BELOW")):
                w(f"- {label(r)}: {f}")
    out = a.out or str(HERE / f"relist-sheet-{now:%Y-%m-%d}.md")
    Path(out).write_text("\n".join(L) + "\n")
    if a.plan_block:
        P = []
        P.append(f"## Ready-to-click steps (once-nightly relist, before bed): sell only, no buys")
        P.append("Buys are paused: Ryan is only selling current holdings. Relist once before bed; the shop stays up ~24 h (Ryan 16:03), so there are no 09:00 / 15:00 / 21:00 pushes. Close the shop and reopen it with these items, highest price first (all 24 slots used). Prices are for a 24 h horizon and sit at or above the clean 24 h median and break-even; full table in `relist-sheet-2026-12-06.md`:")
        for i, (nm, q, px, fl) in enumerate(lines_for_plan, 1):
            P.append(f"{i}. {nm}: x{q} @ **{px:,}**" + (f" ({fl})" if fl else ""))
        for r in held:
            P.append(f"Held back (no slot left): {label(r)} x{r['qty']}, pin {N(r['list'])}. Lowest net per slot (expected 24h net {N(r['_exp'])}, ~{hrs(r['clear_h'])} to clear). List it in the first free slot after a sale.")
        P.append("Never list: Kumbi / Mokbi Throwing-Stars, the personal 38 W.ATK 0-slot Steel Avarice, or crafting materials. Trim stock before the Dec 9 patch.")
        Path(a.plan_block).write_text("\n".join(P) + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps([{k: v for k, v in r.items() if k not in ("lines",)} for r in res["rows"]], default=str, indent=1))
    print("slots", k - 1, "held", [label(r) for r in held], "out", out)

if __name__ == "__main__":
    main()
