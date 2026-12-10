import re
p='/workspace/maple/flip-scout/trend_calls.py'
s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a,s.count(a))
    s=s.replace(a,b)
rep('TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"\n',
'''TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"
# Ryan 2026-12-07 19:58: "go, turn buy-and-hold on with the 20/day cutoff". HOLD_BUYS default ON; HOLD_BUYS=0 / --no-hold-buys turns it off.
# It gates BUY_TO_HOLD picks and the holdings block (what is held, HOLD / SELL NOW / CUT). Flip-on-trend, accumulate, pre-patch stay behind TREND_BUYS.
HOLD_BUYS = os.environ.get("HOLD_BUYS", "1") != "0"
# Sizing: all hold picks together <= 25% of cash; dips + holds together <= 50% of cash (cash = what is left after section (a)).
HOLD_SPEND_SHARE = 0.25
DIPHOLD_SPEND_SHARE = 0.50
''')
rep('''def type_enabled(kind, rates=None, dip_buys=None, trend_buys=None):
    """DIP_BUY follows DIP_BUYS (default on, Ryan 19:14). Other types need TREND_BUYS and a passing backtest."""
    if dip_buys is None:
        dip_buys = DIP_BUYS
    if trend_buys is None:
        trend_buys = TREND_BUYS
    if kind == "DIP_BUY":
        return bool(dip_buys)
''','''def type_enabled(kind, rates=None, dip_buys=None, trend_buys=None, hold_buys=None):
    """DIP_BUY follows DIP_BUYS (default on, Ryan 19:14). BUY_TO_HOLD follows HOLD_BUYS (default on, Ryan 19:58) and needs a passing
    backtest. Other types need TREND_BUYS and a passing backtest."""
    if dip_buys is None:
        dip_buys = DIP_BUYS
    if trend_buys is None:
        trend_buys = TREND_BUYS
    if hold_buys is None:
        hold_buys = HOLD_BUYS
    if kind == "DIP_BUY":
        return bool(dip_buys)
    if kind == "BUY_TO_HOLD":
        return bool(hold_buys and enabled(kind, rates))
''')
rep('''def scan_buys(mk, cash, ps=None, excluded=(), no_buy_re=None, limit=15, rates=None, thin_filter=None,
             dip_buys=None, trend_buys=None):''','''def shop_slot_cost(mk):
    """Real slot cost (Ryan 19:20/19:58): 0 unless the shop is 24/24 right now, then the flat 40k/day a slot earns.
    Occupancy = Ryan's live listings (stack-aware). Returns (cost_per_day, slots_used)."""
    used, seen = 0, set()
    try:
        for iid, asks in mk.live().items():
            it = mk.items.get(iid) or {}
            for a in asks:
                if (a.get("owner") or "") != rr.OUR_IGN:
                    continue
                if rr.is_stackable(iid, it.get("cat")):
                    if iid in seen:
                        continue
                    seen.add(iid); used += 1
                else:
                    used += 1
    except Exception:
        return T.SLOT_COST_PER_DAY, None   # unknown occupancy: be conservative, charge the flat cost
    return (T.SLOT_COST_PER_DAY if used >= rr.SHOP_SLOTS else 0), used


def scan_buys(mk, cash, ps=None, excluded=(), no_buy_re=None, limit=15, rates=None, thin_filter=None,
             dip_buys=None, trend_buys=None, hold_buys=None, slot_cost=None):''')
rep('''    calls = []
    for iid, asks in mk.live().items():
        it = mk.items.get(iid) or {}
        if iid in excluded''','''    calls = []
    if slot_cost is None:
        slot_cost, _used = shop_slot_cost(mk)
    for iid, asks in mk.live().items():
        it = mk.items.get(iid) or {}
        if iid in excluded''')
rep('c = buy_call(sales, mk.now, a0["price"], iid=iid, cash=cash, rates=rates)','c = buy_call(sales, mk.now, a0["price"], iid=iid, cash=cash, rates=rates, slot_cost_per_day=slot_cost)')
rep('''    if trend_buys is None:
        trend_buys = TREND_BUYS
    if thin_filter is None:''','''    if trend_buys is None:
        trend_buys = TREND_BUYS
    if hold_buys is None:
        hold_buys = HOLD_BUYS
    if thin_filter is None:''')
