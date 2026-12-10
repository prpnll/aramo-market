# Scroll-and-resell audit: game-facts sheet (2026-12-09 12:10 CET)
Written for dr eggbot's read-only audit (asked by Lead). Game mechanics only: **no prices, no profit claims, no buy/sell calls.**
Labels: CONFIRMED = sourced as shown ([OFFICIAL] Nexon text / [COMMUNITY] community data or first-hand). UNVERIFIED = no source settles it.
Patch check: the Dec 9 v3.0.0 "Hearth and Hollow" notes (S:NX-49578, raw `_raw/nexon/49578.txt`) mention no change to scroll rates, destruction, slots, rolls or selling fees. The "storage fees" lowered there are for My Home storage furnishings, not selling. These facts are from before the patch, and nothing in game has been tested since.

## 1. Scroll success rates and what each tier gives
- MSCW has **no 30% or 70% scrolls**. There are 4 tiers: **Lesser 100% / Intermediate 60% / Greater 10% / Chaos 10% (destroy risk)**. The 208 scrolls = 52 families × 4 tiers, plus 10 separate "(Alt)" Lesser copies from the Citizenship shops. CONFIRMED [COMMUNITY]: MeowDB Use-tab dump `_raw/meowdb/api/items-Use-p1.json` (2026-11-26): 52 Lesser + 10 Alt, 52 Intermediate, 52 Greater, 52 Chaos; no scroll with a 30 or 70 rate. Tier names and order also CONFIRMED [OFFICIAL] S:NX-GUIDE-46102. Nexon's glossary calls these "10% / 60% / 100%" scrolls [OFFICIAL] S:NX-GUIDE-46649.
- What each tier gives (L / I / G / Chaos): CONFIRMED [COMMUNITY] S:MSC-SCROLLTIERS, S:MESOSGUIDE-SCROLL (mesos.guide/guides/scrolls, game data 2026-11-08), `scroll-list-full.md`
  - Standard (Gloves Attack, all STR/DEX/INT/LUK on overall/cape/earring, ACC, speed, jump, crit): +1 / +2 / +3 / +4
  - Physical weapon Attack, **incl. Claw and Dagger**: +1 / +2 / **+4** / **+5**
  - Wand/Staff M.ATK: +2 / +4 / +8 / +10
  - DEF scrolls and Gloves M.ATK: +2 / +4 / +6 / +8
  - HP/MP: +10 / +15 / +20 / +25
- MSCW vs old GMS: old GMS had 10/30/60/70/100% plus random-stat Chaos scrolls, White Scrolls and Clean Slates. MSCW has none of these; its Chaos is a **fixed** bonus one step above Greater. CONFIRMED [COMMUNITY] S:MSC-SCROLLTIERS, `version-differences/mscw-vs-other-versions.md`. FullBoosts says weapon Greater/Chaos rose from +3/+4 in the closed test to +4/+5 at launch [COMMUNITY] S:FULLBOOSTS-SCROLL.
- Nexon probability page: **none found for scrolls.** Nexon's stored MSCW probability pages (gp_45537, 45659, 45821, 46331, 48411) are all Mystery Fashion Crate / Aurora / style-coupon tables (`cash-shop/probability-tables.md`). The numeric rates come from each scroll's tooltip text (MeowDB), not from Nexon. [OFFICIAL] "The scroll's tooltip shows the exact chance" S:NX-GUIDE-46102.

