from pathlib import Path

# --- trend_calls.py ---
p = Path("/workspace/maple/flip-scout/trend_calls.py")
s = p.read_text()
if "import os" not in s.split("import research_rules")[0]:
    s = s.replace("import json\n", "import json\nimport os\n", 1)

old = '''PATCH_SPEND_SHARE = 0.25  # holds that run past the next patch: at most 25% of cash in total'''
new = '''PATCH_SPEND_SHARE = 0.25  # holds that run past the next patch: at most 25% of cash in total
# Ryan 2026-12-07 19:14: "go, turn dip buys on". DIP_BUYS default ON; other types stay behind TREND_BUYS (default off).
DIP_BUYS = os.environ.get("DIP_BUYS", "1") != "0"
TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"'''
assert old in s
s = s.replace(old, new, 1)

old = '''def load_hit_rates():
    try:
        return json.loads(BACKTEST_FILE.read_text()).get("by_type", {})
    except Exception:
        return {}'''
new = '''def load_hit_rates():
    """Prefer the full-history thin-filter-on sweep (trend-work/full-backtest.json); fall back to the 14d file."""
    full = HERE / "trend-work" / "full-backtest.json"
    try:
        d = json.loads(full.read_text())["sweep"]["20"]
        return {k: dict(n=v["all"]["n"], profit=v["all"]["net"], hit_rate=v["all"]["hit"],
                        wins=v["all"].get("wins"), net_after_slot=v["all"].get("net_after_slot"))
                for k, v in d.items()}
    except Exception:
        pass
    try:
        return json.loads(BACKTEST_FILE.read_text()).get("by_type", {})
    except Exception:
        return {}'''
assert old in s
s = s.replace(old, new, 1)

old = '''    on = kind in TYPES and enabled(kind, rates)'''
new = '''    on = type_enabled(kind, rates)'''
assert old in s
s = s.replace(old, new, 1)

old = '''def enabled(kind, rates=None):
    r = (rates if rates is not None else load_hit_rates()).get(kind) or {}
    return bool(r.get("n", 0) >= 10 and r.get("profit", 0) > 0)'''
new = '''def enabled(kind, rates=None):
    r = (rates if rates is not None else load_hit_rates()).get(kind) or {}
    return bool(r.get("n", 0) >= 10 and r.get("profit", 0) > 0)


def type_enabled(kind, rates=None, dip_buys=None, trend_buys=None):
    """DIP_BUY follows DIP_BUYS (default on, Ryan 19:14). Other types need TREND_BUYS and a passing backtest."""
    if dip_buys is None:
        dip_buys = DIP_BUYS
    if trend_buys is None:
        trend_buys = TREND_BUYS
    if kind == "DIP_BUY":
        return bool(dip_buys)
    return bool(trend_buys and kind in TYPES and enabled(kind, rates))'''
assert old in s
s = s.replace(old, new, 1)

old = '''def scan_buys(mk, cash, ps=None, excluded=(), no_buy_re=None, limit=15, rates=None, thin_filter=None):'''
new = '''def scan_buys(mk, cash, ps=None, excluded=(), no_buy_re=None, limit=15, rates=None, thin_filter=None,
             dip_buys=None, trend_buys=None):'''
assert old in s
s = s.replace(old, new, 1)

old = '''    if thin_filter is None:
        thin_filter = rr.THIN_FILTER'''
new = '''    if dip_buys is None:
        dip_buys = DIP_BUYS
    if trend_buys is None:
        trend_buys = TREND_BUYS
    if thin_filter is None:
        thin_filter = rr.THIN_FILTER'''
assert old in s
s = s.replace(old, new, 1)

old = '''    for c in buys:
        if not c["active"]:
            continue'''
new = '''    for c in buys:
        if not type_enabled(c["call"], rates, dip_buys=dip_buys, trend_buys=trend_buys):
            continue'''
assert old in s
s = s.replace(old, new, 1)

old = '''def section(picks, calls, hold_rows, rates=None):
    """Markdown lines for plan_build (TREND_BUYS=1)."""
    rates = rates if rates is not None else load_hit_rates()
    L = ["## (t) Trend calls (trend_calls.py; half-momentum projection, 3% floored fee, thin <20/day max 1 unit and 5% cash, "
         "holds past Dec 9 capped at 25% of cash)"]
    L.append("Backtest per type (14d, flat items, buy at lowest live ask, sell at a price that cleared): "
             + "; ".join(f"{k} {'ON' if enabled(k, rates) else 'OFF'} n={(rates.get(k) or {}).get('n', 0)} "
                         f"hit {(rates.get(k) or {}).get('hit_rate')} profit {(rates.get(k) or {}).get('profit', 0):+,}" for k in TYPES))
    L.append("")
    L.append("**Buy picks** (Ryan clicks each; confirm the ask is still live):")
    for c in picks:
        L.append(f"- {c['name']}{' (' + c['stats'] + ')' if c.get('stats') else ''} @ {c['ask']:,} ({c.get('where') or ''}): {c['line']}"
                 + (f" [{'; '.join(c['caps'])}]" if c["caps"] else ""))
    if not picks:
        L.append("- none (no active type has a positive-EV ask right now)")
    skip_fall = sum(1 for c in calls if c["call"] == "SKIP_FALLING")
    watch = [c for c in calls if c["call"] == "WATCH_BOTTOM"][:5]
    L.append(f"Skipped as falling: {skip_fall}. Watch (bottoming): " + (", ".join(c["name"] for c in watch) or "none"))
    L.append("")
    L.append("**Holdings**:")
    for r in hold_rows:
        h = holding_call(r.get("trend"))
        bt = h.get("backtest") or {}
        L.append(f"- {r['name']}: {h['call']} — {h['when']}. {h['signal']}. EV {h.get('ev') or 0:,} after fee; "
                 f"backtest hit {bt.get('hit_rate')} (n={bt.get('n')})")
    return L'''
