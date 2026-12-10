# Flip Scout study: public-source knowledge (2026-12-09 ~17:40 CET)

Scope: MapleStory Classic World (MSCW), world Windia. Store fee 3% (net = g − floor(g×0.03)). Information only: no buy/sell calls, and nothing else under /workspace/maple was changed.
Source tags: **[MSCW]** = MapleStory Classic World source. **[OTHER: MapleRoyals]** = different classic private server, so numbers may differ. **[KB]** = team KB at `/workspace/maple/knowledge/` (its own source IDs are S:*).
Price caveat: prices marked "mcs" come from maplestory-classic.com item pages (Free Market median sale, page updated 2026-12-09 12:30 CET, all worlds mixed unless the page says otherwise; **Round 2 check: mcs tracks Windia-labelled sources, see R2.1**). They are public third-party figures, not our collector's Windia numbers, and were read before/around the Dec 9 16:00–20:00 maintenance. Refresh from Windia data before acting.

## Top findings
1. **Gloves Attack Scroll: Intermediate is the top scroll market.** mcs median 2,099,999 (+180% since Oct 15), 9,069 recorded sales. Sources listed: Jr. Boogie 1/2 (Lv 35) and Mushmom (Lv 40), plus the quests Collecting 150 Cursed Dolls (Lv 36) and Jane's Final Challenge (Lv 44). https://maplestory-classic.com/market/gloves-attack-scroll-intermediate [MSCW]
2. **Equips are priced by stats, crit roll and slots left, not by name.** Windia Work Gloves: clean 1,500–2,000, "Clean, +1 Crit Rate" 719K–1M (44 sold), +2 ATT 600K–750K, +4 ATT or more 3M–4.78M. A player merching log made the same discovery: crit-2 Work Gloves bought at 2–5k sold for ~200k. https://maplefm.gg/item/work-gloves/ · https://www.reddit.com/r/MSClassicWorld/comments/1xilkvx/one_month_of_merching/ [MSCW]
3. **Craft-to-sell gloves and wands barely clear cost at public medians.** Buying all inputs at market: Dark Cleave ≈ 44,200 in vs ≈ 45,590 net out (+1.4k). Steel Sylvia ≈ 12,136 vs ≈ 13,580 (+1.4k). Fairy Wand ≈ 66,618 vs ≈ 77,600 (+11k, thin Fairy Wing sales n=7). Recipe inputs [KB] https://meowdb.com/msclassic/crafting ; prices mcs (§4 material list). [MSCW]

## 1. Crafting recipes, materials, NPC fees
- Six professions: Smithing, Weaponcrafting, Tailoring, Woodcrafting, Leatherworking, Arcforge. Only **Arcforge crafts scrolls, and only Lesser**. Craft level N needs character level 5×N; the cap is Lv 9 since Nov 17. https://meowdb.com/msclassic/crafting · [KB] `crafting/README.md` [MSCW]
- Refine (NPC fee): Ingot = 5 ore + 100–500; Gem = 1 ore + 200–1,200; Processed Leather = Leather ×5 + 100; Processed Parchment = Leather ×3 + 200. https://maplestory-classic.com/guides/scroll-crafting-guide · [KB] `market-mechanics/money-methods-mechanics.md` [MSCW]
- Arcforge Lesser-scroll recipes all use Processed Parchment ×1 + Fragment of Magic ×10 + 3 gems. Fee 10,000 (Lv 2–7), 20,000 (Lv 8 earring stat Lessers), 30,000 plus Fragment ×45 (Lv 9 Gloves Accuracy / Crit Rate Lessers). Cape stat Lessers are Lv 10 and cannot be made yet. [KB] `crafting/recipes-lv1-9.md` · https://maplestory-classic.com/guides/scroll-crafting-guide [MSCW]
- Equipment recipes that come up in merching [KB] `crafting/recipes-lv1-9.md` (MeowDB):
  | Output | Craft | Inputs | Fee |
  |---|---|---|---|
  | Work Gloves | Tailoring 2 | Processed Cloth ×4, Spool of Thread ×6 | 1,200 |
  | Steel Sylvia (Lv 30 thief gloves) | Leatherworking 6 | Processed Leather ×6, Iron Ingot ×4, Spool ×18 | 3,600 |
  | Dark Cleave (Lv 40 thief gloves) | Leatherworking 8 | Processed Leather ×8, Black Crystal ×6, Drake Skull ×40, Spool ×24 | 8,400 |
  | Black Justice Cape | Tailoring 7 | Processed Cloth ×9, Moon Rock ×1, Black Crystal ×3, Spool ×21 | 6,000 |
  | Fairy Wand | Arcforge 8 | Topaz ×8, Sapphire ×3, Diamond ×3, Fairy Wing ×1, Screw ×24 | 9,500 |
  | Steel Avarice (Lv 40 claw) | Weaponcrafting 8 | Bronze Ingot ×4, Iron Ingot ×4, Processed Leather ×60, Screw ×24 | 11,500 |
  Dec 9 v3.0.0 adds Weaponcrafting recipes Fireman's Axe and War Hammer (Lv 6), Blue Counter and Jacker (Lv 8). Ingredients not listed. https://www.nexon.com/maplestory/news/update/49578/december-update-hearth-and-hollow-patch-notes [OFFICIAL, MSCW]
- **Catalysts are optional.** The Scroll Crafting Catalyst can upgrade a Lesser craft to Intermediate/Greater/Chaos at an **unpublished** rate. An Oct 15 study found **every priced Lesser row negative with a catalyst at market price**. https://maplestory-classic.com/guides/scroll-crafting-guide [MSCW, old prices]
- Monster Book: not in MSCW. https://mxdcw.top/en/classic-world/ [MSCW]

## 2. NPC buy/sell prices that matter for arbitrage
- **Scrolls:** NPCs pay **1 meso** for every scroll. NPC shops sell **Lessers only**: El Moth 30,000 (1H/dagger Attack) / 60,000 (2H, claw, bow, wand, staff…); Tulcus 20,000–40,000 (hat/DEF/shoes/cape); Citizenship shops (Flint/Ben) Gloves Attack Lesser 40,000 at Grade 9 / Lv 52, **account-tradable only**. [KB] `market-mechanics/money-methods-mechanics.md`, `scrolls/scroll-list-full.md` [MSCW]
- **Potions:** NPC shop Red 50, Orange 150, Blue 220, White 350. NPC sell-back is 10%. Buff potions 500 shop / 250 sell-back. HP/MP potions trade **below** NPC shop price in Windia (Orange ~139), so NPC→shop potion flips don't work. [KB] same file [MSCW]
- **Ores/gems:** ingot NPC sell equals the refine fee. Refining and then selling to an NPC loses money for every mineral and for every gem except Black Crystal (ore NPC 500 + fee 1,200 → refined NPC 2,500). [KB] [MSCW]
- **Players pay ≫ NPC** (Club FM, Dec 8, NPC vs typical player sale): Pan Lid 2,000 vs 156K; Scroll Crafting Catalyst 1,000 vs 130K; Armor Catalyst 1,000 vs 115K; Black Napoleon 13.2K vs 300K. https://maplefm.gg/guides/make-mesos/ [MSCW]
- **Buy-from-NPC candidates:** GameMargins lists Dexterity Potion (NPC 500 vs "FM 5,000", few reports) and Salad (220 vs 999). **Conflict:** mcs median *sales* are Dexterity Potion 260 and Salad 200, so these are unverified. **Round 2: resolved, flip not supported (R2.2).** https://gamemargins.com/maplestory-classic/npc-trade · https://maplestory-classic.com/market/dexterity-potion [MSCW]
- **NPC-floor flip:** buy a player listing priced below what the NPC pays, then sell it to the NPC. The safest flip, but low volume: one player made ~50k in a week. https://mesolens.app/guides/how-to-make-mesos/ · reddit merching log in §5 [MSCW]
- Happyville **Rudi's shop** (from Dec 9): tradable, permanent decorations, 100 (numbers/symbols) or 150 (ornaments, bulbs, candles…). Nexon v3.0.0 notes [KB] `_raw/nexon/49578.txt` [OFFICIAL, MSCW]

