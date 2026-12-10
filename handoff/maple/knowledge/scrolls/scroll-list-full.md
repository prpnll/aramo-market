# Full scroll list: 52 families × 4 tiers = 208 scrolls
> v0.4 note: tier names/order, 'slot used on pass or fail' and 'some Chaos scrolls destroy the item' are [OFFICIAL] (S:NX-GUIDE-46102, -46649); every rate, stat gain and the 50% destroy figure in this list is [COMMUNITY] (item text via MeowDB). Official guide groups Dagger/Claw scrolls; this list keeps them as separate families.
Source: [COMMUNITY] S:MEOWDB-ITEMS (MeowDB item API `/msclassic/api/items?type=Use`, accessed 2026-11-26; raw `_raw/meowdb/api/items-Use-p1.json`). Rates and gains are **read from each scroll's in-game item text**, e.g. "Success rate: 10%, Weapon Attack +4 / Upon failure, the item has a 50% chance to be destroyed." Cross-checked with S:METACW-SCROLL ("from the game data") and S:MSC-SCROLLTIERS; they agree. Nexon's own guide is "Item Enhancement – Scrolls" (S:NX-GUIDE-46102, https://www.nexon.com/maplestory/game/mscw/maple-guides/all/46102/item-enhancement-scrolls). The page is JS-rendered and could not be read here. Per metacw, it confirms that a slot is used on pass or fail, the item must be equipped, and where scrolls come from.
**MSCW has no 10/30/60/70/100% scroll names.** The old names map to tiers: 100% = Lesser, 60% = Intermediate, 10% = Greater (safe) or Chaos (50% boom on fail). There are **no 30% or 70% "dark" scrolls**, no White Scroll and no Clean Slate. All 208 scrolls follow exactly Lesser 100% / Intermediate 60% / Greater 10% / Chaos 10% + destroyOnFail (verified programmatically: 52 of each).
Source flags in [brackets] are MeowDB's: npc / mob / quest / box / craft; "no src" = no known source yet (effectively unobtainable right now). Last column: NPC price @ shop (town, citizenship grade), and Arcforge level for crafted Lessers. NPC prices are fixed game rules, not market prices. Shop data: S:MEOWDB-SHOPS.

| Slot | Stat | Lesser (100%) | Intermediate (60%) | Greater (10%) | Chaos (10%, 50% boom on fail) | NPC / citizenship / craft (Lesser) |
|---|---|---|---|---|---|---|
| 1H Axe | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 30,000 @El Moth (victoria-road); 25,000 @Barun (orbis, COT2) |
| 1H Blunt Weapon | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 30,000 @El Moth (victoria-road); 25,000 @Barun (orbis, COT2) |
| 1H Sword | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 30,000 @El Moth (victoria-road); 25,000 @Barun (orbis, COT2) |
| 2H Axe | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| 2H Blunt Weapon | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| 2H Sword | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| Bottomwear | DEF | WDEF+2 [npc] | WDEF+4, MDEF+2 [mob/box] | WDEF+6, MDEF+4 [mob/box] | WDEF+8, MDEF+6 [quest] | 20,000 @Flint (henesys, Town Resident); 20,000 @Ben (kerning-city, Town Resident); 20,000 @Tulcus (warning-street) |
| Bottomwear | HP | HP+10 [craft] | HP+15 [mob] | HP+20 [mob] | HP+25 [no src] | craft Arcforge 4 |
| Bottomwear | MP | MP+10 [craft] | MP+15 [mob] | MP+20 [mob] | MP+25 [no src] | craft Arcforge 4 |
| Bow | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| Cape | Accuracy | ACC+1 [npc] | ACC+2 [mob] | ACC+3 [mob] | ACC+4 [quest] | 40,000 @Tulcus (warning-street) |
| Cape | DEX | DEX+1 [quest] | DEX+2 [mob/quest/box] | DEX+3 [mob/quest/box] | DEX+4 [quest] | craft Arcforge 10 (not yet available) |
| Cape | INT | INT+1 [mob/quest] | INT+2 [mob/quest/box] | INT+3 [mob/quest/box] | INT+4 [quest] | craft Arcforge 10 (not yet available) |
| Cape | LUK | LUK+1 [mob/quest] | LUK+2 [mob/quest/box] | LUK+3 [mob/quest/box] | LUK+4 [quest] | craft Arcforge 10 (not yet available) |
| Cape | Magic Def | MDEF+2 [npc/mob/craft] | WDEF+2, MDEF+4 [mob/box] | WDEF+4, MDEF+6 [mob] | WDEF+6, MDEF+8 [no src] | 40,000 @Tulcus (warning-street); craft Arcforge 7 |
| Cape | STR | STR+1 [mob/quest] | STR+2 [mob/quest/box] | STR+3 [mob/quest/box] | STR+4 [quest] | craft Arcforge 10 (not yet available) |
| Cape | Weapon Def | WDEF+2 [npc/mob/craft] | WDEF+4, MDEF+2 [mob] | WDEF+6, MDEF+4 [mob] | WDEF+8, MDEF+6 [no src] | 40,000 @Tulcus (warning-street); craft Arcforge 7 |
| Claw | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| Crossbow | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| Dagger | Attack | WATK+1 [npc/mob] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 30,000 @El Moth (victoria-road); 25,000 @Barun (orbis, COT2) |
| Earring | Avoidability | AVOID+1 [npc] | AVOID+2 [mob] | AVOID+3 [mob] | AVOID+4 [no src] | 40,000 @Ben (kerning-city, Helpful Stranger) |
| Earring | Crit | CRITDAMAGE+1 [npc] | CRITDAMAGE+2 [mob] | CRITDAMAGE+3 [mob] | CRITDAMAGE+4 [no src] | 40,000 @Flint (henesys, Helpful Stranger) |
| Earring | DEX | DEX+1 [craft] | DEX+2 [mob/quest/box] | DEX+3 [mob/quest/box] | DEX+4 [no src] | craft Arcforge 8 |
| Earring | INT | INT+1 [craft] | INT+2 [mob/quest/box] | INT+3 [mob/quest/box] | INT+4 [no src] | craft Arcforge 8 |
| Earring | LUK | LUK+1 [craft] | LUK+2 [mob/quest/box] | LUK+3 [mob/quest/box] | LUK+4 [no src] | craft Arcforge 8 |
| Earring | STR | STR+1 [craft] | STR+2 [mob/quest/box] | STR+3 [mob/quest/box] | STR+4 [no src] | craft Arcforge 8 |
| Gloves | Accuracy | ACC+1 [craft] | ACC+2 [mob] | ACC+3 [mob] | ACC+4 [no src] | craft Arcforge 9 |
| Gloves | Attack | WATK+1 [npc/mob] | WATK+2 [mob/quest] | WATK+3 [mob/quest/box] | WATK+4 [mob] | 40,000 @Flint (henesys, Guardian of the Village); 40,000 @Ben (kerning-city, Guardian of the Village) |
| Gloves | Crit | CRITRATE+1 [craft] | CRITRATE+2 [mob/quest] | CRITRATE+3 [mob/quest] | CRITRATE+4 [mob/quest] | craft Arcforge 9 |
| Gloves | Magic Attack | MATK+2 [npc/mob] | MATK+4 [mob/quest] | MATK+6 [mob/quest/box] | MATK+8 [mob] | 40,000 @Flint (henesys, Guardian of the Village); 40,000 @Ben (kerning-city, Guardian of the Village) |
| Hat | Accuracy | ACC+1 [npc/mob/craft/quest] | ACC+2 [mob/quest] | ACC+3 [mob/quest/box] | ACC+4 [quest] | 20,000 @Tulcus (warning-street); craft Arcforge 2 |
| Hat | HP | HP+10 [npc/craft] | HP+15 [mob] | HP+20 [mob] | HP+25 [no src] | 20,000 @Tulcus (warning-street); craft Arcforge 2 |
| Hat | MP | MP+10 [npc/craft] | MP+15 [mob] | MP+20 [mob] | MP+25 [no src] | 20,000 @Tulcus (warning-street); craft Arcforge 2 |
| Overall | DEF | WDEF+2 [npc/craft] | WDEF+4, MDEF+2 [mob/quest/box] | WDEF+6, MDEF+4 [mob/quest/box] | WDEF+8, MDEF+6 [no src] | 40,000 @Tulcus (warning-street); craft Arcforge 5 |
| Overall | DEX | DEX+1 [npc] | DEX+2 [mob/quest] | DEX+3 [mob/box] | DEX+4 [no src] | 40,000 @Flint (henesys, Distinguished Citizen) |
| Overall | INT | INT+1 [npc/mob] | INT+2 [mob/quest] | INT+3 [mob/box] | INT+4 [no src] | 40,000 @Ben (kerning-city, Distinguished Citizen) |
| Overall | LUK | LUK+1 [npc] | LUK+2 [mob/quest] | LUK+3 [mob/box] | LUK+4 [no src] | 40,000 @Ben (kerning-city, Distinguished Citizen) |
| Overall | STR | STR+1 [npc/mob] | STR+2 [mob/quest] | STR+3 [mob/box] | STR+4 [no src] | 40,000 @Flint (henesys, Distinguished Citizen) |
| Pet Equip | Jump | JUMP+1 [mob] | JUMP+2 [mob/quest] | JUMP+3 [mob/quest] | JUMP+4 [no src] | — |
| Pet Equip | Speed | SPEED+1 [mob] | SPEED+2 [mob/quest] | SPEED+3 [mob/quest] | SPEED+4 [no src] | — |
| Polearm | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| Shield | Accuracy | ACC+1 [craft] | ACC+2 [mob/quest] | ACC+3 [mob/quest] | ACC+4 [quest] | craft Arcforge 5 |
| Shield | DEF | WDEF+2 [npc/mob/craft] | WDEF+4, MDEF+2 [mob/box] | WDEF+6, MDEF+4 [mob/box] | WDEF+8, MDEF+6 [no src] | 20,000 @Tulcus (warning-street); craft Arcforge 5 |
| Shoes | Avoidability | AVOID+1 [npc] | AVOID+2 [quest] | AVOID+3 [quest] | AVOID+4 [quest] | 40,000 @Tulcus (warning-street) |
| Shoes | Jump | JUMP+1 [craft/quest] | JUMP+2 [mob/box] | JUMP+3 [mob/quest/box] | JUMP+4 [no src] | craft Arcforge 6 |
| Shoes | Speed | SPEED+1 [craft/quest] | SPEED+2 [mob/quest/box] | SPEED+3 [mob/quest/box] | SPEED+4 [quest] | craft Arcforge 6 |
| Spear | Attack | WATK+1 [npc] | WATK+2 [mob/quest] | WATK+4 [mob/quest] | WATK+5 [quest] | 60,000 @El Moth (victoria-road); 50,000 @Barun (orbis, COT2) |
| Staff | Magic Attack | MATK+2 [npc] | MATK+4 [mob/quest] | MATK+8 [mob/quest] | MATK+10 [quest] | 60,000 @El Moth (victoria-road); 25,000 @Barun (orbis, COT2) |
| Topwear | DEF | WDEF+2 [npc/mob] | WDEF+4, MDEF+2 [mob/box] | WDEF+6, MDEF+4 [box] | WDEF+8, MDEF+6 [quest] | 20,000 @Flint (henesys, Town Resident); 20,000 @Ben (kerning-city, Town Resident); 20,000 @Tulcus (warning-street) |
| Topwear | HP | HP+10 [craft] | HP+15 [mob/quest] | HP+20 [mob] | HP+25 [no src] | craft Arcforge 3 |
| Topwear | MP | MP+10 [craft] | MP+15 [mob] | MP+20 [mob] | MP+25 [no src] | craft Arcforge 3 |
| Wand | Magic Attack | MATK+2 [npc] | MATK+4 [mob/quest] | MATK+8 [mob/quest] | MATK+10 [quest] | 60,000 @El Moth (victoria-road); 25,000 @Barun (orbis, COT2) |

## Notes
- **Citizenship Lesser scrolls** (Flint, Henesys / Ben, Kerning; launch prices):
  - 20,000 at *Town Resident*: Topwear DEF, Bottomwear DEF
  - 40,000 at *Helpful Stranger*: Earring Crit Dmg (Henesys), Earring Evasion (Kerning)
  - 40,000 at *Distinguished Citizen*: Overall STR/DEX (Henesys), Overall LUK/INT (Kerning)
  - 40,000 at *Guardian of the Village*: Gloves Attack, Gloves Magic Attack (both towns)
  - MeowDB lists 10 "(Alt)" Lesser items. They are exactly the Nov 17 "tradable within account" list [OFFICIAL] S:NX-48255, which suggests the citizenship versions are separate item IDs. UNVERIFIED: whether the FM-tradable copy and the citizenship copy are different items in game.
- **Crafted scrolls (Arcforge):** Lesser only; a Scroll Crafting Catalyst gives a chance of Intermediate, Greater or Chaos of the same family (rate unpublished). Arcforge levels: Hat Acc/HP/MP 2 · Top HP/MP 3 · Bottom HP/MP 4 · Shield DEF/Acc, Overall DEF 5 · Shoes Jump/Speed 6 · Cape W/M DEF 7 · **Earring STR/DEX/INT/LUK 8** · **Gloves Accuracy/Crit Rate 9** · Cape STR/DEX/INT/LUK 10 (not yet available, cap is 9). Recipes: crafting/recipes-lv1-9.md. [COMMUNITY] S:MEOWDB-CRAFT
- **No NPC sells**: any Intermediate/Greater/Chaos; Cape STR/DEX/INT/LUK Lesser (mob/quest only until Arcforge 10); Earring stat Lessers (craft only); Gloves Crit Rate/Accuracy Lesser (craft only). → supply-limited, see market notes in changelog.
- **Chaos with no source**: Earring stat/Crit/Evasion, Overall stat/DEF, HP/MP families, Cape W/M DEF, Gloves Accuracy, Pet Equip, Shoes Jump. Sources exist for Gloves Attack/Magic Attack/Crit Rate Chaos (mob; Crit Rate also quest), all weapon Attack Chaos (quest), Cape stat/Accuracy Chaos (quest), Shoes Speed/Evasion Chaos (quest).
- Victoria Island weapon Lessers are sold by El Moth (victoria-road): 30,000 for one-handed and dagger, 60,000 for two-handed, claw, bow, crossbow, spear, polearm, wand and staff. COT2 Orbis prices (25k/50k) are stale; this resolves the old "25k/50k vs 30k/60k" gap: **30k/60k at launch on Victoria**.
- Expected gain per slot and Chaos survival: scrolls/scroll-system.md.