new = '''def section(picks, calls, hold_rows, rates=None, dip_only=False):
    """Markdown lines for plan_build. dip_only=True (DIP_BUYS default): dip picks only, no other types, no holdings."""
    rates = rates if rates is not None else load_hit_rates()
    shown = [c for c in picks if c["call"] == "DIP_BUY"] if dip_only else list(picks)
    L = ["## (t) Dip-buy picks (trend_calls.py; Ryan 19:14: dip buys ON, thin filter ON; other trend types OFF)"]
    if not dip_only:
        L[0] = ("## (t) Trend calls (trend_calls.py; half-momentum projection, 3% floored fee, thin <20/day excluded, "
                "holds past Dec 9 capped at 25% of cash)")
    hr = rates.get("DIP_BUY") or {}
    L.append("DIP_BUY ON (full-history backtest, thin filter on): "
             f"n={hr.get('n', 0)}, hit {hr.get('hit_rate')}, net {hr.get('profit', 0):+,} after 3% fee"
             + (f", {hr.get('net_after_slot'):+,} after slot cost" if hr.get("net_after_slot") is not None else "")
             + ". BUY-TO-HOLD, BUY_FLIP, ACCUMULATE, EVENT_PRE are OFF. "
             "Thin items (<20 sales/day) excluded. Holds that run past Dec 9 share at most 25% of cash. "
             "Ryan clicks every buy; confirm the ask is still live.")
    L.append("")
    L.append("**Dip picks**:")
    for c in shown:
        L.append(f"- {c['name']}{' (' + c['stats'] + ')' if c.get('stats') else ''} @ {c['ask']:,} ({c.get('where') or ''}): {c['line']}"
                 + (f" [{'; '.join(c['caps'])}]" if c["caps"] else ""))
    if not shown:
        L.append("- none (no DIP_BUY ask clears the rules right now)")
    if not dip_only:
        skip_fall = sum(1 for c in calls if c["call"] == "SKIP_FALLING")
        watch = [c for c in calls if c["call"] == "WATCH_BOTTOM"][:5]
        L.append(f"Skipped as falling: {skip_fall}. Watch (bottoming): " + (", ".join(c["name"] for c in watch) or "none"))
        L.append("")
        L.append("**Holdings**:")
        for r in hold_rows:
            h = holding_call(r.get("trend"))
            bt = h.get("backtest") or {}
            L.append(f"- {r['name']}: {h['call']} — {h['when']}. {h['signal']}. EV {h.get('ev') or 0:,} after fee; "
                     f"backtest hit {bt.get('hit_rate')} (n={bt.get('n')})")
    return L'''
assert old in s, "section() block mismatch"
s = s.replace(old, new, 1)
p.write_text(s)
print("trend_calls ok")

# --- plan_build.py ---
p = Path("/workspace/maple/flip-scout/plan_build.py")
s = p.read_text()
old = '''TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"   # single switch for the trend buy/holdings section (trend_calls.py); off until Ryan sees the backtest'''
new = '''DIP_BUYS = os.environ.get("DIP_BUYS", "1") != "0"   # Ryan 2026-12-07 19:14: "go, turn dip buys on"; DIP_BUYS=0 / --no-dip-buys turns it off
TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"   # other trend types + holdings section; still off'''
assert old in s
s = s.replace(old, new, 1)

old = '''    ap.add_argument("--trend-buys", action="store_true", help="add trend buy picks + holdings calls (same as TREND_BUYS=1)")
    a = ap.parse_args()
    trend_buys = TREND_BUYS or a.trend_buys'''
new = '''    ap.add_argument("--trend-buys", action="store_true", help="add other trend buy types + holdings (same as TREND_BUYS=1)")
    ap.add_argument("--no-dip-buys", action="store_true", help="turn off dip-buy picks (same as DIP_BUYS=0)")
    a = ap.parse_args()
    trend_buys = TREND_BUYS or a.trend_buys
    dip_buys = DIP_BUYS and not a.no_dip_buys'''
assert old in s
s = s.replace(old, new, 1)