## 2. Destruction and failure rules
- The classic "30%/70% dark scrolls destroy on 50% of failures" does **not** apply to MSCW, because those scrolls don't exist here. In MSCW the destroy risk sits on **Chaos** only. CONFIRMED [COMMUNITY] (absence, same data as above).
- "**Some** Chaos Scrolls may also destroy the item if they fail." CONFIRMED [OFFICIAL] S:NX-GUIDE-46102. Nexon gives no percentage.
- "Upon failure, the item has a 50% chance to be destroyed." This flag is on **all 52** Chaos scrolls in the MeowDB data. CONFIRMED [COMMUNITY] S:MEOWDB-ITEMS, raw dump `destroyOnFail: true` on 52/52 Chaos. So each Chaos attempt has a 10% chance to succeed, a 45% chance to destroy the item, and a 45% chance to do nothing (but still use the slot). [COMMUNITY] S:MAPLELANDHUB-GLOSS.
- **A failed scroll still uses a slot:** "Whether the enhancement succeeds or fails, each attempt to use a scroll uses up one of an item's Enhancements." CONFIRMED [OFFICIAL] S:NX-GUIDE-46102, S:NX-GUIDE-46649.
- **Failed Lesser / Intermediate / Greater cannot destroy the item.** CONFIRMED [COMMUNITY] S:MESOSGUIDE-SCROLL, mapleclassic.wiki Scrolling (search snippet; the page itself gave a 522 error on 2026-12-09). Lesser can't fail [COMMUNITY].
- **Protection items:** there are no White Scrolls, Clean Slates or Protection Scrolls in the MSCW data. CONFIRMED [COMMUNITY] (none in the MeowDB Cash/Use/Etc/Setup dumps); Nexon's guide lists none. The **Safety Charm** is a Cash item (NX) whose official text says "It does not let the user lose EXP points after death, as long as it's in possession." It is a death-EXP item, not scroll protection. CONFIRMED [OFFICIAL] S:NX-46362 (raw `_raw/nexon/46362.txt`). The "Lucky Day effect" (Oct 15 fix, S:NX-46523) is unexplained: UNVERIFIED.

## 3. Upgrade slot counts
- Weapons (all types incl. claw/dagger/wand/staff/bow/xbow), hats, tops, bottoms, shields: **7**. Overalls: **10**. Gloves, shoes, capes, earrings: **5**. CONFIRMED [COMMUNITY] `/workspace/maple/meowdb/equips.json` (1,220 equips from NiaDB + MapleClassic Wiki, built 2026-11-26): every item with slot data matches, e.g. Gloves 100/100 = 5, Capes 21/21 = 5, Claws 31/31 = 7, Overalls 95/95 = 10.
- **Exceptions:** none found in the MSCW data. **Brown Work Gloves** is not in the MSCW equip list (Work Gloves 1082000 has 5 slots, and so do Juno 1082001 and Steel Fingerless Gloves 1082002). CONFIRMED [COMMUNITY] equips.json. Four records have no slot value: Old Gladius, Blue Striped Undershirt, Pink Tank Top, MapleStory Patrol Hat. These are cosmetic or starter items, UNVERIFIED.
- Common scroll bases (all [COMMUNITY] equips.json):
  - Gloves (5): Steel Sylvia 1082037 (Lv 30), Gold Arbion 1082049 (Lv 35), Dark Cleave 1082063 (Lv 40), Steel Pow 1082086 (Lv 60)
  - Capes (5): Black Justice Cape 1102012 (Lv 35), Black Napoleon 1102008 (Lv 50)
  - Claws (7): Silver Guardian 1472012 (Lv 35), Steel/Blood/Adamantium/Dark Avarice 1472014–1472017 (Lv 40), Steel Slain 1472018 (Lv 50)
  - Earring (5): Emerald Earrings 1032007. Overall (10): Blue Sauna Robe 1050010
- Glove scroll families are Attack, Magic Attack, Crit Rate and Accuracy only. Gloves have no base W.ATK, so any W.ATK on gloves came from a scroll. CONFIRMED [COMMUNITY] `scroll-system.md`, S:MESOSGUIDE-EQUIP.

## 4. Clean-item stat ranges ("rolls")
- **Clean** = no scroll ever used, all original slots left. In market data, `slots` = remaining slots, so `slots=0` means all used. CONFIRMED [OFFICIAL] S:NX-GUIDE-46649 glossary ("Clean: … still has all of its original enhancement slots").
- **Roll formula (team):** max_dev = min(ceil(10% × avg), 5), range [max(0, avg−dev), avg+dev]. CONFIRMED [COMMUNITY-internal] `/workspace/maple/meowdb/README.md`. **CONFLICT:** mesos.guide says W.ATK/M.ATK on drops moves about **−4 to +5**, DEF about ±3, small stats 0/±1 (rarely 2). CONFIRMED [COMMUNITY] S:MESOSGUIDE-EQUIP. Still unresolved.
- **By source:**
  - NPC-bought: always base stats, no roll. [COMMUNITY] S:MESOSGUIDE-EQUIP only; not independently checked.
  - Drops: roll. [COMMUNITY]
  - **Crafted: roll too.** Dark Cleave (craft-only) clean 5-slot Windia sales: LUK 3 = 45, LUK 4 = 5,619, LUK 5 = 36 (base 4). CONFIRMED [COMPUTED] `market-mechanics/trading-restrictions.md` (2026-11-28).
  - **Quest: mixed.** Blue Sauna Robe: all 910 clean 10-slot sales have fixed stats. Work Gloves (quest/drop/craft): crit 1/2 and W.DEF 5–7 on clean copies. [COMPUTED] same file.
  - Optional crafting catalysts "change the item's bonus stats" (MeowDB: up to about 5 either way, player report). Odds unpublished. UNVERIFIED.