rep('''    picks, left, patch_left = [], cash, cash * PATCH_SPEND_SHARE
    for c in buys:
        if not type_enabled(c["call"], rates, dip_buys=dip_buys, trend_buys=trend_buys):
            continue
        cost = c["ask"]''','''    picks, left, patch_left = [], cash, cash * PATCH_SPEND_SHARE
    hold_left, diphold_left = cash * HOLD_SPEND_SHARE, cash * DIPHOLD_SPEND_SHARE
    for c in buys:
        if not type_enabled(c["call"], rates, dip_buys=dip_buys, trend_buys=trend_buys, hold_buys=hold_buys):
            continue
        cost = c["ask"]
        if c["call"] in ("DIP_BUY", "BUY_TO_HOLD") and cost > diphold_left:
            c["why_skipped"] = "dip+hold cap (50% of cash)"; continue
        if c["call"] == "BUY_TO_HOLD" and cost > hold_left:
            c["why_skipped"] = "hold cap (25% of cash)"; continue''')
rep('''        left -= cost
        if c["crosses_patch"]:
            patch_left -= cost
        picks.append(c)''','''        left -= cost
        if c["call"] in ("DIP_BUY", "BUY_TO_HOLD"):
            diphold_left -= cost
        if c["call"] == "BUY_TO_HOLD":
            hold_left -= cost
        if c["crosses_patch"]:
            patch_left -= cost
        picks.append(c)''')
# section
i=s.index('def section(')
j=s.index('if __name__ == "__main__":')
new='''def section(picks, calls, hold_rows, rates=None, dip_only=False, hold_on=False, slot_cost=None):
    """Markdown lines for plan_build. dip_only=True: dip picks only (no other types). hold_on adds the buy-and-hold block and the
    holdings block (HOLD_BUYS). dip_only=False is the full TREND_BUYS view (every type + holdings)."""
    rates = rates if rates is not None else load_hit_rates()
    L = ["## (t) Dip-buy picks (trend_calls.py; Ryan 19:14: dip buys ON, thin filter ON)"]
    if not dip_only:
        L[0] = ("## (t) Trend calls (trend_calls.py; half-momentum projection, 3% floored fee, thin <20/day excluded, "
                "holds past Dec 9 capped at 25% of cash)")
    shown = [c for c in picks if c["call"] == "DIP_BUY"] if dip_only else list(picks)
    hr = rates.get("DIP_BUY") or {}
    off = "BUY_FLIP, ACCUMULATE, EVENT_PRE" if hold_on else "BUY-TO-HOLD, BUY_FLIP, ACCUMULATE, EVENT_PRE"
    L.append("DIP_BUY ON (full-history backtest, thin filter on): "
             f"n={hr.get('n', 0)}, hit {hr.get('hit_rate')}, net {hr.get('profit', 0):+,} after 3% fee"
             + (f", {hr.get('net_after_slot'):+,} after slot cost" if hr.get("net_after_slot") is not None else "")
             + f". {off} are OFF. "
             "Thin items (<20 sales/day) excluded. Holds that run past Dec 9 share at most 25% of cash. "
             "Ryan clicks every buy; confirm the ask is still live.")
    L.append("")
    L.append("**Dip picks**:")
    for c in shown:
        L.append(f"- {c['name']}{' (' + c['stats'] + ')' if c.get('stats') else ''} @ {c['ask']:,} ({c.get('where') or ''}): {c['line']}"
                 + (f" [{'; '.join(c['caps'])}]" if c["caps"] else ""))
    if not shown:
        L.append("- none (no DIP_BUY ask clears the rules right now)")
    if dip_only and hold_on:
        hh = rates.get("BUY_TO_HOLD") or {}
        L.append("")
        L.append("## (u) Buy-and-hold picks (trend_calls.py; Ryan 19:58: buy-and-hold ON, thin cutoff stays 20/day)")
        L.append("BUY_TO_HOLD ON (full-history backtest, 20/day cutoff): "
                 f"n={hh.get('n', 0)}, hit {hh.get('hit_rate')}, net {hh.get('profit', 0):+,} after 3% fee"
                 + (f"; real slot cost (full-only, 0 unless 24/24) +2.2M to +3.4M, flat 40k/day {hh.get('net_after_slot'):+,}" if hh.get("net_after_slot") is not None else "")
                 + ". Slot cost tonight: " + ("40k/day (shop 24/24)" if slot_cost else "0 (shop not full)")
                 + ". Sizing: all holds together <= 25% of cash; dips + holds together <= 50%. "
                 "Holds that run past Dec 9 also share the 25% patch cap. Losers in the backtest were all unfilled sells (6 of 29). "
                 "Ryan clicks every buy; confirm the ask is still live.")
        L.append("")
        L.append("**Hold picks**:")
        holds = [c for c in picks if c["call"] == "BUY_TO_HOLD"]
        for c in holds:
            L.append(f"- {c['name']}{' (' + c['stats'] + ')' if c.get('stats') else ''} @ {c['ask']:,} ({c.get('where') or ''}): {c['line']}"
                     + (f" [{'; '.join(c['caps'])}]" if c["caps"] else ""))
        if not holds:
            L.append("- none (no BUY_TO_HOLD ask clears the rules right now)")
    if not dip_only:
        skip_fall = sum(1 for c in calls if c["call"] == "SKIP_FALLING")
        watch = [c for c in calls if c["call"] == "WATCH_BOTTOM"][:5]
        L.append(f"Skipped as falling: {skip_fall}. Watch (bottoming): " + (", ".join(c["name"] for c in watch) or "none"))
    if not dip_only or hold_on:
        L.append("")
        L.append("**Holdings**:")
        for r in hold_rows:
            h = holding_call(r.get("trend"))
            bt = h.get("backtest") or {}
            L.append(f"- {r['name']}: {h['call']} — {h['when']}. {h['signal']}. EV {h.get('ev') or 0:,} after fee; "
                     f"backtest hit {bt.get('hit_rate')} (n={bt.get('n')})")
    return L


'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)

# plan_build
p='/workspace/maple/flip-scout/plan_build.py'
s=open(p).read()
rep('TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"   # other trend types + holdings section; still off\n',
'''TREND_BUYS = os.environ.get("TREND_BUYS", "0") == "1"   # flip-on-trend, accumulate, pre-patch; still off
HOLD_BUYS = os.environ.get("HOLD_BUYS", "1") != "0"   # Ryan 2026-12-07 19:58: "go, turn buy-and-hold on"; HOLD_BUYS=0 / --no-hold-buys turns it off (picks + holdings block)
''')
rep('''    ap.add_argument("--no-dip-buys", action="store_true", help="turn off dip-buy picks (same as DIP_BUYS=0)")
''','''    ap.add_argument("--no-dip-buys", action="store_true", help="turn off dip-buy picks (same as DIP_BUYS=0)")
    ap.add_argument("--no-hold-buys", action="store_true", help="turn off buy-and-hold picks and the holdings block (same as HOLD_BUYS=0)")