old = '''    # Trend buy calls are scanned every run: DIP_BUY calls are always logged as paper calls (paper=true, no buy-list
    # change; Ryan 18:47 "when will it have 10?"); the section and live logging only with TREND_BUYS=1 / --trend-buys.
    t_calls = []
    try:
        import trend_calls as TC
        import trend as _T
        t_picks, t_calls = TC.scan_buys(mk, left, ps, excluded=EXCLUDED_ITEM_IDS, no_buy_re=NO_BUY_NAME)
        if trend_buys:
            L.extend(TC.section(t_picks, t_calls, res["rows"]))
            w("")
    except Exception as e:
        if trend_buys:
            w(f"## (t) Trend calls: error {e}")
            w("")
        print(f"trend buy scan error: {e}")'''
new = '''    # Dip picks are in the plan by default (DIP_BUYS, Ryan 19:14). Other trend types stay behind TREND_BUYS.
    t_calls, t_picks = [], []
    try:
        import trend_calls as TC
        import trend as _T
        t_picks, t_calls = TC.scan_buys(mk, left, ps, excluded=EXCLUDED_ITEM_IDS, no_buy_re=NO_BUY_NAME,
                                        dip_buys=dip_buys, trend_buys=trend_buys)
        if dip_buys or trend_buys:
            L.extend(TC.section(t_picks, t_calls, res["rows"], dip_only=dip_buys and not trend_buys))
            w("")
    except Exception as e:
        if dip_buys or trend_buys:
            w(f"## (t) Dip-buy picks: error {e}")
            w("")
        print(f"trend buy scan error: {e}")'''
assert old in s
s = s.replace(old, new, 1)

old = '''        n_paper = 0
        for c in t_calls:
            if c["call"] == "DIP_BUY":
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=True), source="plan_build_paper_dip")
                n_paper += 1
            elif trend_buys and c["call"] in TC.TYPES:
                _T.log_prediction(dict(c, list_price=c.get("target_price")), source="plan_build_buys")
        print(f"paper DIP_BUY calls logged: {n_paper} (thin filter {'on' if rr.THIN_FILTER else 'off'}; "
              f"{sum(1 for c in t_calls if c.get('thin_filtered') == 'DIP_BUY')} dip calls dropped as thin)")'''
new = '''        n_live = n_paper = 0
        live_ids = {id(c) for c in t_picks if c.get("call") == "DIP_BUY"}
        for c in t_calls:
            if c["call"] == "DIP_BUY":
                is_live = dip_buys and id(c) in live_ids
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=not is_live, live=is_live),
                                  source="plan_build_dip" if is_live else "plan_build_paper_dip")
                n_live += int(is_live)
                n_paper += int(not is_live)
            elif trend_buys and c["call"] in TC.TYPES:
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=False, live=True), source="plan_build_buys")
        print(f"DIP_BUY logged: {n_live} live, {n_paper} paper (thin filter {'on' if rr.THIN_FILTER else 'off'}; "
              f"{sum(1 for c in t_calls if c.get('thin_filtered') == 'DIP_BUY')} dip calls dropped as thin)")'''
assert old in s
s = s.replace(old, new, 1)
p.write_text(s)
print("plan_build ok")

# --- score_predictions.py ---
p = Path("/workspace/maple/flip-scout/score_predictions.py")
s = p.read_text()
old = '''        out.update(status="scored", cleared_48h=hit, paper=bool(rec.get("paper")), buy_profit=(rr.store_net(sell) - rec["ask"]) if sell else None)'''
new = '''        out.update(status="scored", cleared_48h=hit, paper=bool(rec.get("paper")), live=bool(rec.get("live")),
                   buy_profit=(rr.store_net(sell) - rec["ask"]) if sell else None)'''
assert old in s
s = s.replace(old, new, 1)
old = '''        pp = [r["buy_profit"] for r in sc if r.get("paper") and r.get("buy_profit") is not None]
        if pp:
            print(f"paper DIP_BUY calls: {len(pp)} scored, profit {sum(pp):+,}, hit {sum(x > 0 for x in pp)}/{len(pp)}")
        bp = [r["buy_profit"] for r in sc if r.get("buy_profit") is not None]
        if bp:
            print(f"buy calls: {len(bp)} scored, profit {sum(bp):+,}, hit {sum(x > 0 for x in bp)}/{len(bp)}")'''
new = '''        for label, pred in (("live", lambda r: r.get("live") and not r.get("paper")),
                            ("paper", lambda r: r.get("paper"))):
            xs = [r["buy_profit"] for r in sc if pred(r) and r.get("buy_profit") is not None]
            if xs:
                print(f"{label} DIP_BUY calls: {len(xs)} scored, profit {sum(xs):+,}, hit {sum(x > 0 for x in xs)}/{len(xs)}")
        bp = [r["buy_profit"] for r in sc if r.get("buy_profit") is not None]
        if bp:
            print(f"all buy calls: {len(bp)} scored, profit {sum(bp):+,}, hit {sum(x > 0 for x in bp)}/{len(bp)}")'''
assert old in s
s = s.replace(old, new, 1)
p.write_text(s)
print("score_predictions ok")