## 3. Scroll and equipment flip mechanics
- **Tiers:** Lesser 100% / Intermediate 60% / Greater 10% / Chaos 10% with a 50% destroy chance on failure. **No 30%/70% scrolls, White Scrolls or Clean Slates in MSCW.** Every attempt, pass or fail, uses one slot [OFFICIAL Nexon guide 46102]. Gloves Attack gain by tier: +1 / +2 / +3 / +4. https://www.nexon.com/maplestory/game/mscw/maple-guides/all/46102 · https://ms-classic.com/guides/scroll-tiers-lesser-intermediate-greater-explained [MSCW]
- **Slot counts:** weapons/hats/tops/bottoms/shields 7; overalls 10; gloves/shoes/capes/earrings 5. **Expected gain per slot:** Intermediate 1.2 > Lesser 1.0 > Greater 0.3. Thief demand centres on Gloves Attack, Claw Attack, Gloves Crit Rate, Cape/Earring/Overall LUK. [KB] `scrolls/scrolling-audit-facts-2026-12-09.md`, `scrolls/scroll-system.md` [MSCW]
- **Scroll prices and trend (mcs, Dec 9):**
  | Scroll (Intermediate unless noted) | Median sale | Trend | Sources listed |
  |---|---|---|---|
  | Gloves Attack | 2,099,999 | +180% since Oct 15 | Jr. Boogie 1/2, Mushmom |
  | Overall Armor LUK | 899,998 | +237% | Drake, Mano |
  | Claw Attack | 786,500 | +680% | Zombie Mushroom |
  | Dagger Attack | 689,438 | +1,146% | Lorang |
  | Cape LUK | 493,500 | +116% | Golden Stirge, Shade |
  | Gloves Magic Attack | 399,999 | +33% | Raffle |
  | Bow Attack | 365,000 | +1,420% | Stone Golem |
  | Earring LUK | 150,000 | +525% | Stumpy, Rafflesia |
  | Gloves Attack **Greater** | 835,000 | +315% | Tortie; Jane's Final Challenge |
  | Gloves Attack **Lesser** | 618,888 | — | — |
  Links: https://maplestory-classic.com/market/claw-attack-scroll-intermediate , https://maplestory-classic.com/market/gloves-attack-scroll-greater (same pattern for the other scrolls) [MSCW]
  Reading: Greater (10%) Gloves Attack sells for **less** than Intermediate (60%), in line with its lower expected gain per slot.