''')
rep('''    dip_buys = DIP_BUYS and not a.no_dip_buys
''','''    dip_buys = DIP_BUYS and not a.no_dip_buys
    hold_buys = HOLD_BUYS and not a.no_hold_buys
''')
rep('''                                        dip_buys=dip_buys, trend_buys=trend_buys)
        if dip_buys or trend_buys:
            L.extend(TC.section(t_picks, t_calls, res["rows"], dip_only=dip_buys and not trend_buys))
            w("")
    except Exception as e:
        if dip_buys or trend_buys:''','''                                        dip_buys=dip_buys, trend_buys=trend_buys, hold_buys=hold_buys)
        if dip_buys or trend_buys or hold_buys:
            L.extend(TC.section(t_picks, t_calls, res["rows"], dip_only=not trend_buys, hold_on=hold_buys,
                                slot_cost=TC.shop_slot_cost(mk)[0]))
            w("")
    except Exception as e:
        if dip_buys or trend_buys or hold_buys:''')
rep('''            elif trend_buys and c["call"] in TC.TYPES:''','''            elif c["call"] == "BUY_TO_HOLD" and (hold_buys or trend_buys):
                is_live = id(c) in {id(x) for x in t_picks}
                _T.log_prediction(dict(c, list_price=c.get("target_price"), paper=not is_live, live=is_live),
                                  source="plan_build_hold" if is_live else "plan_build_paper_hold")
                n_hold_live += int(is_live)
                n_hold_paper += int(not is_live)
            elif trend_buys and c["call"] in TC.TYPES:''')
rep('        n_live = n_paper = 0\n','        n_live = n_paper = n_hold_live = n_hold_paper = 0\n')
rep('''        print(f"DIP_BUY logged:''','''        print(f"BUY_TO_HOLD logged: {n_hold_live} live, {n_hold_paper} paper")
        print(f"DIP_BUY logged:''')
open(p,'w').write(s)
