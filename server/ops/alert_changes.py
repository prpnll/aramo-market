"""Log of every alert change and why, shown on the site's Alerts tab (sync.py sends the newest ones as `changes`).

One JSON line per change in ops/state/alert_changes.jsonl: {t, id, name, kind, old, new, why, by}.
kinds: cap (price limit moved), paused / cleared (the guard holds it back / lets it send again), added, removed,
       hold_on / hold_off (all alerts, the global hold), switch_on / switch_off (Ryan's button).
Logging must never break the job that calls it: add() swallows file errors.
"""
from __future__ import annotations
import json, re, time
from pathlib import Path
from common import STATE, log

PATH = STATE / "alert_changes.jsonl"
SHOW = 150


def add(recs, path: Path = None) -> None:
    try:
        p = Path(path or PATH); p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a") as f:
            f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    except OSError as e:
        log("alert change log failed:", type(e).__name__)


def rec(t, kind, why, id=None, name=None, old=None, new=None, by="guard") -> dict:
    return {"t": int(t), "id": id, "name": name, "kind": kind, "old": old, "new": new, "why": why, "by": by}


def latest(n: int = SHOW, path: Path = None) -> list:
    out = []
    try:
        lines = Path(path or PATH).read_text().splitlines()
    except OSError:
        return []
    for x in lines:
        try:
            out.append(json.loads(x))
        except ValueError:
            continue
    out.sort(key=lambda r: r.get("t") or 0, reverse=True)
    return out[:n]


def cap_why(d: dict) -> str:
    """Plain reason for a price limit, from the guard's decision."""
    if d.get("why"):
        return d["why"]
    s = f"Sells around {int(d.get('ref') or d.get('median') or 0):,} ({d.get('n7', 0):,} post-patch sales, ~{float(d.get('rate') or 0):.1f}/day)"
    drop = d.get("drop")
    if d.get("assumed"):
        s += f", priced as if falling {drop * 100:.0f}% a day until there are 3 days of data"
    elif drop and drop > 0.001:
        s += f", falling about {drop * 100:.1f}% a day"
    s += "."
    if d.get("held"):
        s += f" Lowered because you hold {d['held']} unsold."
    if d.get("ceiling") and d.get("cap") is not None and d["cap"] >= d["ceiling"] // 1000 * 1000:
        s += f" At the original limit of {d['ceiling']:,}, which the guard never goes above."
    else:
        s += " The limit leaves about 10% (at least 20k) after the 3% fee."
    return s


def hold_kind(reason):
    """A hold reason without its numbers, so '4 sales' -> '3 sales' isn't logged as a new change."""
    return re.sub(r"[\d.,]+", "#", reason) if reason else None


def decisions(prev: dict, dec: dict, now: int) -> list:
    out = []
    for k, d in dec.items():
        p = prev.get(k)
        if p is None or hold_kind(p.get("hold")) == hold_kind(d.get("hold")):
            continue
        if d.get("hold"):
            out.append(rec(now, "paused", d["hold"], int(k), d.get("name")))
        else:
            out.append(rec(now, "cleared", f"Was held back: {p['hold']}. {cap_why(d)}", int(k), d.get("name"), new=d.get("cap")))
    return out


def outside(snap: dict, alerts: list, names: dict, last_edit: dict, now: int) -> tuple:
    """Changes made outside the guard since the last look: (records, new snapshot). An empty snapshot only records the state."""
    cur = {str(a["id"]): {"cap": int(a.get("max_price") or 0), "name": names.get(str(a["id"]))} for a in alerts}
    out, why = [], "Changed outside the guard (by you or Claude); no reason was recorded."
    if snap:
        for k in cur.keys() - snap.keys():
            out.append(rec(now, "added", why, int(k), cur[k]["name"], new=cur[k]["cap"], by="other"))
        for k in snap.keys() - cur.keys():
            out.append(rec(now, "removed", why, int(k), snap[k].get("name"), old=snap[k]["cap"], by="other"))
        for k in cur.keys() & snap.keys():
            if cur[k]["cap"] != snap[k]["cap"] and cur[k]["cap"] != (last_edit.get(k) or {}).get("new"):
                out.append(rec(now, "cap", why, int(k), cur[k]["name"], old=snap[k]["cap"], new=cur[k]["cap"], by="other"))
    return out, cur


def switch_changes(st: dict, sw_state: str, hold: dict, now: int) -> list:
    """Button and hold changes against the switch job's saved state. Nothing on the first run."""
    out, active = [], bool(hold.get("active"))
    if st.get("state") and st["state"] != sw_state:
        out.append(rec(now, "switch_on" if sw_state == "on" else "switch_off", "You pressed the button on the site.", by="you"))
    if st.get("hold") is not None and bool(st["hold"]) != active:
        if active:
            m = hold.get("manual")
            parts = ([("Set by you" + (f": {m['reason']}" if m.get("reason") else ""))] if m else []) + list(hold.get("auto") or [])
            out.append(rec(now, "hold_on", "; ".join(parts) or "no reason given", by="you" if m else "automatic"))
        else:
            out.append(rec(now, "hold_off", "The reason for the hold cleared.", by="automatic"))
    return out
