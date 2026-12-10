#!/usr/bin/env python3
"""My Shop feed: what Ryan holds as OPEN (bought, not yet listed) -> list price, profit after the 3% fee, trend, list-vs-hold.
Writes /workspace/maple/hits-page/shop_feed.json (atomic). Read-only on ledger.csv / market.db; never edits either, never calls the network.

Pricing is NOT new: it is flip-scout/relist_sheet.build() (same code the nightly relist sheet uses: p75/ceiling model + trend layer
+ sell floor), run model-only (relist-overrides.json pins are NOT applied, same as relist-2026-12-08-alertbuys.md) over the OPEN flip
rows only. Mokbi's never-sell guard is lifted for pricing only, exactly like flip-scout/work-alertbuys/run_alertbuys.py (Ryan asked
for the alert-bought Mokbi to be priced). Kumbi and other never-sell gear stay excluded.

  shop_feed.py            build once, write shop_feed.json
  shop_feed.py --loop     rebuild when ledger.csv changes (checked every 5 s) and at least every 60 s
  shop_feed.py --print    build and print a summary, write nothing
"""
from __future__ import annotations
import json, os, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAPLE = HERE.parent
OUT = HERE / "shop_feed.json"
LEDGER = MAPLE / "ledger.csv"
sys.path.insert(0, str(MAPLE / "flip-scout")); sys.path.insert(0, str(MAPLE))
import relist_sheet as RS          # noqa: E402
import research_rules as rr        # noqa: E402
import trend as TR                 # noqa: E402

_orig_never = RS.is_never_sell
# Ryan 2026-12-09 05:53: keeps the 5 alert-bought Mokbi for personal use; the never-sell guard is back on (no Mokbi lift).
RS.is_never_sell = _orig_never
_orig_holdings = RS.holdings
RS.holdings = lambda: [h for h in _orig_holdings() if h["status"] == "OPEN"]    # OPEN flip rows only (bought, not yet listed)
FEE_PCT = 3


def direction(t: dict) -> str:
    """Same thresholds the trend layer uses to call a rise / fall (trend.RISE / trend.FALL on the momentum-adjusted daily slope)."""
    if not t or t.get("thin") or t.get("slope_used") is None:
        return "unknown"
    s = t["slope_used"]
    return "up" if s >= TR.RISE else "down" if s <= TR.FALL else "flat"


def push_body(d: dict) -> dict:
    """Map shop_feed.json to the POST /box/shop-feed contract (as_of ISO with zone, rows[] with fixed keys)."""
    from datetime import datetime
    as_of = datetime.fromtimestamp(d["as_of_epoch"]).astimezone().isoformat(timespec="seconds")   # e.g. 2026-12-08T17:23:00+01:00
    rows = []
    for i in d["items"][:500]:
        name = i["name"] + (f" ({i['variant']})" if i.get("variant") else "")
        lp = i.get("list_price")
        rows.append({"item_id": i.get("item_id"), "name": name[:120], "qty": int(i["qty"]), "avg_buy": i.get("avg_buy"),
                     "list_price": lp if lp and lp > 0 else None, "profit_unit": i.get("profit_unit"), "profit_total": i.get("profit_total"),
                     "trend_7d": i.get("trend_7d"), "action": i.get("action") if i.get("action") in ("list", "hold") else None,
                     "confidence": i.get("confidence"), "source": i.get("source")})
    return {"as_of": as_of, "rows": rows}


def push(d: dict) -> dict:
    """POST the whole snapshot (same box-key auth as the tabs push). Never prints secrets."""
    from common import relay
    body = push_body(d)
    raw = json.dumps(body)
    assert len(raw) <= 400_000
    r = relay("POST", "/box/shop-feed", body)
    return r


