p='/workspace/maple/flip-scout/relist_24h.py'; s=open(p).read()
old='''    w(f"| {k} | Ink-and-Wash Thought Bubble Ring (1112227) | 1 | **{N(RING_PRICE)}** | reserved, Ryan's price | — | — | {N(rr.store_net(RING_PRICE))} | — | reserved slot, not priced by this sheet |"); k += 1
    lines_for_plan = [("Ink-and-Wash Thought Bubble Ring", 1, RING_PRICE, "Ryan's price, reserved slot")]'''
assert old in s
s=s.replace(old,'''    lines_for_plan = []
    ring_row, ring_note = rs.unsold_ring(mk, pricer, res["ps"])   # ring sold 2026-12-07 05:55: no reserved line once SOLD
    if ring_row is not None:
        w(f"| {k} | Ink-and-Wash Thought Bubble Ring (1112227) | 1 | **{N(RING_PRICE)}** | reserved, Ryan's price | — | — | {N(rr.store_net(RING_PRICE))} | — | reserved slot, not priced by this sheet |"); k += 1
        lines_for_plan.append(("Ink-and-Wash Thought Bubble Ring", 1, RING_PRICE, "Ryan's price, reserved slot"))''')
s=s.replace('''    out = a.out or str(HERE / f"relist-sheet-{now:%Y-%m-%d}.md")''','''    # own default name: relist_sheet.py and plan_build.py both write relist-sheet-YYYY-MM-DD.md, which silently
    # overwrote this 24h sheet whenever either ran after it (root cause of "no 24h sheet", Flip Scout 2026-12-07)
    out = a.out or str(HERE / f"relist-24h-{now:%Y-%m-%d}.md")''')
s=s.replace('''full table in `relist-sheet-2026-12-06.md`:")''','''full table in `{Path(out).name}`:")''')
s=s.replace('''Usage: python3 relist_24h.py [--out relist-sheet-2026-12-06.md]''','''Usage: python3 relist_24h.py [--out relist-24h-YYYY-MM-DD.md (default)]''')
s=s.replace('''lowest value per slot of the 24 (''','''lowest value per slot of the shop (''')
open(p,'w').write(s)
print("ok")
