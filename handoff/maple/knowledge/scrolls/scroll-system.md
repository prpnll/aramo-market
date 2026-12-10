# Scroll system (MSCW) — tiers, ladders, sources

## [OFFICIAL] mechanics (Nexon Maple Guide "Item Enhancement – Scrolls", S:NX-GUIDE-46102, accessed 2026-11-26; glossary S:NX-GUIDE-46649)
- Scroll grades run **Lesser → Intermediate → Greater → Chaos**. "A higher-grade scroll will add more stats, but it has a lower chance of success." [OFFICIAL] S:NX-GUIDE-46102
- Each scroll has a set success rate; **the tooltip shows the exact chance**. On failure the scroll disappears and its effect is not applied. [OFFICIAL] S:NX-GUIDE-46102
- **Some Chaos scrolls also destroy the item on failure.** Nexon says "some" and gives no percentage. [OFFICIAL] S:NX-GUIDE-46102. The **50% destroy chance** stays [COMMUNITY]: it is printed on the scroll text ("Upon failure, the item has a 50% chance to be destroyed", S:MEOWDB-ITEMS). Nexon's wording, "some Chaos scrolls", is consistent with the MeowDB data where all 52 Chaos scrolls carry the destroy flag; Nexon doesn't say "all".
- **Every attempt uses one enhancement slot, pass or fail** ("Remaining Enhancements" on the tooltip; at 0 no more scrolls). [OFFICIAL] S:NX-GUIDE-46102, S:NX-GUIDE-46649 (Slots, Scroll entries). This upgrades the earlier community-only tag.
- The item must be equipped; drag the scroll from the USE tab onto it. A passed scroll shows (+N) in the item name. The category must match (Hat scroll on Hat). [OFFICIAL]
- Sources named by Nexon: monster drops, NPC shops, quest rewards, events; Arcforge crafts Enchant scrolls (S:NX-GUIDE-46485). [OFFICIAL]
- Categories in Nexon's guide: Hats or Earrings; Topwear, Overall or Bottomwear; Shoes or Gloves; Shields or Capes; weapons grouped as 1H Sword/Axe/Blunt, 2H Sword/Axe/Blunt, Spear/Polearm, Wand/Staff, Bow/Crossbow, **Dagger/Claw**; plus Pet Equips. Stats: STR/DEX/INT/LUK, Max HP/MP, Accuracy, Crit Damage/Rate, Evasion/Jump/Speed, W./M. Attack, W./M. Defense. These are guide groupings. The item data has 52 separate scroll families (e.g. Claw Attack and Dagger Attack are separate), so do not treat a grouping as meaning one scroll fits both. Whether a Dagger scroll works on a Claw: unknown / to verify (gaps.md).
- Glossary framing: Nexon itself calls Enchant scrolls "**10% / 60% / 100%** scrolls": 100% always succeed with a small boost, 60% give a medium boost, 10% give a large boost with a low chance. **So the 10/60/100 naming is official shorthand for Greater / Intermediate / Lesser** and confirms the tier mapping. The glossary does not mention 30%/70% scrolls, and Chaos is not defined there (a Chaos scroll is also 10%).
- Nexon's advice: "Save your safest scrolls for items with only a few Enhancements left, and use risky Chaos Scrolls only on items you can afford to lose."
- Correction to v0.1: the old line "MSCW does NOT use 10/60/100 names" was too strong. Item names are Lesser/Intermediate/Greater/Chaos, but 10/60/100 percent shorthand is official.

