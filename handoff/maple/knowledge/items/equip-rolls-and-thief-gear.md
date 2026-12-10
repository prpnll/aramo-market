# Equip rolls ("average vs good") & thief gear pointers

## How clean rolls work — CONFLICT between sources, flag on every use
| Rule | Source | Tag |
|---|---|---|
| NPC-bought items always have clean base stats; **dropped** copies roll. W.ATK/M.ATK ≈ **−4 to +5** from base; DEF ≈ ±3; small stats (crit, ACC, STR/DEX/LUK…) **0 or ±1, rarely 2** | S:MESOSGUIDE-EQUIP (game data 2026-11-08) | [COMMUNITY] |
| Team formula: `max_dev = min(ceil(avg × 0.1), 5)`; range `[max(0, avg−dev), avg+dev]`; validated on 2 items (Fairy Wand WATK 43–53, Dark Guise LUK 2–4 / W.DEF 24–30) | S:TEAM-MEOWDB (`/workspace/maple/meowdb/README.md`) | [COMMUNITY-internal] |
| CONFLICT: For a 26-W.ATK claw the team formula gives ±3 (23–29); mesos.guide gives −4/+5 (22–31). For W.DEF 27 the formula gives ±3 (consistent). For LUK 3, formula ±1 (consistent). → Weapon-attack edges disagree; treat claw W.ATK beyond ±3 as plausible but unverified. |
| Only 6 items (12 stat rows) had player-observed rolls on MeowDB at build time; all other team ranges are formula-derived. | S:TEAM-PROG / S:TEAM-MEOWDB | [COMMUNITY-internal] |
| Do NOT use slimetale.ms "Req Lv ÷ 10" variance — private server, not MSCW. | — | note |
| "(+N)" in trade chat = main stat rolled N above base on an unscrolled item; in the game tooltip "(+N)" after the name counts successful scrolls. Both readings in use. | S:MEOWDB-GLOSSARY | [COMMUNITY] |
| "Clean" = never scrolled, all slots open. In market listings `slots=0` means all slots used. | S:MEOWDB-GLOSSARY, S:TEAM-MEOWDB | [COMMUNITY] |

**Average** = listed clean base stat. **Good** = above base on the price-setting stat (gloves: crit rate if unscrolled; earrings: crit dmg; capes/overall: class stat; weapons: attack). [COMMUNITY] S:MESOSGUIDE-EQUIP
Where to look up a specific item's base & range: `market.db` tables `equip_rolls` / `equip_roll_stats` (from NiaDB) or `meowdb/equips.json`.

## Slot facts (MSCW)
- Earrings are the only accessory (no rings/pendants/face/eye/belts as stat gear). Gloves base: DEF + crit rate 1–4. Earrings base: M.DEF + often crit dmg. Claws/bows can carry crit. [COMMUNITY] S:MESOSGUIDE-EQUIP
- Slot counts: weapons/hats/tops/bottoms/shields 7; overalls 10; gloves/shoes/capes/earrings 5. [COMMUNITY] S:MESOSGUIDE-EQUIP, S:MAPLELANDHUB-GLOSS

## Thief/Assassin gear (pointer table; stats via S:TEAM-PROG from NiaDB — not re-verified by KB builder; prices excluded)
| Lv | Item | Slot | Clean base (team range) |
|---|---|---|---|
| 30 | Dark Guise (1002116) | Hat | LUK+3 (2–4), W.DEF+27 |
| 30 | Emerald Earrings (1032007) | Earring | Crit Dmg+2% (1–3), M.DEF+27 |
| 30 | Blue Sauna Robe (1050010), male-only, quest *Returned Secret Book* | Overall (10) | all stats +1, W.DEF+75 |
| 35 | Black Knucklevest + Pants (1040058/1060050), male | Top/Bottom | LUK+3 each |
| 35 | Gold Arbion (1082049) | Gloves | LUK+3, Crit Rate+2%, HP+5, W.DEF+16 |
| 35 | Silver Guardian (1472012) | Claw | W.ATK+26, Crit+1%, Fast(4) |
| 40 | Dark Pilfer (1002156) | Hat | LUK+4 (3–5) |
| 40 | Dark Cleave (1082063) | Gloves | LUK+4, Crit Rate+2% |
| 40 | Dark Shadow + Pants (1040067/1060059), male | Top/Bottom | LUK+4 each |
| 40 | Avarice claws: Steel (drop: Aqumander, Classic-confirmed per MaplelandHub 2026-12-09; "Raffle → Steel" came from S:TEAM-PROG only and is not on MaplelandHub's Steel page), **Blood / Adamantium / Dark Avarice craftable at Weapon Crafting Lv 9** [OFFICIAL] S:NX-48255 | Claw | unknown / to verify |
| 50 | Brown China + Pants (1040075/1060065), male | Top/Bottom | LUK+5 each |
| 50 | Steel Slain (drop Myewood per S:TEAM-PROG) | Claw | unknown / to verify |
| 35 (female) | Dark Avenger | Overall (10) | LUK+6 — female-only per S:TEAM-PROG |
Gaps: Lv 60/70 claws (Gigantic, Scarab), Lv 50–70 gloves/capes — no data in v0.1.