- **Clean vs scrolled:** "A clean item's price tells you little about a scrolled one." Slots left add value, and each attack point over the clean roll adds a lot. https://cozy.markets/guides/price-scrolled-equips [MSCW]. Scams and mistakes to check: "Scrolled vs clean — check slots and stats on gear before you buy"; "Greater sounds better than Intermediate, but it's the 10% gamble." https://www.mapleclassicguide.com/free-market/ [MSCW]
- **Crafted bases (mcs median, mixed rolls):** Dark Cleave 46,999 · Steel Sylvia 14,000 · Fairy Wand 79,999 · Black Justice Cape 44,999 · Emerald Earrings 9,999. https://maplestory-classic.com/market/dark-cleave (same pattern for the others) [MSCW]
- **Tradable NX:** Mystery Hair Coupon mcs median 199,999 (Dec 9 daily 196,000); **trade-once** (bought-from-player copies can't be resold; no trade under 25 h to expiry); Dec 9 pool to Dec 23 08:59 CET. Mystery Fashion Crate (Dec 2 pool) mcs median 118,182, ends Dec 16 08:59 CET; rewards tradable or 1 Aurora Stamp **before equipped**. https://maplestory-classic.com/market/mystery-hair-coupon · https://meowdb.com/msclassic/item-db/1511 · https://www.u4n.com/news/maplestory-classic-world-december-9-cash-shop-update.html [MSCW]

## 4. Drop tables for cheap inputs and scrolls (no MSCW drop rates are published)
- **Scroll droppers:** see the "Sources listed" column in §3 (player-reported; incomplete). Quest scrolls worth knowing: Jane and the Mushroom (Lv 20, random Intermediate weapon Attack), KPQ Proof of Companionship (Intermediate earring stat), Cursed Dolls 150 / Jane's Final Challenge (Gloves Attack Inter/Greater). https://ms-classic.com/guides/how-to-make-mesos [MSCW]
- **Crafting catalysts:** Mano, Stumpy, Mushmom, Shade, Zombie Mushmom. https://metacw.com/db/item/4130003 [MSCW]
- **Fragment of Magic:** Octopus (Lv 12, 4.35%) and Green Mushroom (Lv 14, 0.81%). The rates are as printed by the guide; they are probably reference data. https://maplestory-classic.com/guides/scroll-crafting-guide [MSCW]
- **Dragon Skin** (23 recipes): Drake 7%, Red Drake 5%, Copper Drake 3%. These are "old KMS reference data". NPC 200. https://maplelandhub.com/classic/en/item/4000050 [MSCW drop list; rates reference]
- **Drake Skull** (Dark Cleave input): Copper Drake, Drake, Red Drake. mcs 47. https://metacw.com/db/item/4000036 [MSCW]
- **Material prices (mcs median):** Processed Leather 460 · Processed Parchment 477 · Fragment of Magic 150 · Leather 75 · Spool of Thread ~10 (Dec 9 daily) · Iron Ingot 1,399 · Black Crystal Ore 3,444 · Black Crystal 5,000 · Topaz 395 · Sapphire 620 · Diamond 1,390 · Screw 166 · Fairy Wing 43,944. https://maplestory-classic.com/market/drake-skull , https://maplestory-classic.com/market/fairy-wing (same pattern) [MSCW]
- **Dec 9 supply change [OFFICIAL]:** "Increased the number of monsters that can drop Mokbi, Tobi and Steely", and "Decreased the drop rate of certain items from monsters whose respawn times were reduced." Star recharge costs rose 1.67×–2.44× (Mokbi 500→1,000 as printed). Mokbi mcs daily median went from 274,000 (Dec 8) to 220,000 (Dec 9). https://henesys.gg/updatenotes/hearth-and-hollow [MSCW]. Mokbi are Ryan's personal-use stars, so they are not a flip candidate.

## 5. Public flipping guides and videos: concrete tactics
- **HeneFM flipping guide:** the resell estimate is the lower of the recent sale median and the cheapest competing ask. Profit is after the 3% fee. Check how long ago a listing was seen, and check sales per day for resale speed. https://henefm.com/guides/flipping [MSCW]
- **U4N merching:** convenience selling near quest/grind spots; sniping quiet FM rooms; lowballing megaphone sellers (example: Earring LUK scroll 85K→115K); buying at quest-reward/drop locations; rotation forecasting. Liquidity first. https://www.u4n.com/news/maplestory-classic-world-merching-guide-5-best-strategies.html [MSCW]
- **Reddit "One month of merching" (FunkyDealer, Oct):**
  - Specialize in 1–2 items (week-1 ore flips died by week 2 as supply grew).
  - Match smega "B>" prices to cheaper listings seen earlier; don't stock up before a buyer exists.
  - Hunt crit/stat rolls others miss, and **always check slots left**. Founders' NX rose when it left rotation.
  https://www.reddit.com/r/MSClassicWorld/comments/1xilkvx/one_month_of_merching/ [MSCW]
- **Mapleclassicguide:** "Listings sit about 40% above what really sells." Price at or just under recent sold prices, and sell where buyers already are. https://www.mapleclassicguide.com/free-market/ [MSCW]
- **MapleRoyals forum (other server):** keep your own logs of every item; run a fixed buy-store at the same location every day (e.g. a refined-ore buyer); be wary of event-driven predictions. https://royals.ms/forum/threads/are-there-any-stable-and-profitable-methods-to-earn-meso-from-fm.205247/ **[OTHER: MapleRoyals, 2022–23]**
- **YouTube** (captions came back empty, so only titles/descriptions read): "Where to Farm Mesos After Forgotten Hollow, Class by Class" (Nov 27) has chapters on one-time Gloves Attack 60% scroll quests and "Windia Crafting Traps" https://www.youtube.com/watch?v=7AjYx-wZkhM ; a Short says sell drops to players, never below NPC price https://www.youtube.com/watch?v=-acuqYGN56s . No YouTube video specifically on FM flipping was found.
- **Store uptime:** a store sells only while its owner is logged in; no Hired Merchants yet [KB] `market-mechanics/free-market-and-stores.md`. IGGM's "sells overnight" tip (https://www.iggm.com/news/maplestory-classic-world-how-to-make-mesos-by-merching-as-a-beginner) conflicts with this.

## 6. Events, maintenance, crate rotations (Dec 2026)
- **Dec 9 maintenance:** v3.0.0 "Hearth and Hollow", 16:00–20:00 CET. https://mscwmegaphone.com/patch-notes [MSCW]
- **Cash Shop after Dec 9:** Mystery Hair Coupon 5,500 NX / Face 3,500 NX to Dec 23 08:59 CET; Holiday Store Permit 1,200 NX (30 days, **18 items**) to Dec 30 08:59 CET; Aurora stamp holiday coupons (tradable coupon, bound result) to Dec 29. https://mesoindex.com/news/classic-world-cash-shop-update-dec-9 [MSCW, mirror of Nexon]
- **Mystery Fashion Crate (Dec 2 pool)** ends **Dec 16 08:59 CET**. **No replacement crate announced** as of Dec 9. https://ms-classic.com/fashion/crates [MSCW]
- **Happyville** Dec 9 → Jan 5: ornaments "tradable, permanent" (Rudi 100–150); Rudolph's Horn (helmet, 7 slots) tradable within world, permanent; Magic Christmas Socks tradable within world (expire Jan 5), 5 socks = random ornament, 10 = treat, 30/80/100 = furniture. Nexon v3.0.0 notes [KB] `_raw/nexon/49578.txt` [OFFICIAL, MSCW]
- **New Year Hill** Dec 31 → Jan 1, meso shop: Mysterious Loveletter (Fame +27) 100,000, limit 1; Happy New Year! Buff 2,000 (limit 10); fireworks 1,000 / 2,500. All tradable within world, 7 days. Same notes [OFFICIAL, MSCW]
- **Winter Box** Jan 6 → Jan 19: Winter Box tradable within world. Sky/Aqua/Silver Snowboard (polearm) "tradable, permanent". Same notes [OFFICIAL, MSCW]
- Other deadlines: Moon Bunny PQ Dec 10 00:59 CET; New Journey check-in Dec 17 00:59 CET; Aurora Stamp S1 Jan 13, 2027. [KB] `events/current-events.md`

## Proposals for Ryan
1. **Scroll-source sniping, Gloves Attack Intermediate.** Idea: watch for underpriced listings near its sources (Jr. Boogie/Mushmom maps, shops by the Cursed Dolls/Jane quest NPCs). Why: most liquid high-value scroll (9,069 sales, ~2.1M, rising); guides name buying at quest-reward spots. Confirm with: Windia listing spread vs Windia sale median, and how many below-median listings appear per day. Sources: https://maplestory-classic.com/market/gloves-attack-scroll-intermediate · https://www.u4n.com/news/maplestory-classic-world-merching-guide-5-best-strategies.html
2. **Roll/slot-aware equip scanning.** Idea: flag cheap clean crit+1 Work Gloves and +ATT gloves with slots left. Why: clean crit+1 WG 719K–1M vs ~2k average clean. Confirm with: Windia sales split by crit roll and slots. Source: https://maplefm.gg/item/work-gloves/
3. **Tradable NX around rotation ends (crate Dec 16, style coupons Dec 23).** Idea: see whether they reprice after supply ends, as founders' NX did in October. Trade-once means only first-hand copies can be flipped. Confirm with: daily Windia medians before/after each end. Sources: https://ms-classic.com/fashion/crates · https://www.reddit.com/r/MSClassicWorld/comments/1xilkvx/one_month_of_merching/
4. **Happyville ornaments (Rudi 100–150, tradable, permanent).** Idea: could resell above NPC cost to decorators. Confirm with: first Windia player sales (none public yet; unverified). Source: https://www.nexon.com/maplestory/news/update/49578/december-update-hearth-and-hollow-patch-notes
5. **Craft-to-sell: not supported at public medians.** Dark Cleave and Steel Sylvia ≈ +1.4k each before time; Fairy Wand ≈ +11k rests on thin Fairy Wing data (n=7). Revisit only if Windia input asks fall well below these. Sources: https://meowdb.com/msclassic/crafting · https://maplestory-classic.com/market/fairy-wand
## Round 2 (2026-12-09)

### R2.1 World check: do the maplestory-classic.com (mcs) medians mix worlds?
- **No label on mcs:** the market index, item pages, FAQ, About, attribution page and daily report don't name a world for the prices. `?world=zenith`, `?world=windia` and `?server=zenith` on https://maplestory-classic.com/market/steel-slain give the same 1,199,999. `/market/zenith/steel-slain` returns 404, and the sitemaps have no world pages. The mcs FAQ counts "Windia and Zenith" but doesn't say which world its prices cover.
- **Two public sites split by world:**
  - Club FM (maplefm.gg): https://maplefm.gg/windia/ ("Windia server · updated December 8, 2026") and https://maplefm.gg/zenith/. Its FAQ: "Are Windia prices the same as Zenith? No. Each world has its own Free Market and its own prices. This page is Windia only." Item pages are headed "MapleStory Classic · Windia · …" and have a separate "Zenith price" block.
  - MapleOwl: world selector "Windia | Zenith". **https://mapleowl.io/w/80/ = Windia**, **https://mapleowl.io/w/81/ = Zenith**. Its sold median is the last 24 h of sales.
- **Comparison (same day, Dec 9):**
  | Item | mcs median sale | MapleOwl Windia | MapleOwl Zenith | Club FM Windia clean | Club FM Zenith clean |
  |---|---|---|---|---|---|
  | Black Napoleon | 299,999 | 285,277 | 658,333 | 300K | 696,969 |
  | Dark Cleave | 46,999 | 48,899 | 59,999 | 47.2K | 69,999 |
  | Emerald Earrings | 9,999 | 15,000 | 45,000 | 9,999 | 40K |
  | Squishy Shoes | 27,999 | 48,499 | 150,000 | 20K–30K | 150,000 |
  | Blue Sauna Robe | 111,111 | 119,999 | 48,000 | 90K | 40,000 |
  | Work Gloves | 1,949 | 4,555 | 3,399 | 1,986 | 2,799 |
  | Blue Calas | 52,444 | — | — | 50K–70K | 30,000 |
  Links: https://maplestory-classic.com/market/black-napoleon · https://mapleowl.io/w/80/item/1102008-black-napoleon · https://mapleowl.io/w/81/item/1102008-black-napoleon · https://maplefm.gg/item/black-napoleon/ (same URL pattern for the others)
- **Verdict:** mcs is **Windia-dominated** (inferred, not stated). Where the worlds differ a lot (Black Napoleon, Emerald Earrings, Squishy Shoes, Blue Sauna Robe, Blue Calas), mcs sits near Windia and far from Zenith. Why it tracks Windia: MapleOwl lists 58,401 Windia listings vs 2,746 Zenith (https://mapleowl.io/); Club FM has seen 86,730 Windia sales vs 18,884 Zenith. Whether a few Zenith sales are included is **still undisclosed**. Also note that mcs and MapleOwl mix all rolls, while Club FM's clean rows are clean copies only.
- **How to get Windia prices:** open the Club FM item page and read the header "MapleStory Classic · Windia" (the Zenith block is separate), or use the MapleOwl Windia URL `/w/80/item/<id>-<slug>`.

### R2.2 Other round-1 unverified items, re-checked
- **Dexterity Potion / Salad NPC flip (round 1 §2): resolved, not supported.** Club FM Windia: Dexterity Potion sells for 249–259 (65 sales), and the NPC pays 250. Salad sells for 200 (34 sales). mcs: Dexterity Potion 260, Salad 200. Both are at or below the NPC shop price (500 / 220). The GameMargins "FM 5,000 / 999" figures come from asking prices ("few reports"). https://maplefm.gg/item/dexterity-potion/ · https://maplefm.gg/item/salad/ · https://gamemargins.com/maplestory-classic/npc-trade
- **Happyville ornaments (proposal 4): still unverified.** Happyville opens with the end of the Dec 9 16:00–20:00 CET maintenance. No ornament item pages on Club FM or mcs (404), and search found no player sales. The NPC pays 75 per Santa/Rudolph Ornament; Rudi sells them for 150. https://maplestory.quest/items/3992000/Santa-Ornament
- **Drop rates (Fragment of Magic, Dragon Skin): still reference only.** No new public MSCW rates found.

### R2.3 Roll-and-slot ladders (Windia)
Source is Club FM "Price by grade" tables unless noted. Grade price = "the middle of the last 7 days of sales, or asking prices where there are under 2 sales" (https://maplefm.gg/how-it-works.html). n = sales seen; "ask" = listings only. "+k" = total over base stats. **Slots left:** Club FM has only a "Slots used, no gain" bucket. MapleOwl shows slots left on each sale, but logged out it shows only "the latest 10 of N detected sales", too few for a ladder. Examples from those rows (MapleOwl Windia):
- **Gloves, Dark Cleave** https://maplefm.gg/item/dark-cleave/ : Clean 45K–50K (60) · Clean +1 Crit Rate 700K–920K (4) · Slots used, no gain 20K–38.2K (40) · +2 ATT 1M–1.25M (4) · +3 ATT 1.25M–1.55M (2) · +4 ATT or more 2.57M–19.2M (8) · +1 Crit 58.3K–133K (3) · +3 Crit or more 289K–425K (13). MapleOwl rows: clean 5 slots 49,000; 4 slots 22,222 (×3) and 29,999; CRT +5 0 slots 280,000–299,999; WAT +7 0 slots 7.1M. https://mapleowl.io/w/80/item/1082063-dark-cleave?tab=sales
- **Gloves, Steel Sylvia** https://maplefm.gg/item/steel-sylvia/ : Clean 12K–15K (66) · Clean +1 Crit Rate 133K (1) · Slots used, no gain 10.6K–13.7K (6) · +3 Accuracy 37K–79K (2)
- **Gloves, Gold Arbion** https://maplefm.gg/item/gold-arbion/ : Clean 12K–15K (48) · Slots used, no gain 11.6K–13.3K (3) · +6 ATT 4.77M–4.92M (ask, 2)
- **Gloves, Steel Pow** https://maplefm.gg/item/steel-pow/ : Clean 140K–175K (32) · Clean +1 DEX 409K–435K (4) · Clean −1 DEX 54.2K–82.5K (3) · Slots used, no gain 40K–80K (5) · +1 Crit 233K (1) · +5 Crit 338K–346K (2). Page shows "▲ 90% in 24h"; treat with care.
- **Gloves, cheap ones:** Steel Fingerless Gloves clean 1,850–2,025 (28), Clean +1 Crit 3,500–5,750 (8) https://maplefm.gg/item/steel-fingerless-gloves/ · Juno clean 1,300–1,600 (17), Clean +1 Crit 3,249–4,999 (4) https://maplefm.gg/item/juno/ · Black Cat Gloves clean 2,725–3,000 (32) https://maplefm.gg/item/black-cat-gloves/
- **Shoes, Squishy Shoes** https://maplefm.gg/item/squishy-shoes/ : Clean 20K–30K (82) · Clean +1 DEX 82.5K–104K (14) · Clean +1 INT 92.2K–125K (10) · Clean +1 LUK 200K–300K (9) · Clean +1 STR 237K–300K (4) · Clean −1 INT 17.5K–21.1K (7) · Slots used, no gain 10K–18K (28) · +3 Speed or more 129K–262K (16). MapleOwl rows: clean 5 slots 22,000–24,999; INT +1 5 slots 90,000; STR +1 5 slots 222,222. https://mapleowl.io/w/80/item/1072128-squishy-shoes?tab=sales
- **Shoes, others:** Gold Moon Shoes clean 18K–21.1K (31) https://maplefm.gg/item/gold-moon-shoes/ · Green Hunter Boots clean 2,499–2,999 (25), Clean +1 STR 3,030–6,250 (6) https://maplefm.gg/item/green-hunter-boots/ · Green Woodsman Boots clean 800–1,000 (16) https://maplefm.gg/item/green-woodsman-boots/ · Blue Woodsman Boots clean 900–1,050 (3) https://maplefm.gg/item/blue-woodsman-boots/ · Red Moon Shoes clean 8,500–9,400 (3) https://maplefm.gg/item/red-moon-shoes/
- **Capes, Black Napoleon** https://maplefm.gg/item/black-napoleon/ : Clean 289K–305K (90) · Clean +1 LUK 1.47M–1.57M (8) · Clean +1 Accuracy 335K–370K (8) · Clean −1 LUK 63.9K–82.2K (8) · Clean −1 Accuracy 248K–258K (7) · Slots used, no gain 93K–133K (29) · +1 LUK 200K–275K (3) · +2 LUK 350K–562K (3) · +3 LUK or more 1.1M–2.9M (17). MapleOwl rows: clean 5 slots 280,000, 299,999 and 369,999; 4 slots, W.DEF −1/−3, 97,999 and 199,999; 3 slots, no stat gain, 65,000; LUK +4 0 slots 600,000; LUK +6 0 slots 1,700,000. https://mapleowl.io/w/80/item/1102008-black-napoleon?tab=sales
- **Capes, others:** Black Justice Cape clean 40K–45K (52) · Slots used, no gain 37.1K–41.4K (8) · +3 LUK 475K–1M (3) · +5 LUK or more 1.54M–3.01M (2) · +5 Accuracy 141K–180K (4) https://maplefm.gg/item/black-justice-cape/ · Green Napoleon clean 88.9K–105K (104) · Clean +1 DEX 700K–750K (7) · Clean +1 Accuracy 100K–150K (13) · Slots used, no gain 29.4K–43.5K (19) · +5 STR or more 400K–500K (5) · +3 DEX or more 717K–937K (4) https://maplefm.gg/item/green-napoleon/
- **Overalls, Blue Sauna Robe** https://maplefm.gg/item/blue-sauna-robe/ : Clean 78.4K–100K (175) · Slots used, no gain 9,999–20K (64) · +3 LUK 33.7K–48.5K (12) · +6 LUK 197K–200K (4) · +7 LUK or more 889K–3M (5) · +3 DEX 700K–900K (5). MapleOwl rows: clean 10 slots 119,999, 125,000, 139,999; clean 9 slots 20,000; clean 8 slots 39,999; INT +3 9 slots 399,999. https://mapleowl.io/w/80/item/1050010-blue-sauna-robe?tab=sales
- **Overalls, Blue Calas** https://maplefm.gg/item/blue-calas/ : Clean 50K–70K (79) · Clean +1 INT 192K–243K (15) · Clean +2 INT 895K–995K (3) · Clean −1 INT 21.7K–27.2K (2) · Slots used, no gain 30K–43K (9) · +1 INT 61.6K–82.5K (8) · +3 INT or more 800K–2.2M (3)
- Reading: a clean copy with a +1 lucky roll is worth far more than a scrolled copy with the same +1. Examples: Black Napoleon "Clean, +1 LUK" 1.47M–1.57M vs scrolled "+1 LUK" 200K–275K. Slots left alone matter: Black Napoleon with no stat gain and 3 slots sold for 65,000, vs clean with 5 slots at 280,000–369,999 (single MapleOwl rows).

### Proposals for Ryan (round 2)
6. **Use Windia-labelled sources for checks.** Check prices against Club FM item pages (header "Windia") or MapleOwl `/w/80/`. Treat mcs as a Windia proxy, not a confirmed Windia figure. Source: https://maplefm.gg/windia/ · https://mapleowl.io/w/80/
7. **Look at clean +1 LUK/INT/Crit base rolls on capes, overalls and shoes, not just gloves.** Examples: Black Napoleon Clean +1 LUK 1.47M–1.57M (8) vs clean 289K–305K; Blue Calas Clean +1 INT 192K–243K (15) vs clean 50K–70K; Squishy Shoes Clean +1 LUK 200K–300K (9) vs clean 20K–30K. Confirm with: Windia sales per roll and slots left from our own collector. Source: https://maplefm.gg/item/black-napoleon/
8. **Record slots left on each equip.** Public grade tables don't split by slots left. Single MapleOwl rows suggest clean copies with fewer slots sell for less (Black Napoleon above). Confirm with: our own Windia sale data by slots left. Source: https://mapleowl.io/w/80/item/1102008-black-napoleon?tab=sales
## Round 3 (2026-12-09)

All data below is from public **Windia** pages of Club FM (maplefm.gg; "Windia server · updated December 8, 2026") and MapleOwl (`/w/80/`), unless marked. Read Dec 9, ~18:20 CET, **during the 16:00–20:00 CET maintenance, so every figure is from before v3.0.0 went live**. Club FM grade price = "the middle of the last 7 days of sales, or asking prices where there are under 2 sales". n = sales seen.

### R3.1 Still-unverified items from rounds 1–2
- **Happyville ornaments: can't be closed yet.** The MapleOwl Windia pages for Santa and Rudolph Ornament say "no detected sales on the MapleStory Classic Free Market in Windia yet. 0 listings up now" (newest scan received 2 h ago). Club FM has no ornament pages (404). Happyville opens when maintenance ends at 20:00 CET. Baseline: NPC pays 75, Rudi sells at 150. https://mapleowl.io/w/80/item/3992000-santa-ornament
- **Drop rates: partly closed.** Club FM Windia gives Fragment of Magic "Best measured drop: Octopus (Lv 12), 4.35% in players' counts"; its drop list also shows Green Mushroom (Lv 14) 0.81%. It labels these "Drops reported by players, with rates where enough kills were counted", so they are player counts, not official rates. **Dragon Skin: still no rate** on Club FM (drop list only: Copper Drake quest-only, Drake, Red Drake). https://maplefm.gg/item/fragment-of-magic/ · https://maplefm.gg/item/dragon-skin/
- **mcs world mix (R2.1):** still undisclosed by mcs itself. Use the Windia-labelled sources instead.

### R3.2 Item classes and stat rolls with real premiums (Windia, Club FM grades)
Ranked by how many times the average clean price the roll sells for, with n. Midpoints of the published ranges.
| Rank | Item · roll | Roll price (n) | Clean price (n) | ≈ × clean |
|---|---|---|---|---|
| 1 | Work Gloves · Clean +1 Crit Rate | 719K–1M (44) | 1,500–2,000 (84) | ~490× |
| 2 | Dark Cleave · Clean +1 Crit Rate | 700K–920K (4) | 45K–50K (60) | ~17× |
| 3 | Emerald Earrings · Clean +1 Crit Damage | 125K–150K (26) | 8,888–9,999 (309) | ~15× |
| 4 | Squishy Shoes · Clean +1 LUK | 200K–300K (9) | 20K–30K (82) | ~10× |
| 5 | Pansy Earrings · Clean +1 Crit Damage | 350K–389K (21) | 55K–70K (217) | ~6× |
| 6 | Black Napoleon (cape) · Clean +1 LUK | 1.47M–1.57M (8) | 289K–305K (90) | ~5× |
| 7 | Blue Calas (overall) · Clean +1 INT | 192K–243K (15) | 50K–70K (79) | ~3.6× |
| 8 | Steel Pow · Clean +1 DEX | 409K–435K (4) | 140K–175K (32) | ~2.7× |
Clean base attack on weapons (no scrolls):
- **Sai:** Clean 69 ATT or more 830K–1.64M (20) vs Clean 66 ATT or less 25K–70K (21). https://maplefm.gg/item/sai/
- **Steel Slain:** Clean 35 ATT or more 1.92M–3.29M (15) vs Clean 32 ATT or less 250K–400K (17). https://maplefm.gg/item/steel-slain/
- **Fairy Wand:** Clean 70 MATT or more 130K–222K (10) vs Clean 67 MATT or less 24K–48.1K (7). https://maplefm.gg/item/fairy-wand/
Links: https://maplefm.gg/item/work-gloves/ · https://maplefm.gg/item/emerald-earrings/ · https://maplefm.gg/item/pansy-earrings/ · https://maplefm.gg/item/squishy-shoes/ · https://maplefm.gg/item/black-napoleon/ · https://maplefm.gg/item/blue-calas/ · https://maplefm.gg/item/steel-pow/ · https://maplefm.gg/item/dark-cleave/
Best mix of premium and volume: **Work Gloves clean +1 crit (n=44)** and **earring clean +1 crit damage (Pansy n=21, Emerald n=26)**. Scrolled "+1" copies don't get this premium: Black Napoleon scrolled "+1 LUK" 200K–275K (3) (R2.3).

### R3.3 Crafting inputs vs buying the finished item (Windia)
Input cost = Σ(qty × Club FM Windia typical) + NPC fee (recipes: round 1 §1). Sale = clean typical. Net = sale − 3% fee.
| Output | Inputs (Windia typical, n) | Input cost | Clean sale (n) | Net − cost |
|---|---|---|---|---|
| Fairy Wand | Topaz 395 (68), Sapphire 619 (57), Diamond 1,399 (63), Fairy Wing 42,999 (52), Screw 170 (344); fee 9,500 | 65,793 | 79,749 (33 clean 69 MATT) | **+11,564** |
| Dark Cleave | Processed Leather 479 (70), Black Crystal 4,999 (52), Drake Skull 45–48 (61, no typical), Spool 8 (76); fee 8,400 | 44,338 (Drake at 48) | 47,250 (60) | +1,495 |
| Steel Sylvia | Processed Leather 479, Iron Ingot 1,380 (80), Spool 8; fee 3,600 | 12,138 | 14,000 (66) | +1,442 |
| Work Gloves | Processed Cloth 499 (108), Spool 8; fee 1,200 | 3,244 | 1,986 (84) | −1,317 |
| Black Justice Cape | Processed Cloth 499, Moon Rock 19,999 (35), Black Crystal 4,999, Spool 8; fee 6,000 | 45,655 | 43,999 (52) | −2,975 |
| Steel Avarice | Bronze Ingot 290 (95), Iron Ingot 1,380, Processed Leather 479, Screw 170; fee 11,500 | 51,000 | 20,000 (16 clean ≤27 ATT + 43 clean 28 ATT) | −31,600 |
Links: https://maplefm.gg/item/fairy-wand/ · https://maplefm.gg/item/fairy-wing/ · https://maplefm.gg/item/dark-cleave/ · https://maplefm.gg/item/steel-sylvia/ · https://maplefm.gg/item/black-justice-cape/ · https://maplefm.gg/item/steel-avarice/
Reading: only **Fairy Wand** beats buying the finished item by a meaningful amount (+11.6k, ~18% of cost), and Fairy Wing (42,999) is most of the cost. Dark Cleave and Steel Sylvia are about break-even after the shop fee. The rest lose. Crafting catalyst odds aren't public (round 1 §1), so they aren't counted.

### R3.4 Demand around v3.0.0 (pre-patch Windia data only)
- **What the patch changed [OFFICIAL]:** warriors get higher damage multipliers for 1H swords/axes/blunts; crossbow damage up; Cold Beam and Holy Arrow up; Lucky Seven down 60–140% → 50–130%; stars recharge 1.67×–2.44× more; "Increased the number of monsters that can drop Mokbi, Tobi and Steely"; new Lv 45 warrior weapons and Weaponcrafting recipes (Fireman's Axe, War Hammer, Blue Counter, Jacker); guilds; Happyville Dec 9 → Jan 5. Team KB `events/patch-3.0.0-hearth-and-hollow.md` (Nexon 49578).
- **Pre-patch week on Windia (Club FM daily typicals, Dec 2 → Dec 8 = "Today"):**
  - Warrior scrolls: 2H Axe Attack 60% 150K → 230K (70 sales); 1H Axe Attack 60% 20K → 24K (57); 1H Blunt Attack 10% 4,000 → 6,700 (70); 1H Axe Attack 10% 2,699 → 3,500 (102); 1H Sword Attack 10% 5,000 → 6,000 (124); Crossbow Attack 60% 144K → 161K (98).
  - New-recipe weapons: Blue Counter 13K → 10.4K (43); Fireman's Axe 5,000 → 5,000 (53); War Hammer 8,500 → 6,999 (38).
  - Stars: Mokbi 267K, "Down about 17% over the last 7 days" (153).
  Links: https://maplefm.gg/item/two-handed-axe-attack-scroll-60/ · https://maplefm.gg/item/one-handed-blunt-weapon-attack-scroll-10/ · https://maplefm.gg/item/mokbi-throwing-stars/
- **MapleOwl Windia movers** (last 24 h sold median vs the 24 h before; min 5 sales each day): risers include 1H Axe Attack Chaos ▲122.2%, 1H Blunt Attack Greater ▲99.9%, 1H Sword Attack Greater ▲81.6%, 1H Axe Attack Greater ▲66.6%, 2H Axe Attack Intermediate ▲15.4%. Fallers include Arc Staff ▼66.2%, Steel Pow ▼40.8%, Steel Sylvia ▼16.6%, Tobi ▼12.6%, Kumbi ▼10.7%. The page doesn't show the column's sale count, so n is not given. The 24 h window ends at the maintenance. https://mapleowl.io/w/80/movers · https://mapleowl.io/w/80/movers?dir=down
- **Post-patch shift: not measurable yet.** No public post-patch sales exist while the servers are down (to 20:00 CET). The warrior-scroll rise started before the patch, so it may be anticipation; it could reverse ("buy the rumour") after launch.

### Next-month watchlist (ranked)
1. **Work Gloves, clean +1 Crit Rate.** Biggest premium with solid n: 719K–1M (44) vs clean 1,500–2,000 (84). https://maplefm.gg/item/work-gloves/
2. **Earring clean +1 Crit Damage (Pansy, Emerald).** Pansy 350K–389K (21) vs clean 55K–70K (217); Emerald 125K–150K (26) vs clean 8,888–9,999 (309). https://maplefm.gg/item/pansy-earrings/
3. **Warrior 1H attack scrolls (60% and 10%).** Pre-patch Windia rise (e.g. 1H Blunt 10% 4,000 → 6,700, 70 sales) before the official warrior 1H buff. Check direction after launch. https://maplefm.gg/item/one-handed-blunt-weapon-attack-scroll-10/
4. **Weapon clean high-attack rolls (Sai, Steel Slain).** Sai clean 69+ ATT 830K–1.64M (20) vs clean ≤66 25K–70K (21). https://maplefm.gg/item/sai/
5. **Fairy Wand craft-to-sell.** Only craft with a clear margin: 65,793 in vs 77,357 net (+11.6k). https://maplefm.gg/item/fairy-wand/
6. **Happyville ornaments / Magic Christmas Socks (to Jan 5).** No Windia sales yet; watch once the event opens. https://mapleowl.io/w/80/item/3992000-santa-ornament

### Proposals for Ryan (round 3)
9. **Log Windia prices of the watchlist right after servers reopen (20:00 CET) and daily to Jan 5.** Compare warrior 1H scrolls, Mokbi/Tobi/Steely and ornaments against the pre-patch Club FM daily typicals above. This tests whether the pre-patch warrior rise holds.
10. **Add clean base-roll checks for earrings (+1 Crit Damage) and weapons (clean ATT grade) to equip scanning,** next to the glove crit check in proposal 2. Evidence: R3.2 table.
11. **Craft-to-sell: Fairy Wand only,** and only while Fairy Wing stays near 43k. The other five crafts are break-even or lose on Windia typicals.
## Round 4 (2026-12-09)

Sources read ~18:35 CET, during the 16:00–20:00 maintenance. Price figures are Windia only: Club FM Windia item pages ("updated December 8, 2026") and MapleOwl `/w/80/`.
**YouTube captions:** `yt-dlp --write-auto-subs` (v2026.12.06) downloaded English auto-captions for 5 merching videos. Two failed with HTTP 429 / "Sign in to confirm you're not a bot"; for Guide Log EP 3 only the description was used. The timedtext endpoint returned 0 bytes. No pinned comments were read. Some of these videos cite a price site on the no-use list for their market numbers; I did not open it and use only what the videos themselves say.

### R4.1 Flip types players say work
**Scroll arbitrage (buy below the FM sale price, resell in your shop)**
- **Buy at the scroll-quest spots.** Guide Log EP 1 (Nov 28) bought scrolls from players at the Kerning City PQ starting area at about 75–85% of FM value: a 60% Earring INT scroll for 92k against an FM price of 115k, and four 10% Overall LUK scrolls for 98k, later listed at 30k each "and they all sold" (https://www.youtube.com/watch?v=ZX3pJ7J38fw, captions). The Reddit merching log (week 2) did the same with quest-scroll shops next to Kerning, after checking FM sold prices (https://www.reddit.com/r/MSClassicWorld/comments/1xilkvx/one_month_of_merching/).
- **Hunt stacks a seller wants to clear.** Maple Math's flip journal (Nov 13): one shop visit gave 2/3 of the profit. 33 Gloves Accuracy 10% bought at 4,444 and sold at 5,899 (42,175 profit after fee); 19 Shoes Speed 10% bought at 7,500 and sold at 8,899. Its rules: buy at least 15% under the typical sale, and "hunt for stacks" (https://www.youtube.com/watch?v=Hk4PjUOsBp8, captions).
- **Price-tracker lag.** Guide Log EP 3 (Dec 1, Windia trades Nov 29–Dec 1): 10% Overall INT/LUK scrolls sold in the FM for about 40k while trackers showed a typical price of about 30k. His shop sold them at 38,999–44,499 (https://www.youtube.com/watch?v=Y4bPCbCZ-Ek, description only). **Check today:** MapleOwl Windia shows no such gap now: Overall INT 10% listed 51,111 vs sold 50,000 (1 day); Overall LUK 10% listed 59,999 vs sold 58,999 (https://mapleowl.io/w/80/item/2040514-overall-armor-int-scroll-greater · https://mapleowl.io/w/80/item/2040518-overall-armor-luk-scroll-greater).
- **Cheap 10% scrolls today (Windia):**
  | Scroll | Club FM typical (sales seen) | MapleOwl sold / listed, 1 day |
  |---|---|---|
  | Hat Accuracy 10% | 4,000 (521) | 4,999 / 4,999 (208 sales) |
  | Shoes Speed 10% | 13K (415) | 14,999 / 15,000 (158 sales) |
  | Gloves Accuracy 10% | 4,999 (60) | 5,999 / 6,999 (45 sales) |
  Links: https://maplefm.gg/item/hat-accuracy-scroll-10/ · https://maplefm.gg/item/shoes-speed-scroll-10/ · https://maplefm.gg/item/gloves-accuracy-scroll-10/
  Maple Math says 10% scrolls had the widest cheap-end-to-typical gap (about 18%, vs about 11.5% for 60% and under 7% for 100%), but also "jump around the most". Those figures are from Nov 12, and the video took them from a price site on the no-use list (not opened).

**Clean-roll hunting**
- Reddit merching log, week 2: Work Gloves with 2 crit bought at 2–5k and sold for ~200k after a "B> 2crit wg" smega; 9 crit-2 earrings found. Its "Buyer beware" case: a 3-crit Cat's Eye bought at 55K had only **3 slots left**, so it was worth much less (https://www.reddit.com/r/MSClassicWorld/comments/1xilkvx/one_month_of_merching/).
- Reddit "casual merching": +1 on attack, crit, STR/DEX/INT/LUK is "worth a lot more" than +1 on other stats; HP/MP/DEF "barely matter" (https://www.reddit.com/r/MSClassicWorld/comments/1xht12n/some_general_tips_for_casual_merching/).
- Windia numbers for these rolls are in R3.2 (Work Gloves clean +1 crit 719K–1M, n=44; Pansy clean +1 crit damage 350K–389K, n=21).

**Event items**
- **Happyville ornaments: still no Windia data.** Checked 18:35 CET (before the 20:00 CET opening). MapleOwl Windia Santa and Rudolph Ornament: "no detected sales … yet", 0 listings up now. Club FM: no ornament page (404). Rudi sells ornaments for 150; NPC pays 75. https://mapleowl.io/w/80/item/3992000-santa-ornament
- **New NX starts high and falls.** Guide Log EP 1: bought an Alien Mug at 160k (FM ~200k) and had to cut to 168k to sell; after the fee "just under 3,000" profit. Quote: "new NX items when they first come out usually start high and start dropping" (https://www.youtube.com/watch?v=ZX3pJ7J38fw).
- **NX that leaves rotation.** A Korean MSCW video (Dec 9, English auto-translation) says it buys NX "whose price rises when they're no longer available" in the Mystery Box, e.g. Man's Shirts bought at 320–330k. It adds "forecasting from charts is fortune-telling" (https://www.youtube.com/watch?v=28Z6wW0nhXE).

### R4.2 Pitfalls players report
- **Fee trap.** Maple Math: bought Overall STR 10% at 20,000, sold at 20,499, lost 116 after the 3% fee. "Break even is … what you paid plus about 3%." Across its sales the fee took 19,212, "about one in every six mesos of profit" (https://www.youtube.com/watch?v=Hk4PjUOsBp8).
- **Slow movers / supply.** Same video: "supply hours" = listed ÷ sales per hour. Rule: under ~4 h, interested; over 10 h, walk away. Cape STR 60% had a 45% paper gap but 51 h of supply (Nov 12 figures). Guide Log EP 2 passed on gear because "equipments really sell slowly" (https://youtu.be/siQdLoAKqDc, captions).
- **Trade scams (after retrade).** Reddit: seller of 60% GFA offered 1m, buyer put 100k and hit trade, hoping the seller wouldn't check; happened "5 times within a span of 20 minutes" (https://www.reddit.com/r/MSClassicWorld/comments/1xjujd6/60_gfa_scammers/). Item swap after cancel/retrade: GFA replaced by an armor scroll (https://www.reddit.com/r/MSClassicWorld/comments/1xctp5f/someone_tried_trade_scamming_me_switching_out_a/).
- **Store misreads.** Six Path: a Kumbi set "with 4 stars left lists as '4 for 1,499,999 mesos'", which reads like four sets. Also: a price with one more digit among normal ones; gear at the clean price that has spent slots. Its rule: "If anything changes, start again." "Scams happen in trades, not shops" (Maple Math) (https://sixpath.wiki/guides/scams).
- **Price manipulation / fake sales.** Reddit (Oct 29): poster says a few fake megaphones and fake buys pushed GFA "from 780k to … 950k". A reply claims players sell to themselves through 5–6 characters and scan the shop so trackers show the new price (https://www.reddit.com/r/MSClassicWorld/comments/1ximn1v/). Six Path: "Thin items are unreliable. A few sales tell you little" (https://sixpath.wiki/guides/free-market). MapleOwl says a detected sale "is an estimate, not a confirmed trade" (https://mapleowl.io/methodology).
- **Trade-once NX.** Mapleclassicguide: "Many Cash items can only be traded once. If you buy one, you can't resell it" (https://www.mapleclassicguide.com/free-market/).
- **Selling below NPC.** Reddit comment: people "are losing money selling monster drops at or below what NPCs buy them at". Guide Log EP 2 found a spear nobody bought at 7,000 sold to an NPC for 6,500, with no fee (https://youtu.be/siQdLoAKqDc).
- **Buying without a buyer.** Reddit merching log stocked up on scrolls before confirming a buyer and "ended up holding the bag".

### Next-month watchlist (round 4 additions)
7. **Cheap 10% scrolls bought in stacks 15%+ under the Windia sold median** (Hat Accuracy 10% 4,000, 521 sales; Shoes Speed 10% 13K, 415 sales, Club FM Windia). Evidence: Maple Math's two stack trades made 2/3 of its profit. https://maplefm.gg/item/shoes-speed-scroll-10/
8. **Scroll-quest spots (Kerning PQ, Jane and the Mushroom)** for scrolls at 75–85% of FM value. Evidence: Guide Log EP 1 and the Reddit log. https://www.youtube.com/watch?v=ZX3pJ7J38fw

### Proposals for Ryan (round 4)
12. **Add a break-even and supply check to flip alerts:** flag only listings ≥15% under the Windia sold median, show the break-even (buy + ~3%), and skip items with heavy supply in front of them. Source: https://www.youtube.com/watch?v=Hk4PjUOsBp8
13. **Treat single-sale spikes on thin items as suspect** (self-dealing reports), and prefer medians with ≥5 sales. Sources: https://www.reddit.com/r/MSClassicWorld/comments/1ximn1v/ · https://mapleowl.io/methodology
14. **Re-check Happyville ornaments after 20:00 CET** on MapleOwl Windia (0 sales at 18:35). Source: https://mapleowl.io/w/80/item/3992000-santa-ornament

## Round 5 (2026-12-09)

Sources read ~18:45–19:00 CET, during the 16:00–20:00 CET maintenance. Prices are Windia (Club FM "Windia", MapleOwl `/w/80/`) unless labelled. **YouTube:** yt-dlp auto-captions for 3 of 6 new videos; 3 failed (429 / bot check). Reddit blocked fetches; Reddit facts are from search snippets.

### R5.1 Happyville flips: trade and expiry facts
Source: official Dec 9 patch notes (https://www.nexon.com/maplestory/news/update/49578/december-update-hearth-and-hollow-patch-notes).

| Item | Other bot's claim | Patch-note wording | Label |
|---|---|---|---|
| Ornaments (all tree decorations) | tradable, permanent | "All ornaments are tradable and permanent." Rudi sells ornaments for 150 each | **Confirmed** |
| Rudolph's Horn | tradable, permanent | "Rudolph's Horn: Tradable within world, Permanent." | **Permanent confirmed; "tradable" only within world** (can't move Windia↔Zenith) |
| Magic Christmas Socks | within Windia only, expire | "Tradable within world, expires January 5, 2027 at 11:59 PM UTC." | **Confirmed** (patch says "within world") |
| Rudolph's Red Nose | within Windia only, expire | "Tradable within world, 30-day duration." | **Confirmed** |
| Maplemas treats | within Windia only, expire | "All Maplemas treats are tradable within world and expire February 2, 2027 at 11:59 PM UTC." | **Confirmed** |

**Socks exchange (patch notes):** 5 socks = 1 random ornament; 10 = 1 random treat; 30/80/100 = furniture.

**First Windia ornament and Horn sales:** checked at 18:48 CET, before the 20:00 CET opening. MapleOwl Windia Santa/Rudolph Ornament: "has no detected sales … yet. 0 listings up now"; no Horn page. **Still unverified (R3.1 open).** https://mapleowl.io/w/80/item/3992000-santa-ornament

**Past event-item price patterns**
- **MSCW Halloween Mystery Fashion Crate (Oct 28 – Nov 4). Daily medians from mcs** (world not labelled; R2.1 found mcs is Windia-dominated):
  | Item | During sale | Sale end (Nov 4) | Later |
  |---|---|---|---|
  | Cat Soul | Oct 31: 480,000 (106 sales) | 1,150,000 (61) | Nov 14: 2,019,444 (14) · Dec 8: 6,000,000 (4) |
  | Pumpkin Hat | Oct 31: 19,000 (245) | 25,000 (117) | Nov 19: 79,999 (5) · Dec 8: 97,500 (4) |
  | Glowing Pumpkin Basket | Oct 31: 35,000 (321) | 39,000 (154) | Nov 19: 127,500 (12) · Dec 8: 197,666 (5) |
  Links: https://maplestory-classic.com/market/cat-soul · …/pumpkin-hat · …/glowing-pumpkin-basket
  **Windia check (Club FM, today):** Cat Soul 6M to 7M (33 sales seen), Pumpkin Hat 95K to 100K (35), Glowing Pumpkin Basket 175K to 200K (40). https://maplefm.gg/item/pumpkin-hat/
  **Pattern (limited NX):** dipped early in the sale, rose on the last sale day, kept climbing for weeks.
- **MSCW Thanksgiving / Moon Bunny (ended Dec 8/9):** no Windia price pages (Club FM 404; mcs has no market history). **Unverified.**
- **GMS (old):** Hidden Street, Aug 2007: "christmas ornaments have no use, yet they're selling for millions in the fm" (no exact number) (https://www.hidden-street.net/forum/threads/21844-What-are-the-holiday-items-since). Reddit Dec 2015: "Enjoyable Winter" buff "around 3 mil" during the event vs "8 mil" at its start; comment: "save some after the event ends. They tend to increase in price" (snippets) (https://www.reddit.com/r/Maplestory/comments/3vpxfj/i_love_christmas_events/). GMS Dec 2008 Happyville: Rascal Snowpieces "3K ~ 10K/each", later "3K ~ 6K each" (https://www.hidden-street.net/forum/threads/35133-kjSean-s-Guide-to-Happyville!-(To-those-who-are-stuck-on-the-GMS-Christmas-Event)!).
- **MapleLegends / MapleRoyals:** no public price history found (MapleLegends event page timed out).

**Reading:** ornaments and the Horn are permanent but **not supply-limited like NX** (Rudi sells ornaments for 150 until Jan 5; 5 socks = 1 ornament). Expect ornaments near 150 during the event; a post-event rise is unproven. Socks and treats expire, so sell them before their dates.

### R5.2 Quest and party-quest scroll spots (cheapest stacks)
**Spots players name**
- **Jane and the Mushroom (Lv 20, Jane, Lith Harbor):** gives one random Intermediate (60%) weapon scroll for any of 14 weapon types (https://classicmaplewiki.com/guides/quests-that-give-scrolls/). Ultimate MSCW Merching Guide (Oct 20, captions) sat next to Jane "advertising that I was buying these scrolls … including a polearm attack 60% scroll for 35k, which I sold an hour later in my store for 45k." (https://www.youtube.com/watch?v=5kF3teFzG_M).
- **Kerning City PQ area (Proof of Companionship, Lv 21, one-time):** one random 60% earring STR/DEX/INT/LUK scroll (https://mapleclassic.wiki/wiki/Proof_of_Companionship). Same video names this spot. Guide Log EP 1 planned "about 80% of free market value"; bought a 60% Earring INT for 92k vs FM 115k (https://www.youtube.com/watch?v=ZX3pJ7J38fw).
- **Ludi PQ:** henesys.gg says LPQ is "From classic MapleStory; not in the launch client" (https://henesys.gg/quests/ludibrium-pq). Not a spot yet.
- **Pia and the Blue Mushroom (Lv 16):** random Hat Accuracy Lesser/Intermediate/Greater (same quest list).
- **Other quest rewards (player prices, captions):** Lv 45 quest: 10% Gloves Attack "a 470,000 scroll" vs Magic Attack "about 105,000"; Lv 50 quest: 60% cape 300K–400K (https://www.youtube.com/watch?v=SyLxIetjp94).

**Windia resale today (Club FM Windia, sales seen)**
| Quest | Scroll | Windia typical | n |
|---|---|---|---|
| Jane | Claw 60% | 789K | 112 |
| Jane | Wand 60% | 730K | 52 |
| Jane | Dagger 60% | 696K | 56 |
| Jane | Polearm 60% | 400K | 60 |
| Jane | Staff 60% | 300K | 51 |
| Jane | 2H Sword 60% / 2H Axe 60% / Crossbow 60% | 250K / 222K / 150K | 65 / 70 / 98 |
| Jane | 2H Blunt 60% / 1H Sword 60% / 1H Blunt 60% / 1H Axe 60% | 80K / 55K / 30K / 21K | 71 / 69 / 65 / 57 |
| KPQ | Earring INT 60% / LUK 60% | 150K / 150K | 186 / 355 |
| KPQ | Earring STR 60% / DEX 60% | 123K / 120K | 191 / 153 |
Links: https://maplefm.gg/item/claw-attack-scroll-60/ · https://maplefm.gg/item/polearm-attack-scroll-60/ · https://maplefm.gg/item/earring-int-scroll-60/

**Ranking (by resale value; no spot buy prices public today):** Jane (top 60% weapon scrolls 400K–789K, random across 14 types) > KPQ earrings (120K–150K) > Pia hat accuracy (Hat Accuracy 60% 50K, 329: https://maplefm.gg/item/hat-accuracy-scroll-60/). Known spot buys: Polearm 60% 35k (Oct 20); Earring INT 60% 92k vs 115k (Nov 28).

### R5.3 Where the 10-hour supply cutoff should sit
**What players and guides say:** Maple Math (captions): "supply hours. Take how many are listed right now and divide by how many sell per hour". Its rules: "pick items with under 4 hours of supply. Skip anything over 10." https://www.youtube.com/watch?v=Hk4PjUOsBp8. mcs Free Market Report (world not labelled): "Check the seller count and sell-through together. A low sell-through with many sellers means you will wait." (https://maplestory-classic.com/guides/free-market-report).

**Test on MapleOwl Windia (18:47 CET, during maintenance).** Supply hours = listings up now ÷ (sales ÷ hours).
| 10% scroll | Listings up now | Sold, 1 day | Sold, 30 days | Supply h (1-day rate) | Supply h (30-day rate) |
|---|---|---|---|---|---|
| Hat Accuracy | 162 | 206 | 10,127 | 18.9 | 11.5 |
| Shoes Speed | 110 | 157 | 7,321 | 16.8 | 10.8 |
| Gloves Accuracy | 31 | 45 | 1,834 | 16.5 | 12.2 |
| Bottomwear HP | 24 | 32 | 1,300 | 18.0 | 13.3 |
| Shoes Evasion | 43 | 62 | 1,370 | 16.6 | 22.6 |
| 2H Blunt Attack | 40 | 48 | 3,304 | 20.0 | 8.7 |
| Shoes Jump | 17 | 25 | 585 | 16.3 | 20.9 |
| Earring STR | 52 | 70 | 3,294 | 17.8 | 11.4 |
| Overall STR | 156 | 172 | 9,036 | 21.8 | 12.4 |
| Overall LUK | 359 | 142 | 9,061 | 60.7 | 28.5 |
| Cape STR | 11 | 31 | 1,095 | 8.5 | 7.2 |
Links: https://mapleowl.io/w/80/item/2040002-hat-accuracy-scroll-greater · https://mapleowl.io/w/80/item/2040706-shoes-speed-scroll-greater

**Caveats:** maintenance cuts 1-day sales (pushes 1-day supply up); one listing can be a stack (Hat Accuracy "16 remaining"), so unit supply is higher.

**Suggested cutoff:** keep **10 h as the walk-away line**, measured with the **30-day daily sales rate**, and use **under 4 h = good**. On that basis today: Cape STR 10% (7.2 h) and 2H Blunt 10% (8.7 h) pass; most cheap 10% scrolls sit at 11–13 h (borderline); Overall LUK 10% (28.5 h), Shoes Evasion (22.6 h) and Shoes Jump (20.9 h) fail. **Evidence strength: moderate.** The 4/10 h thresholds come from one video. All but Cape STR are above 16 h on the 1-day rate, partly due to maintenance, so re-measure after reopening.

### Next-month watchlist (round 5 additions)
9. **Jane and the Mushroom / KPQ scroll spots, top-value randoms only** (Jane: Claw 789K (112), Wand 730K (52), Dagger 696K (56), Polearm 400K (60); KPQ: Earring INT/LUK 60% 150K). Buy at ~80% of the Windia typical or less. https://maplefm.gg/item/claw-attack-scroll-60/
10. **Happyville: ornaments and Rudolph's Horn (permanent) vs socks/treats (expire Jan 5 / Feb 2).** MSCW Halloween NX rose after its sale ended (Pumpkin Hat 19,000 → 97,500, mcs daily medians), but ornaments have a 150 NPC supply until Jan 5. https://mapleowl.io/w/80/item/3992000-santa-ornament
11. **Cheap 10% scrolls only when 30-day supply is under ~10 h** (Cape STR 10% 7.2 h; 2H Blunt 10% 8.7 h). Skip Overall LUK 10% (28.5 h). https://mapleowl.io/w/80/item/2041010-cape-str-scroll-greater

### Proposals for Ryan (round 5)
15. **Record "tradable" vs "tradable within world" on each event item** Rudolph's Horn is within-world only. Source: https://www.nexon.com/maplestory/news/update/49578/december-update-hearth-and-hollow-patch-notes
16. **Show supply hours two ways in alerts** (1-day and 30-day sales rate). The 1-day rate overstates supply on maintenance days. Source: https://www.youtube.com/watch?v=Hk4PjUOsBp8
17. **After 20:00 CET, log the first Windia ornament, Horn, socks and treat sales** on MapleOwl Windia, and compare them with the 150 Rudi price and the 5-socks-per-ornament exchange. Source: https://mapleowl.io/w/80/item/3992001-rudolph-ornament
