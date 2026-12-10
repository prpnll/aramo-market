p='/workspace/maple/flip-scout/relist_sheet.py'; s=open(p).read()
anchor = "# --- phantom-copy guard (inventory fix 2026-12-06 invfix)"
assert anchor in s
s = s.replace(anchor, '''HELD_DROPS_FILE = HERE / "held-drops.json"


def load_held_drops(path=None, rows=None):
    """Held copies with no ledger row (held-drops.json). Skips any whose item has a ledger SOLD row with a
    sale date on/after the entry's 'added' (never list a SOLD copy). Returns holding dicts without a pin."""
    p = Path(path) if path else HELD_DROPS_FILE
    try:
        raw = json.loads(p.read_text()).get("drops") or []
    except FileNotFoundError:
        return []
    rows = LL.read_rows() if rows is None else rows
    out = []
    for ex in raw:
        name = (ex.get("name") or "").strip()
        added = str(ex.get("added") or "")
        sold = [r for r in rows if LL.col(r, "item").strip().lower() == name.lower() and LL.col(r, "status") == "SOLD"
                and (LL.col(r, "sale date") or "")[:16] >= added[:16]]
        if sold:
            continue
        known = {str(k).lower(): int(v) for k, v in (ex.get("stats") or {}).items() if k != "slots"}
        out.append(dict(line=None, item=name, variant=ex.get("note") or "held drop, not in the ledger",
                        qty=int(ex.get("qty") or 1), cost=int(ex.get("cost") or 0), status="HOLD", listed=None,
                        classify="flip", not_in_ledger=True, iid=int(ex["item_id"]), known=known,
                        slots=ex.get("slots"), qty_note=ex.get("note")))
    return out


def inject_held(groups, held):
    """Add held drops as holdings (no pin) unless a ledger or live-shop group already covers that copy."""
    for h in held or []:
        gkey = (h["iid"], h.get("slots"), tuple(sorted(h["known"].items())))
        covered = groups.get(gkey) or any(
            hs and k[0] == h["iid"] and k[1] == h.get("slots") and all(dict(k[2]).get(a) == b for a, b in h["known"].items())
            for k, hs in groups.items())
        if not covered:
            groups[gkey].append(h)


''' + anchor, 1)
old = '''    inject_extras(groups, extras)
    _live = aramo_live(mk)'''
assert old in s
s = s.replace(old, '''    inject_extras(groups, extras)
    inject_held(groups, load_held_drops())   # holdings from held-drops.json; pins stay price-only
    _live = aramo_live(mk)''')
open(p,'w').write(s); print("ok")