## Still [COMMUNITY] (not in Nexon guides)
MSCW has no 30%/70% scrolls, White Scrolls or Clean Slates (absence confirmed only by community data; Nexon's guide lists none). Every scroll is one of 4 tiers; old "30%/70% dark scrolls", White Scrolls and Clean Slate Scrolls are not part of MSCW's scroll pool. [COMMUNITY] S:MSC-SCROLLTIERS, S:MEOWDB-GLOSSARY, S:MAPLELANDHUB-GLOSS (rates are printed in each scroll's in-game item text, read by MeowDB/metacw; the numeric rates, stat gains and the 50% destroy chance are NOT in Nexon's guide S:NX-GUIDE-46102, see the [OFFICIAL] section above for what is. Full list of all 208: `scroll-list-full.md`).
Note: an "100% Enhancement Scroll" usability fix appears in Oct 15 patch (S:NX-46523 via S:TEAM-NEWS) — what that item is: unknown / to verify.
- **UPDATE 2026-11-29 09:59 CET (weekly sweep):** Official wording, re-fetched from the CMS body (copy in `_raw/nexon/46523.txt`): "Resolved an issue where 100% Enhancement scrolls could not be used on items due to the \"Lucky Day effect\"." [OFFICIAL] S:NX-46523 https://www.nexon.com/maplestory/news/general/46523 (pub 2026-10-15 11:55 CET). There is **no item called "100% Enhancement Scroll"** in the MeowDB Cash/Use/Etc/Setup p1 dumps or in a mapleclassic.wiki full-text search (2026-11-29). FullBoosts reads it as **100% Lesser scrolls** that a "Lucky Day" success bonus had blocked [COMMUNITY] S:FULLBOOSTS-SCROLL (https://fullboosts.com/blog/maplestory-classic/articles/maplestory-classic-scrolling-guide-scroll-tiers, acc 2026-11-29). Metaroad and mapleclassic.wiki only repeat Nexon's sentence [COMMUNITY] S:METAROAD-1015. Working reading: "100% Enhancement scroll" = **Lesser (100%) tier**, which fits Nexon's own 10/60/100 shorthand above. The "Lucky Day effect" source (buff? item? event?) is still unknown / to verify. This is **not** GMS's Star-Force "Equip Enhancement Scroll"; that system is not in MSCW per community data.

## Tiers
| Tier | Success | On fail | Boom risk/attempt | Src (tier names/order/slot use = [OFFICIAL]; rate numbers = [COMMUNITY] from item text) |
|---|---|---|---|---|
| Lesser | 100% | — | 0% | [COMMUNITY] S:MSC-SCROLLTIERS, S:MEOWDB-GLOSSARY |
| Intermediate | 60% | item safe | 0% | same |
| Greater | 10% | item safe | 0% | same |
| Chaos | 10% (fixed bonus, NOT random-stat chaos) | 50% destroy | 45% | same |
- 208 scrolls = 52 families × 4 tiers. [COMMUNITY] S:MSC-SCROLLTIERS
- A scroll uses one slot whether it succeeds or fails. [COMMUNITY] S:MEOWDB-GLOSSARY, S:MAPLELANDHUB-GLOSS. (S:TEAM-PROG notes client data doesn't expose this explicitly → treat as community consensus.)

## Five stat ladders (Lesser / Inter / Greater / Chaos) — [COMMUNITY] S:MSC-SCROLLTIERS
| Ladder | L | I | G | C | Families |
|---|---|---|---|---|---|
| Standard | +1 | +2 | +3 | +4 | **Gloves Attack**, all STR/DEX/INT/LUK (overall, cape, earring), Accuracy, Speed, Jump, Evasion, Crit Rate, Crit Dmg |
| Physical weapon attack | +1 | +2 | **+4** | +5 | **Claw Attack** and all 12 physical weapon types |
| Wand/Staff M.ATK | +2 | +4 | +8 | +10 | Wand, Staff |
| Defense & Gloves M.ATK | +2 | +4 | +6 | +8 | all DEF scrolls, Gloves Magic Attack (Inter+ DEF scrolls also add other DEF +2/+4/+6) |
| HP/MP | +10 | +15 | +20 | +25 | Hat/Top/Bottom HP or MP |

## Expected gain per slot — [COMMUNITY] S:MSC-SCROLLTIERS, S:MSCLASSICCOM-SCROLLCALC
- Standard: L 1.0 · I **1.2** · G 0.3 · C 0.4. Weapon: L 1.0 · I **1.2** · G 0.4 · C 0.5. HP/MP: L **10** · I 9.
- Chaos survival: 1→55%, 3→16.6%, 5→5%, 7→1.5%, 10→0.3%.
- "Perfect" 7-slot with Greater = 0.1^7. [COMMUNITY] S:MAPLELANDHUB-GLOSS

## Which scrolls exist per slot (MSCW) — [COMMUNITY] S:MESOSGUIDE-EQUIP, S:TEAM-PROG
- Gloves (5 slots): Attack, Magic Attack, Crit Rate, Accuracy. Gloves **never have attack before scrolls** → any W.ATK on gloves = scrolled.
- Earrings (5): STR/DEX/INT/LUK, Crit Dmg, Evasion (base never has main stats → main stat on earrings = scrolled).
- Capes (5): STR/DEX/INT/LUK, Accuracy, W/M DEF. Overalls (10): STR/DEX/INT/LUK, DEF.
- Hats (7): Accuracy, HP, MP — **no stat scrolls**. Tops/Bottoms (7): DEF/HP/MP — no stat scrolls. Shoes (5): Speed, Jump, Evasion. Shields (7): DEF, Accuracy. Weapons (7): Attack.
→ Merch rule: a class stat on hat/top/bottom/shoes is always a base roll.

## Sources of scrolls — [COMMUNITY] S:MSC-SCROLLTIERS unless tagged
- Lesser: NPC shops (no shop reported selling higher tiers), Arcforge crafting (every recipe makes a Lesser), some quests.
- Intermediate/Greater: quests (+ monster drops per S:TEAM-PROG `drops.md`; drop rates unknown).
- Chaos: in launch data only Monstrous Tree Stumpy quest (Lv 34) → guaranteed Gloves Crit. Rate Scroll: Chaos; Scroll Crafting Catalyst may upgrade a craft to Inter/Greater/Chaos at an **unpublished rate**.
- Citizenship Shop items made **tradable within account** in v2.0.0: Elixir; Earring Crit. Damage/Evasion Lesser; Topwear W.DEF Lesser; Bottomwear DEF Lesser; Overall Armor STR/DEX/INT/LUK Lesser; **Gloves Attack Lesser**; Gloves Magic Attack Lesser. [OFFICIAL] S:NX-48255 (within-account only, not player-to-player).
- Arcforge Lv 9 new recipes: Gloves Accuracy Scroll: Lesser, **Gloves Crit. Rate Scroll: Lesser** (+ Arc Staff). [OFFICIAL] S:NX-48255
- NPC shop prices for Lesser scrolls: **RESOLVED v0.3**. On Victoria (El Moth) at launch, 30,000 for 1H/dagger and 60,000 for 2H/claw/bow/xbow/spear/polearm/wand/staff; 25k/50k were COT2 Orbis prices. Full per-scroll table: `scroll-list-full.md`. [COMMUNITY] S:MEOWDB-SHOPS

## Valuable scrolls for thief merching (what drives demand) — community consensus
- Claw Attack (Inter best EV), Gloves Attack (Inter best EV; Lesser available via Citizenship within-account), Gloves Crit Rate, Cape/Earring/Overall LUK. [COMMUNITY] S:TEAM-PROG (MS-Classic). Prices → `market.db`, not here.