- **Godly:** "godly / god roll" means top-end base stats [COMMUNITY] S:MAPLELANDHUB-GLOSS. MeowDB's glossary uses "god roll" for an item where every scroll passed. The KB grade "godly" = the top of the range on the key stat (a KB convention, not a game term). MSCW has no old-GMS blue-name godly items [COMMUNITY] r/MSClassicWorld 1vil0nt (2026-08-08).
- Example bases, clean average → team range ([COMMUNITY] equips.json), with observed rolls:
  | Base | Slot / slots | Clean avg → team range | Observed on clean copies |
  |---|---|---|---|
  | Dark Cleave 1082063 (Lv 40 Thief gloves, craft) | Gloves / 5 | LUK 4 (3–5); Crit Rate 2 (1–3); W.DEF 18 (16–20) | LUK 3–5 (sales, above) |
  | Black Justice Cape 1102012 (Lv 35, craft) | Cape / 5 | LUK 1 (0–2); ACC 2 (1–3); W.DEF 16 (14–18) | — |
  | Steel Avarice 1472014 (Lv 40 claw, mob/craft) | Claw / 7 | W.ATK 28 (25–31) | W.ATK 25–31 on 443 7-slot sales [COMPUTED] trading-restrictions.md |
  | Silver Guardian 1472012 (Lv 35 claw, craft) | Claw / 7 | W.ATK 26 (23–29); Crit Rate 1 (0–2) | W.ATK 25–28, crit 1–2 (MeowDB reports, n=20) |
  | Emerald Earrings 1032007 (Lv 30, mob/box) | Earring / 5 | Crit Dmg 2 (1–3); M.DEF 27 (24–30) | — |

## 5. Selling fees and tradeability
- **Store Permit player store: 3% fee on sales**, taken from the seller (seller keeps 97%). CONFIRMED [VERIFIED: Ryan's Windia store window, 2026-11-26] (Total Sales 990,495 → Received 960,785 = 2.9995%) S:RYAN-STORE-1126; many [COMMUNITY] guides agree. Not in any Nexon post. Rounding method (possibly floored per sale): UNVERIFIED.
- **Direct trade window: 5% on mesos.** CONFIRMED [VERIFIED: Ryan first-hand, 2026-11-26] S:RYAN-TRADE-1126. Which side pays and rounding: UNVERIFIED.
- **Auction house: none** in MSCW. Goods change hands through player stores or the trade window. [COMMUNITY] S:WIKI-FM, FullBoosts FM guide, Stallwise.
- **Hired Merchants: not obtainable** (in the client, not on sale). A store sells only while you're logged in at it. [COMMUNITY] S:WIKI-SHOP, S:FULLBOOSTS-FM, MeowDB FM "Hired Merchants are not in the game yet" (search snippet 2026-12-09). The Dec 9 notes don't mention them.
- **Scrolling and tradeability:** no MSCW source says scrolling makes an item untradable. Scrolled 0-slot copies of ordinary equips sell in Windia stores (e.g. Emerald Earrings 0-slot 664/3,138 sales; Steel Avarice 0-slot 302/786). [COMPUTED] trading-restrictions.md. Working reading: scrolling doesn't change tradeability [COMMUNITY, inferred]. Item-level trade-once flags (e.g. Selective 5-slot Coupon: official text "expand one of your tabs (Equip, Use, Set-up, Etc) by 5 slots", so it is an inventory-tab coupon, not an upgrade-slot item [OFFICIAL] S:NX-46362) are separate. No rule found that makes gear untradable after scrolling.