def build() -> dict:
    mk, pricer = RS.setup(30)
    res = RS.build(mk, pricer, stats_overrides={}, comp_bands={}, list_overrides={}, extras=[])
    pins = RS.load_relist_overrides(None, {RS.norm_name(i["name"]): k for k, i in mk.items.items()}).get("list", {})
    items = []
    for r in res["rows"]:
        if not r.get("lines") or r.get("statuses") != ["OPEN"] or r.get("not_in_ledger"):
            continue
        t = r.get("trend") or {}
        qty, avg = r["qty"], r["cost_avg"]
        lp = r.get("list")
        net = rr.store_net(lp) if lp else None
        pu = (net - avg) if net is not None else None
        raw = t.get("action") or "SELL"
        hold = raw == "HOLD/RAISE"
        ev = t.get("ev") or {}
        hit = None
        try:
            hr, n = TR.backtest_hit(raw); hit = f"backtest hit {hr:.0%} (n={n})" if hr is not None else "backtest untested"
        except Exception:
            pass
        warn = []
        if lp is None: warn.append("no list price")
        elif pu <= 0: warn.append("zero or negative profit at this list price" if pu == 0 else "NEGATIVE profit at this list price")
        if t.get("thin"): warn.append("thin market, no trend signal")
        if r.get("flag"): warn.append(str(r["flag"]))
        pin = pins.get(r["iid"])
        items.append({
            "item_id": r["iid"], "name": r["name"], "variant": ", ".join(f"{k} {v}" for k, v in sorted((r.get("known") or {}).items())) + (f", {r['slots']} slots" if r.get("slots") is not None and r.get("cat") in ("equips", "weapons") else ""),
            "qty": qty, "avg_buy": round(avg), "cost_total": round(avg * qty),
            "list_price": lp, "net_per_unit": net, "profit_unit": round(pu) if pu is not None else None,
            "profit_total": round(pu * qty) if pu is not None else None, "net_total": net * qty if net is not None else None,
            "trend_7d": direction(t), "trend_7d_pct_week": round((t.get("slope_used") or 0) * 7 * 100, 1) if not t.get("thin") else None,
            "momentum_pct": round((t.get("momentum") or 0) * 100, 1) if not t.get("thin") else None,
            "action": "hold" if hold else "list", "action_model": raw,
            "ev_now": ev.get("now"), "ev_hold3": ev.get("hold3"),
            "loss_flag": lp is None or pu <= 0, "warnings": warn,
            "confidence": hit, "source": "relist_sheet.build (model-only, as relist-2026-12-08-alertbuys.md)",
            "reason": r.get("list_reason"), "clears_in_h": round(r["clear_h"], 1) if r.get("clear_h") not in (None, float("inf")) else None,
            "ignored_pin": pin if pin and pin != lp else None, "ledger_lines": r["lines"],
        })
    items.sort(key=lambda x: -(x.get("profit_total") or -1e18))
    cost = sum(i["cost_total"] for i in items); net = sum(i["net_total"] or 0 for i in items)
    return {"as_of": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "as_of_epoch": int(time.time()), "market_as_of_epoch": int(res["now"]),
            "fee_pct": FEE_PCT, "source_ledger_mtime": int(LEDGER.stat().st_mtime),
            "items": items,
            "totals": {"distinct_items": len(items), "units": sum(i["qty"] for i in items), "cost": cost, "expected_net": net, "expected_profit": net - cost,
                       "profit_if_listed_only": sum(i["profit_total"] or 0 for i in items if i["action"] == "list"),
                       "loss_flag_items": [i["name"] for i in items if i["loss_flag"]], "hold_items": [i["name"] for i in items if i["action"] == "hold"]}}


def write(d: dict) -> None:
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(d, indent=1))
    os.replace(tmp, OUT)


def main() -> int:
    if "--print" in sys.argv:
        d = build(); print(json.dumps({k: d[k] for k in ("as_of", "totals")}, indent=1))
        for i in d["items"]:
            print(i["name"], i["variant"], i["qty"], i["avg_buy"], i["list_price"], i["profit_unit"], i["profit_total"], i["trend_7d"], i["action"], i["warnings"], i["ignored_pin"])
        return 0
    if "--loop" not in sys.argv:
        d = build(); write(d); print(time.strftime("%F %T"), "wrote", len(d["items"]), "items, expected profit", d["totals"]["expected_profit"]); return 0
    print(time.strftime("%F %T"), "shop_feed started", flush=True)
    last_sig, last_at, last_build, d = None, 0.0, 0.0, None
    while True:
        try:
            sig = LEDGER.stat().st_mtime_ns
            if sig != last_sig or time.time() - last_build >= 60:   # last_build = start of last build
                if sig != last_sig or time.time() - last_build >= 60:
                    t_start = time.time()
                    d = build(); write(d); last_build = t_start; built = True   # timer from build start: pushes land ~60 s apart
                else:
                    built = False
                last_sig = sig
                r = push(d)                     # push every ~60 s and on each ledger change (as_of = build time, so a stale builder shows STALE on the tab)
                last_at = time.time()
                if not r.get("ok"):
                    raise RuntimeError(f"push refused: {str(r.get('error'))[:120]}")
                print(time.strftime("%F %T"), "pushed ok, rows", r.get("rows"), "items", len(d["items"]), "profit", d["totals"]["expected_profit"], "(rebuilt)" if built else "(same snapshot)", flush=True)
        except Exception as e:
            print(time.strftime("%F %T"), "build error:", type(e).__name__, str(e)[:200], flush=True)
            last_at = time.time()
        time.sleep(5)


if __name__ == "__main__":
    sys.exit(main())
