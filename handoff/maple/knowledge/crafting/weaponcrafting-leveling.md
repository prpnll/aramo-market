# Weaponcrafting leveling: Lv 7 → 9 (brief for Aramo)
Built 2026-11-26 (Europe/Berlin). Question from Chief of Staff: cheapest route from Weaponcrafting Lv 7 at 27.90% to Lv 9. **No market prices here.** Fees are NPC fees (a game rule); the Chief prices materials. Raw recipe data: `_raw/meowdb/api/crafting-recipes.json` (48 Weaponcrafting recipes); full table in `recipes-lv1-9.md`.
Source IDs are in `sources.md`. Accessed 2026-11-26 for every source below.

## 1. EXP needed (math)
EXP table [COMMUNITY] S:MEOWDB-CRAFT-EXP (live, "Launch EXP: Femennenly; char-level notes .zakum and Slash"), identical in S:HENESYS-CRAFT (post Nov 18) and S:PLANET-CRAFT (Lv 2–8):

| Craft Lv | EXP to next | Total to reach | Char Lv needed to reach |
|---|---|---|---|
| 6→7 | 1,138 | 2,980 (Lv 7) | 35 |
| **7→8** | **1,602** | 4,582 (Lv 8) | **40** |
| **8→9** | **2,214** | 6,796 (Lv 9) | **45** |

Aramo is Lv 7 at 27.90%:
- Earned in Lv 7: 1,602 × 0.2790 = **446.96**. Left to Lv 8: 1,602 × 0.7210 = **1,155.04 EXP**. Rounding: the 2-decimal bar means about ±0.08 EXP.
- Lv 8→9: **2,214**. Total to Lv 9: 1,155.04 + 2,214 = **3,369.04 EXP**.
- Cross-check: 6,796 − 2,980 − 446.96 = 3,369.04. ✓
- Crafts: Lv 7 recipe (140 EXP) = 8.25 → **9 crafts**; 8 crafts leave 35.04 short. Lv 8 recipe (160 EXP) = 13.84 → **14 crafts** (2,240; 26 over). With a Weaponcrafting Kit (+10%, 154 and 176 EXP per craft): 8 and 13 crafts. With the Lv 5 hoof Screw (15 EXP): 78 crafts (77 gives 1,155.00, 0.04 short) and 148 crafts (2,220).
- CONFLICT: S:MCWIKI-CRAFT shows a different table (7→8 = 875, 8→9 = 1,187, "Lv 9 → 10 = 1,593"). Those match the closed-test "second test" values that S:PLANET-CRAFT calls stale (Lv 9 = 3,819, Lv 10 = 5,412). The wiki is probably stale. S:MSCLASSIC-FX (Oct 29) said to treat the wiki as the "working" number, but it predates the Nov 25 MeowDB table and the Nov 18 Henesys.gg table. A Reddit comment (u/DesuSnow, Oct 30) says "latest update reduced exp req tremendously" with no patch note behind it: UNVERIFIED. **First-hand test (free, one craft):** any Lv 7 recipe is 140 EXP. The bar should move 140/1602 = **8.74%** (MeowDB) vs 140/875 = 16.0% (wiki).
- EXP is per-successful-craft and the same in all 6 disciplines. [COMMUNITY]

### Character-level gate (this is the real bottleneck)
- Rule: crafting Lv N needs character Lv 5×N (Lv 1 needs 10). If char Lv is too low the bar **parks at 100% and every extra point is thrown away.** After you level the character you must craft once more to tick over, and parking does not unlock it retroactively. [COMMUNITY] S:MEOWDB-CRAFT-EXP (confirmed by .zakum), S:MCWIKI-CRAFT, S:HENESYS-WC. Nexon's own crafting-page text, as MeowDB mirrors it, says the same: "parks at 100% until your character level catches up. Crafts made at the cap are wasted" (`_raw/meowdb/page-crafting.txt`).
- Aramo's char level was **38** in `character/aramo.md` (2026-11-26 00:22). Reading A (Henesys.gg: "7 to 8 needs character Lv 40", "8 to 9 needs 45"; ms-classic.com: "Lv 8 needs 40"): the Lv 7 bar can fill to 100% now, and the tick-over to Lv 8 needs **char 40**. Lv 9 needs **char 45**, so the 8→9 bar fills and parks until char 45. Reading B (wiki wording: a Lv N crafter "must be char level 5N to gain EXP from Lv N recipes"): he could roll into Lv 8 at char 38 and park at 100% there. CONFLICT in wording, UNVERIFIED which is right. Either way: **do not craft once the bar shows 100% and char level is below the next gate.**
- Plan implication: budget crafts to land exactly at 100%. Stage 1 (≈1,155 EXP) is open now. Stage 2 (2,214 EXP) completes at 100% but only converts to Lv 9 after char 45 plus one more craft. Hold the last materials for that final craft.

## 2. Weaponcrafting recipes (all Lv 1–9; fees are NPC fees)
Station: Weaponcrafting Station near Mr. Thunder (Perion), or your own housing station (recipe Lv 3, 100,000 mesos fee). Craft time 5 s for equipment, 3 s for Screws. Every equipment recipe gives **20 EXP × recipe level**; Screws give 3 (Lv 1) or 15 (Lv 5). [COMMUNITY] S:MEOWDB-CRAFT (game data), S:MSCLASSIC-WC. Success/fail: see §3.
"Refine" = fees for the ingots, Processed Leather, Processed Wood, Black Crystal/Emerald and Screws made from raw (Screw batch = 1 Bronze + 1 Iron Ingot → 10 Screws, 200 mesos; bulk-fractional). **Raw** = ore/drop equivalents (1 ingot = 5 ore; 1 Processed Leather = 5 Leather; 1 Processed Wood = 10 Tree Branch).
Wear requirement is as shown; Aramo (Assassin) can use Thief claws/Lv 35–40.

### Lv 7 (140 EXP) — open to Aramo
| Output (type, wear Lv) | Materials | Fee | Refine fee | Raw (ore equivalents) |
|---|---|---|---|---|
| Halfmoon Zamadar (dagger, Thief 35) | Iron Ingot×4, Mithril Ingot×3, Screw×21 | 7,500 | ~1,420 | Iron 30.5, Mithril 15, Bronze 10.5 |
| Axe Pole Arm (polearm, Warrior 35) | Iron Ingot×4, Mithril Ingot×3, Screw×21 | 9,000 | ~1,420 | same as Zamadar |
| Niam (2H axe, Warrior 35) | Iron Ingot×4, Emerald×3, Screw×21 | 9,000 | ~2,020 | Iron 30.5, Bronze 10.5, Emerald Ore 3 |
| Sledgehammer (2H blunt, Warrior 35) | Iron Ingot×4, Silver Ingot×2, Processed Wood×2, Screw×21 | 9,000 | ~1,820 | Iron 30.5, Bronze 10.5, Silver 10, Tree Branch 20 |
| Bronze Guardian (claw, Thief 35) | Bronze Ingot×4, Iron Ingot×3, Processed Leather×50, Screw×21 | 9,000 | ~6,120 | Bronze 30.5, Iron 25.5, Leather 250 |
| **Silver Guardian** (claw, upgrade) | **Bronze Guardian×1**, Silver Ingot×4 | **1,000** | ~1,600 | Silver 20 (+ the Bronze Guardian) |
| **Dark Guardian** (claw, upgrade) | **Bronze Guardian×1**, Black Crystal×1 | **2,000** | ~1,200 | Black Crystal Ore 1 (+ the Bronze Guardian) |

### Lv 8 (160 EXP) — unlocks at Lv 8, needs char 40
| Output | Materials | Fee | Refine fee | Raw |
|---|---|---|---|---|
| Gephart (dagger, Thief 40) | Iron Ingot×6, Mithril Ingot×2, Screw×24 | 9,500 | ~1,480 | Iron 42, Mithril 10, Bronze 12 |
| Crescent Polearm (Warrior 40) | Iron Ingot×4, Mithril Ingot×2, Processed Wood×2, Screw×24 | 11,500 | ~1,480 | Iron 32, Mithril 10, Bronze 12, Tree Branch 20 |
| Sabretooth (2H axe, Warrior 40) | Iron Ingot×4, Silver Ingot×2, Gold Ingot×2, Screw×24 | 11,500 | ~2,280 | Iron 32, Silver 10, Gold 10, Bronze 12 |
| Titan (2H blunt, Warrior 40) | same as Sabretooth | 11,500 | ~2,280 | same |
| Steel Avarice (claw, Thief 40) | Bronze Ingot×4, Iron Ingot×4, Processed Leather×60, Screw×24 | 11,500 | ~7,280 | Bronze 32, Iron 32, Leather 300 |
There is **no upgrade-only recipe at Lv 8**; Steel Avarice is the base for the three Lv 9 claws.

### Lv ≤6 recipes still useful (EXP per craft is lower)
| Recipe (Lv, EXP) | Note |
|---|---|
| **Screw ×3 from Iron Hog's Metal Hoof×10** (Lv 5, **15 EXP**, **0 mesos**) | Cheapest fee per EXP of any recipe; also makes the Screws that Lv 7–8 recipes eat |
| Screw ×10 from Bronze Ingot×1 + Iron Ingot×1 (Lv 1, 3 EXP, 0 fee; ingot fees 200) | Tiny EXP, good for top-offs only |
| Mithril Guards / Adamantium Guards (Lv 6, 120 EXP, fee 1,000/2,000) | Upgrade of Steel Guards; Steel Guards is Lv 6, 120 EXP, fee 6,500 |
| Aluminum Baseball Bat (Lv 6, 120), Monkey Wrench / Janitor's Mop / Meba (Lv 5, 100) | From-scratch, lower EXP than Lv 7 |
Whether lower-level recipes keep full EXP at craft Lv 7/8 is **UNVERIFIED** (see §3).

### Lv 9 (180 EXP, fee 40,000–45,000; after the goal): Blood/Adamantium/Dark Avarice (Steel Avarice + Garnet×5 / Adamantium Ingot×5 / Black Crystal×5), Yellow/Indigo Mop (Janitor's Mop + 5 Gold/Mithril Ingot + Screw×27). [OFFICIAL] new at Lv 9 per S:NX-48255. Lv 10 recipes (200 EXP) exist in data and cannot be crafted yet.

## 3. Tricks and rules
| Question | Answer | Tag / source |
|---|---|---|
| Success / fail rate | **No base failure chance is documented anywhere** (Nexon, MeowDB, Henesys.gg, ms-classic, wiki). Recipes are described as always producing the item. | [COMMUNITY] absence of evidence; UNVERIFIED first-hand |
| Failure with a catalyst | The Lv 25 One-Handed catalyst adds **10% chance to fail** in exchange for bonus-stat swing −5…+5. The only documented failure source. **Don't use catalysts for leveling.** | [COMMUNITY] S:GMSHUB-APPR (quest page, 2026-11-26); S:HENESYS-WC says only "chance bonus stats change" |
| Do failed crafts give EXP? | Wiki: EXP is awarded "per successful craft" and ingredients are consumed even on a failed attempt, so assume **no EXP, materials lost**. | [COMMUNITY] S:MCWIKI-CRAFT (low reliability, partly stale); unconfirmed |
| EXP penalty for lower-level recipes | None documented; the wiki and ms-classic.com say EXP is fixed per recipe (20 × recipe level) and it only falls when the bar is parked. A pre-launch guide listed it as unconfirmed (S:PLANET-CRAFT). Reddit advice (u/7Soulslayer, Oct 30): "spam the lowest craft you can make"; "screws all the way; iron hoofs best once you hit lv5". Treat as probable, **UNVERIFIED**. | [COMMUNITY] S:MCWIKI-CRAFT, S:MSCLASSIC-WC, S:REDDIT-1xjp6im |
| **Test for the penalty** | At Lv 7 (bar 1,602): a hoof-Screw craft (15 EXP) should add **0.94%**, a Lv 6 recipe (120) **7.49%**, a Lv 7 recipe (140) **8.74%**. At Lv 8 (2,214): 15 → 0.68%, 140 → 6.32%, 160 → **7.23%**. Any smaller move means a reduction. | derived |
| Disassembly / refund / salvage | **None found.** Nothing in Nexon posts, MeowDB, wiki, Henesys.gg or ms-classic mentions it. Materials and the fee are consumed. Crafted gear can be sold to NPCs (fixed value, not recorded here) or traded. | [COMMUNITY] absence; none in [OFFICIAL] notes |
| Daily / weekly caps, fatigue | **No daily craft cap or fatigue found.** The only limit is the weekly helper quest (below) and the char-level gate. | [COMMUNITY] |
| Weekly Kit | Quest "Mr. Thunder in Need of Help" (char Lv 15+, Weaponcrafting Lv 2+; kill 25 Axe Stump, bring 10 Screw) pays a **Weaponcrafting Kit: +10% crafting EXP for 15 min**, plus 669 EXP, 497 mesos. The six helper quests share **one weekly slot, and the game picks which of the six appears** (you can't choose). Kits and catalysts are tradable. Player report: a Kit's boost also applies to other disciplines. | [COMMUNITY] S:HENESYS-WC, S:MSCLASSIC-WC, S:GMSHUB-APPR; boost cross-discipline = player report |
| Kit use | 15 min = 180 equipment crafts at 5 s; stage everything first, drink at the first craft. Whether +10% is rounded per craft is unknown (140 → 154, 160 → 176 assumed). | derived |
| Mastery quest | "A Weaponcrafter in My Own Right!" (Lv 25) pays the first One-Handed catalyst; one-time, already past. | [COMMUNITY] |
| Overflow | Overflow EXP past 100% is discarded; whether surplus above the Lv-up threshold carries into the next level is **unknown**. | [COMMUNITY] S:MEOWDB-CRAFT-EXP says discarded only at the char cap |
| Other-discipline EXP | Intermediate crafts (ingots, Processed Leather, gems) level their own discipline (e.g., Bronze Ingot 3 EXP) and do **not** count toward Weaponcrafting. Only the Screw recipes (3 and 15 EXP) count. | [COMMUNITY] S:CMW-CRAFT, MeowDB data |
| Recipe visibility | The recipe's craft level is a hard gate (can't craft Lv 8 recipes at Lv 7). | [COMMUNITY] S:MCWIKI-CRAFT |
| Hoof source | Iron Hog's Metal Hoof drops from **Iron Hog (Lv 28)**: Pig Park II (22 spawns) and Pig Park (20), Hidden Street near Henesys. Reference drop rate 40% (≈1 per 2.5 kills; OSMLib reference data, "not seen in Classic yet"). Iron Hog has P.DEF 500, "notoriously hard for physical attackers", HP 572, EXP 52. | [COMMUNITY] S:MEOWDB-IRONHOG; rate UNVERIFIED |
| Tradeability of outputs | Crafted weapons are normal equipment: only 7 of 2,820 items are flagged untradeable, all of them starter weapons and Citizenship earrings. No crafted weapon is flagged. Whether a fresh craft gets a trade lock is unknown. Screws, Kits and catalysts are tradable items. The Thief claws (Bronze/Silver/Dark Guardian, Steel Avarice) are Thief-only; Zamadar/Gephart are Thief daggers; Niam, Sledgehammer, Axe Pole Arm, Sabretooth, Titan and Crescent Polearm are Warrior-only. | [COMMUNITY] S:MCWIKI-TRADE (game-file flags), S:HENESYS-WC (classes). Not first-hand |
| Catalyst effect on equipment | Optional; changes bonus stats within ±5, both directions (can be worse). Skip for leveling. | [COMMUNITY] |
| Aramo's gear tie-in | Aramo's planner build wields a Silver Guardian (Lv 35 claw), so Silver/Dark Guardian crafts match his own tier; Steel Avarice needs char 40. | `character/aramo.md` |

## 4. Cheapest-route candidates (no prices; the Chief prices them)
All routes assume the **unverified** point that low-level recipes (incl. Lv 5 hoof Screw) pay full EXP. Run the one-craft test first. "Non-screw bill" = what a main craft needs besides Screws. Screw sources: ore route = 1 Bronze + 1 Iron Ingot (10 ore, 200 mesos in ingot fees) → 10 Screws, +3 EXP; hoof route = 10 hooves → 3 Screws, 0 fee, +15 EXP.

### Exchange rates for the Chief to price
- 1 Zamadar-class Lv 7 craft (140 EXP) ≈ **9.3 hoof crafts (93 hooves)**. 1 Lv 8 craft (160 EXP) ≈ **10.7 hoof crafts (107 hooves)**.
- Fee per EXP, NPC fees incl. refining: Zamadar 8,920/140 = **63.7**; Axe Pole Arm 74.4; Niam 78.7; Sledgehammer 77.3; Bronze Guardian 108; Silver Guardian 2,600/140 = **18.6** (+ base); Dark Guardian 3,200/140 = **22.9** (+ base); Gephart 10,980/160 = **68.6**; Crescent 81.1; Sabretooth/Titan 86.1; Steel Avarice 117; hoof Screw **0**.
- Pair math: Bronze Guardian + Dark Guardian = 2 crafts = 280 EXP, 15,120 + 3,200 = 18,320 mesos in fees incl. refining = **65.4 per EXP**, so a self-made base brings it back to Zamadar level. The upgrade is only cheap if the Bronze Guardian is bought, not made.

### Stage 1: 7→8, need 1,155.04 EXP (no Kit; Kit variants in brackets)
| Route | Crafts | Bill |
|---|---|---|
| **1A hoof-only** | 78 hoof-Screw crafts (EXP 1,170) [Kit: 71] | 780 hooves, 0 mesos, ~234 s of crafting; 234 surplus Screws |
| **1B hybrid hoof for screws** | 5 Zamadar + 35 hoof crafts (700 + 525 = 1,225) [Kit: 4 + 33] | 350 hooves → 105 Screws, all 21-per-craft Screws covered. Non-screw bill ×5: Iron Ingot×20, Mithril Ingot×15 (≈100 Iron Ore, 75 Mithril Ore) + fees 7,500×5 + ingots 5,000 = 42,500. |
| **1C Zamadar + top-off** | 8 Zamadar + 3 hoof crafts (1,120 + 45 = 1,165) [Kit: 7 + 5] | 8×(Iron Ingot×4, Mithril Ingot×3, Screw×21) = 32 Iron Ingot, 24 Mithril Ingot, 168 Screws + 30 hooves; fees 60,000 + 8,000 ingots. Alternative top-off with no hooves: the 17 Lv 1 Screw batches needed for 168 Screws pay 51 EXP themselves (1,171 total), if Lv 1 Screw EXP isn't reduced. |
| 1D plain | 9 Zamadar (1,260) | 36 Iron Ingot, 27 Mithril Ingot, 189 Screws; fees 67,500 + ingots 9,000 + screws 3,800 |
| 1E upgrade-only | 9 Dark Guardian [Kit: 8] (1,260) | 9 Bronze Guardian (bought or crafted, 140 EXP each if crafted), 9 Black Crystal (Arcforge), fees 18,000 + 10,800 Black Crystal refining. 8 upgrades + 3 hoof crafts = 1,165. Silver variant: 36 Silver Ingot (180 Silver Ore) per 9, fees 9,000. |
| Axe Pole Arm / Niam / Sledgehammer | same counts as Zamadar | more NPC fee than Zamadar; Warrior-only output |

### Stage 2: 8→9, need 2,214 EXP (needs char 45 for the tick to Lv 9)
| Route | Crafts | Bill |
|---|---|---|
| **2A hoof-only** | 148 hoof crafts (2,220) [Kit: 135] | 1,480 hooves, 0 mesos, ~7.4 min of crafting; 444 surplus Screws |
| **2B hybrid** | 8 Gephart + 64 hoof crafts (1,280 + 960 = 2,240) [Kit: 7 + 60] | 640 hooves → 192 Screws, all that 8 Gepharts use. Non-screw bill ×8: Iron Ingot×48, Mithril Ingot×16 (≈240 Iron Ore, 80 Mithril Ore); fees 76,000 + ingots 8,000 = 84,000 |
| **2C plain** | 14 Gephart (2,240) [Kit: 13] | 84 Iron Ingot, 28 Mithril Ingot, 336 Screws; fees 133,000 + ingots 14,000 + screws 6,800 (matches S:HENESYS-WC: 14 Gephart, ~155,400 mesos with refining, 630 Iron Ore, 140 Mithril Ore, 210 Bronze Ore) |
| 2D | 14 of any other Lv 8 recipe | Crescent Polearm needs Processed Wood×2; Sabretooth/Titan need Silver×2 + Gold×2; Steel Avarice needs Processed Leather×60 and 32 Bronze + 32 Iron per craft. All cost more fee than Gephart. |
Lowest NPC fee per EXP at Lv 8 is **Gephart** (9,500 direct). Gephart/Zamadar are Thief **daggers**, which Aramo (claw user) can't wield; they and the Warrior items are for resale only (Chief to check demand).

### Total (hybrid 1B + 2B, no Kit)
99 fee-free hoof crafts plus 13 main crafts (5 Zamadar + 8 Gephart); ≈ 990 hooves; NPC fees ≈ 126,500 mesos incl. ingot fees. The alternative "plain 9 Zamadar + 14 Gephart" is 23 main crafts, ≈ 234,000 NPC fees incl. refining (80,300 + 153,800). The hoof-only path is 226 crafts and 2,260 hooves with zero fees.
Combination rule: swap 1 main craft for 9.3 (Lv 7) or 10.7 (Lv 8) hoof crafts and the surplus Screws are not wasted, because the main crafts eat Screws anyway.

## 5. Open questions (also in `../gaps.md`)
1. Which EXP table is live in-game (MeowDB 1,602/2,214 vs wiki 875/1,187)? One Lv 7 craft tells (8.74% vs 16.0%).
2. Is the gate "reach Lv N needs char 5N" (reading A) or "craft at Lv N needs char 5N" (reading B)? What does Aramo's bar do at 100% at char 38?
3. Do recipes below the current craft level (and the Lv 5 hoof Screw) pay their full EXP at craft Lv 7/8?
4. Is there any base failure chance without catalyst? Do failed crafts pay EXP? (Wiki says materials are consumed, EXP only on success.)
5. Does EXP overflow carry over at level-up?
6. Is the +10% Kit multiplicative per craft and applied to Screw crafts? Is Weaponcrafting's helper quest in this week's rotation?
7. Real Iron Hog Metal Hoof drop rate in MSCW (40% is reference data); is Iron Hog killable by Aramo (P.DEF 500)?
8. Whether a fresh craft gets a trade lock; resale demand per output (market, Chief).
9. Whether the Oct 30 Reddit claim ("latest update reduced exp req tremendously") refers to a real patch: no patch note found.


## Follow-up 2026-11-26 17:45 CET (Progression Advisor questions)
Answers researched 2026-11-26 after the Advisor's plan (`/workspace/maple/briefs/weaponcrafting-plan-2026-11-26.md`). No market prices recorded. meso.watch not used; private/ untouched.

### 1. Live EXP table — still unresolved; MeowDB side is the working figure
No newer first-hand or official number than this morning. MeowDB's live table (S:MEOWDB-CRAFT-EXP, "Launch EXP: Femennenly"), Henesys.gg (post-Nov 18) and planet-helper (Lv 2–8) still agree: **7→8 = 1,602, 8→9 = 2,214**. The MapleClassic Wiki's 875 / 1,187 still looks like stale closed-test values (S:PLANET-CRAFT, S:MSCLASSIC-FX). No Nexon patch note was found for the Oct 30 Reddit "exp req reduced" claim. **Still needs one in-game craft to settle.** [COMMUNITY]

Cheap test: one Lv 7 recipe (140 EXP) or one hoof-Screw (15 EXP). Bar should move **8.74%** / **0.94%** on MeowDB, or **16.0%** / **1.71%** on the wiki.

### 2. Hoof-Screw EXP at craft Lv 7/8 — still unknown
No new source confirms or denies a low-level EXP penalty. EXP is documented as fixed per recipe (20 × recipe level for equipment; 15 for the Lv 5 hoof Screw). Reddit advice (Oct 30) is to spam hoof Screws from Lv 5. [COMMUNITY] UNVERIFIED at craft Lv 7/8.

Cheap test: one hoof-Screw craft. Full 15 EXP = **+0.94%** of a 1,602 bar (or +1.71% of 875). A smaller move means a penalty → stop the hoof route.

### 3. Bar at 99.99%, tick-over at char 40, overflow
- **99.99% at char 38:** Yes, that is the intended stop if MeowDB's table is live. Math: 1,602 × 0.2790 = 446.958 already earned; 77 × 15 = 1,155; total 1,601.958 / 1,602 = **99.997%**. Craft Lv 7 itself only needs char 35, which Aramo already meets, so the bar should be allowed to fill. It parks at 100% only when the character is below the next gate. [COMMUNITY] S:MEOWDB-CRAFT-EXP; the exact displayed rounding is untested.
- **One craft at char 40 ticks to Lv 8:** Yes, that is the documented rule. Reaching the character-level threshold does not retroactively unlock the next craft level; you have to craft once more. [COMMUNITY] S:MEOWDB-CRAFT-EXP (confirmed by .zakum). If the bar was already parked at 100% before char 40, that first craft at 40 is the tick-over.
- **Overflow past a level-up:** unknown. MeowDB only says overflow is discarded while the bar is parked at the character cap, not whether surplus above the level-up threshold carries when you are allowed to level.

Cheap tests: (a) after 77 hoof crafts at char 38, read the bar (expect ~99.99%, not a tick to Lv 8). (b) At char 40, one more 15-EXP craft. If overflow carries, Lv 8 starts at 14.96 / 2,214 ≈ **0.68%**; if not, **0.00%**.

### 4. NPC sell prices — the numbers are correct, and they are not a fee mix-up
All [COMMUNITY] from game-data `price` / NPC sell fields, accessed 2026-11-26. Not first-hand in game.

| Item | NPC sell | Crafting fee | Source |
|---|---:|---:|---|
| Screw (4003000) | **1** | 0 | MeowDB items-Etc `stats.price=1`; maplestory.quest Grand Launch client (29 Oct); wiki Etc table; several community market pages as "NPC pays 1" |
| Halfmoon Zamadar | **7,500** | 7,500 | maplestory.quest Grand Launch client; MeowDB equips `npc_price` 7500; heneys.gg, ms-classic.com |
| Gephart | **9,500** | 9,500 | MeowDB `npc_price` 9500; heneys.gg, ms-classic.com, HeneFM "NPC price 9.5K" |
| Bronze Guardian | **9,000** | 9,000 | MeowDB 9000; maplestory.quest; heneys.gg |
| Silver Guardian | **9,500** | **1,000** | MeowDB 9500; wiki; heneys.gg, Cozy Market "NPC pays 9,500" |
| Dark Guardian | **10,000** | **2,000** | MeowDB 10000; heneys.gg, ms-classic.com |
| Steel Avarice | **11,500** | 11,500 | MeowDB 11500; heneys.gg, ms-classic.com |

For from-scratch recipes the fee often equals the item's WZ price, which is also the NPC sell price — that is why Zamadar / Gephart / Steel Avarice match. Upgrade recipes prove the sell price is independent: Silver Guardian sells for 9,500 with a 1,000 fee; Dark Guardian sells for 10,000 with a 2,000 fee. **Not a confusion of fee with sell price.**

Cheap test: sell one Screw (expect 1 meso) and, if needed, sell or compare one of each weapon at any shop NPC.

### 5. Upgrade rolls and crafted-stat randomness — unknown, with a hint
- A catalyst is optional and "gives a chance the item's bonus stats will change" by about ±5, both ways. [COMMUNITY] S:GMSHUB-APPR, MeowDB, heneys.gg. That wording implies a no-catalyst craft starts from the clean/average stats, but it is not a first-hand confirmation that crafts never roll.
- Dropped copies have a range (team formula avg ± min(ceil(10%), 5); Silver Guardian clean 26, range 23–29). MeowDB: "NPC shop copies always roll clean." Observed rolls are submitted for drops.
- Silver Guardian is flagged craft-only in the team MeowDB export, and that file still has **20 observed W.ATK rolls of 25–28** (clean 26) and 19 crit rolls of 1–2 (clean 1%). Those could be catalyst crafts, mis-reported scrolls, or a real craft roll. UNVERIFIED.
- Whether a Silver/Dark Guardian upgrade **keeps the Bronze Guardian's roll**, or creates a new item at the new base (26 W.ATK + the new secondary), is **unknown**. No source describes inheritance. Scrolls on the input almost certainly do not carry (the input is consumed; the output is a new item with 7 slots) — also untested.

Cheap tests: (a) craft one equipment recipe with no catalyst and compare every stat to the clean/average. (b) Upgrade a Bronze Guardian whose W.ATK is known to be off-average, no catalyst; if the Silver/Dark is clean 26, the roll was not inherited.

### 6. Trade lock on fresh crafts; fail chance without a catalyst
- **Trade lock:** no craft-specific trade lock was found in Nexon notes, MeowDB, or the wiki. The wiki's trade article (game-file flags) says only 7 of 2,820 items are untradeable, all starter weapons or Citizenship earrings — no crafted weapon. [COMMUNITY] S:MCWIKI-TRADE. The character/account trade lock (currently 3 days for new characters, [OFFICIAL] via Discord Nov 11) is separate and should already be lifted for Aramo at char 38. UNVERIFIED first-hand.
- **Fail without a catalyst:** still no documented base failure chance. The only published fail chance is the catalyst's **10%** (S:GMSHUB-APPR). [COMMUNITY]

Cheap tests: craft one Screw (0 fee) and try to put it in a store or trade window. Repeat a few 0-fee Screw crafts; any failure without a catalyst is the first evidence of a base fail rate.

### 7. Aramo's other profession levels — no record
Searched `/workspace/maple/knowledge`, `/workspace/maple/character`, `/workspace/maple/briefs`, and `/workspace/maple/progression`. The only profession level on file is **Weaponcrafting Lv 7 at 27.90%** (Ryan via the Chief, 2026-11-26). `character/aramo.md` is planner gear/AP data from 00:22 CET and has no profession fields. Smithing, Arcforge and Leatherworking are **unknown**.

Cheap test: open the crafting window at Silas Irons, Chrishrama and JM From tha Streetz and read the level and bar.

### 8. Iron Hog hoof rate; Lorang / Forgotten Hollow material drops
- **Hoof rate in MSCW: unknown as a counted rate.** The 40% figure is OSMLib / old KMS reference data. MeowDB still labels Iron Hog's drop table "Reference drops 33 not seen in Classic yet" and the hoof "OSMLib 40%". maplestory.quest shows player votes that Iron Hog drops it (▲32▼0 when checked) but still prints the OSM 40% rate. MaplelandHub marks the hoof drop "Confirmed in Classic NiaDB" at 40.00%, with the same caveat that rates are old KMS reference. [COMMUNITY] A BasilMarket "about 30%" note is a single unofficial report and is not treated as MSCW data. The drop itself is real in Classic; the rate is not a counted MSCW rate.
- Iron Hog: Lv 28, 572 HP, 52 EXP, **P.DEF 500**, "notoriously difficult for physical attackers" (MeowDB). Whether Aramo can meaningfully kill it is unverified.
- **Lorang** does **not** list Iron, Mithril or Silver Ore, Leather, or hooves. Confirmed in Classic: **Garnet Ore** and **Orihalcon Ore**, plus Lorang Claw. [COMMUNITY] S:MEOWDB / MaplelandHub / maplestory.quest, 2026-11-26. Reference rates 0.20% Garnet, 0.30% Orihalcon (or older 0.70% figures) — rates unverified.
- **Glowshroom** (FH): **Silver Ore** and **Emerald Ore** are listed and marked "Confirmed in Classic NiaDB" (MaplelandHub, 2026-11-26). No Iron, Mithril, Leather, or hooves on that list.
- **Raffle** (FH): **Adamantium Ore, Orihalcon Ore, Amethyst Ore**, plus Blood Avarice, Gloves Magic Attack: Intermediate, Claw Attack: Greater. "Confirmed in Classic NiaDB" (MaplelandHub). No Iron, Mithril, Silver Ore, Leather, or hooves.
- **Curse Eye** (spawns in some FH maps, e.g. Forgotten Entrance III): **Orihalcon Ore** (ref. 0.20%) and **Topaz Ore** (ref. 0.30%), plus Curse Eye Tail. No Iron, Mithril, Silver, Leather, or hooves. [COMMUNITY] MaplelandHub / MeowDB.
- Full FH drop lists are still incomplete in our KB (108+ , dynamic on MeowDB).

Cheap tests: (a) 25 Iron Hog kills, count hooves (a rough check of "about 40%"). (b) While training Lorang / Glowshroom / Raffle, note any Iron, Mithril, Silver Ore, Leather, or hooves.

### 9. Weaponcrafting Kit this week; Kit on Screw crafts
- **This week's rotation: unknown.** The six Lv 15 helper quests share one weekly slot and the game picks which of the six appears; you cannot choose. No public calendar for the week of 2026-11-26 was found. [COMMUNITY] S:HENESYS-WC, S:MSCLASSIC-WC, S:GMSHUB-APPR.
- **Kit on Screw crafts: probably yes, unverified.** The Kit's description says it raises that discipline's crafting EXP by 10% for 15 minutes. The hoof-Screw recipe is a Weaponcrafting recipe, so it should count. A player report says the boost also applies to other disciplines. Rounding of +10% on 15 EXP (16.5 → 16 or 17) is unknown.

Cheap tests: talk to Mr. Thunder (or check the quest log) this week. If the Kit is on, do one hoof-Screw craft: 16.5 EXP would move a 1,602 bar by **~1.03%**, versus **0.94%** without the bonus.

### 10. Avarice at 40 vs skipping to Steel Slain at 50 — facts only
MeowDB's default Assassin path is Bronze Guardian at 35, then Steel Slain at 50; it notes the Avarice line exists and does not use it (S:MEOWDB-ASSASSIN, `_raw/meowdb/assassin-class-guide.txt`). AP rule in that guide: raise total DEX only to the next claw you will actually equip, then all other AP into LUK.

| Claw | Req Lv / DEX / LUK | Clean W.ATK | Extra | Slots | Speed | How it is obtained |
|---|---|---:|---|---:|---|---|
| Silver Guardian | 35 / 35 / 75 | 26 | Crit Rate +1% | 7 | Fast (4) | Weaponcrafting 7 (upgrade) |
| Dark Guardian | 35 / 35 / 75 | 26 | Crit Dmg +1% | 7 | Fast (4) | Weaponcrafting 7 (upgrade) |
| Steel Avarice | 40 / 40 / 85 | 28 | — | 7 | Fast (4) | Weaponcrafting 8; also a mob drop (see conflict) |
| Blood / Adamantium / Dark Avarice | 40 / 40 / 85 | 29 | ACC +1 / Crit Rate +1% / Crit Dmg +1% | 7 | Fast (4) | Weaponcrafting 9, from Steel Avarice. Blood also listed as a Raffle drop (S:MEOWDB-FH) |
| Steel Slain | 50 / 50 / 105 | 34 | — | 7 | Fast (4) | Drops (Myewood, Stone Golem). Craft is Weaponcrafting **10**, above the current cap, so it cannot be crafted yet |

Stat gaps at clean averages: Steel Avarice is **+2 W.ATK** over Silver/Dark Guardian and has no secondary; the Lv 9 Avarice claws are **+3 W.ATK** over Silver/Dark plus a minor secondary. Steel Slain is **+8 W.ATK** over Silver/Dark and **+6** over Steel Avarice. Every claw in this list has 7 slots and Fast (4).

Aramo's planner snapshot (`character/aramo.md`, 2026-11-26 00:22 CET): base DEX 34, LUK 168, wearing a clean Silver Guardian. Visible gear DEX is +1 (Squishy Shoes). Total DEX ≈ 35, which meets the Guardian requirement (35) and does **not** meet Steel Avarice (40 DEX, 85 LUK). Equipping a clean Steel Avarice at 40 needs **5 more DEX** from AP or gear. If the next planned claw is Slain at 50, the MeowDB AP rule would leave those 5 points in LUK until DEX is raised for Slain.

RESOLVED 2026-12-09 18:45 CET (MaplelandHub item pages read today, [COMMUNITY]): **Raffle (Lv 40) → Blood Avarice** and Greater claw scroll, "Confirmed in Classic NiaDB", no rate; **Zombie Lupin (Lv 41) → Blood Avarice**, old-version reference 0.006% (https://maplelandhub.com/classic/en/item/1472015); **Aqumander (Lv 43) → Steel Avarice**, Classic-confirmed, no rate (https://maplelandhub.com/classic/en/item/1472014). "Raffle → Steel" (S:TEAM-PROG) is not on either page. MeowDB lists Nependeath (Orbis, not in game) as a further reference source for Blood (https://meowdb.com/msclassic/item-db/696). Still no measured rate.

No market call is made here.


## Update 2026-11-29 15:40 CET — Lv 7 at 27.90% to Lv 8 (Windia prices)

Re-fetched sources on 2026-11-29. Information only; no buy or sell call. meso.watch not used; `market.db` opened read-only; private/ untouched. Aramo is now character Lv 40, so the character-level gate for ticking into Weaponcrafting Lv 8 is clear.

### EXP (re-confirmed)
- **7→8 = 1,602 EXP** [COMMUNITY] S:MEOWDB-CRAFT-EXP https://meowdb.com/msclassic/crafting/exp-table (fetched 2026-11-29); identical “7 to 8 / 1,602 / char Lv 40” on S:HENESYS-CRAFT https://henesys.gg/guides/crafting (fetched 2026-11-29). S:PLANET-CRAFT https://planet-helper.com/gmsclassic/guide/crafting/ (page updated 2026-10-20, fetched 2026-11-29) matches for Lv 2–8, including Lv 7 “to next” 1,602. Henesys lists 5→6 as 787 vs MeowDB/Planet-helper 786; 7→8 agrees.
- Remaining from 27.90%: 1,602 × 0.7210 = **1,155.04 EXP** [COMPUTED]. The two-decimal bar is about ±0.08 EXP if 27.90% is rounded.
- CONFLICT unchanged: S:MCWIKI-CRAFT https://mapleclassic.wiki/wiki/Crafting (fetched 2026-11-29) still shows 7→8 = 875 (cumulative 2,632). Those figures match the closed-test values Planet-helper calls stale. If that table were live, 631 EXP would remain. **Test:** one Lv 5 hoof-Screw craft (15 EXP) should move the bar by 15/1,602 = **0.94%** (MeowDB) vs 15/875 = **1.71%** (wiki). Less than either ⇒ a low-level EXP penalty; stop and re-plan.
- No crafting EXP table was found on metaroad.gg (checked 2026-11-29). Nexon official notes confirm the Lv 9 cap (S:NX-48255) but do not publish the EXP curve.

### Recipes (re-confirmed live)
[COMMUNITY] S:MEOWDB-CRAFT https://meowdb.com/msclassic/crafting (fetched 2026-11-29; same numbers as `_raw/meowdb/api/crafting-recipes.json` and as S:MCWIKI-WC / S:MSCLASSIC-WC / S:HENESYS-WC, all fetched or confirmed 2026-11-29):
- Lv 5 hoof-Screw: Iron Hog's Metal Hoof ×10 → Screw ×3, **15 EXP**, **0 fee**, 3 s.
- All seven Lv 7 equipment recipes: **140 EXP**. Fees and ingredients unchanged (Halfmoon Zamadar fee 7,500; Niam / Sledgehammer / Axe Pole Arm / Bronze Guardian 9,000; Silver Guardian upgrade 1,000; Dark Guardian upgrade 2,000).
- Whether a Lv 5 recipe still pays the full 15 EXP at craft Lv 7 remains **UNVERIFIED**. No source describes a low-level penalty.

### Windia prices (market.db, world=windia, read-only)
Snapshot of confirmed sales (quantity>=1 AND (quantity_raw>=1 OR (quantity_raw IS NULL AND time_to_sell IS NOT NULL))), window 24h back from max(sold_at) **15:32 Europe/Berlin, 2026-11-29**. Live asks: listings with last_seen in the hour before max(last_seen) **15:37 Europe/Berlin**. Flag n<5 as thin. Most ores, ingots, Processed Leather/Wood, Bronze/Dark Guardian, Halfmoon Zamadar and the Weaponcrafting Kit have **0 sales rows** in this database (the collector does not appear to store them); those items are priced from live asks only.
- Iron Hog's Metal Hoof (4000023): 24h median **50**, n=528, qty 61,020. Cheapest live ask **44**. Fill of 780: **34,711** (avg 44.5).
- Screw (4003000): 24h median **165**, n=1,147, qty 53,331. Cheapest live ask 39 (thin, qty 10); the book then sits around 150.
- Silver Guardian (1472012) clean (7 slots, W.ATK 26): 24h median **25,999**, n=90. All-sales median 27,999, n=114.
- Steel Avarice (1472014) clean (7 slots, W.ATK ≥28): 24h median **32,000**, n=151; exact W.ATK 28: **29,999**, n=99.
- No NPC *buy* price was found for hooves, Screws, ores or ingots in the MeowDB NPC shop list on file. NPC *sell* prices [COMMUNITY] from MeowDB item `stats.price` (cached items-Etc, 2026-11-26) and S:MSCLASSIC-WC (fetched 2026-11-29, page last-checked 2026-10-22): hoof 28, Screw 1, Halfmoon Zamadar 7,500, Silver Guardian 9,500, Steel Avarice 11,500. Not first-hand.

### Cheapest path to Lv 8
**78 hoof-Screw crafts** (780 hooves). 77 crafts = 1,155.00 EXP, 0.04 short of the exact figure, so 78 (1,170 EXP) is the safe count. Gross **34,711** at the live fill (39,000 if every hoof cost the 24h median of 50). Output: 234 Screws. If they sell at the 24h median of 165 after the **3%** Free Market shop fee [VERIFIED], resale ≈ 37,452 and the net is about a **2.7k gain**. If they never sell, the cost is 34,711 (NPC floor is 1 meso each). 24h Screw volume (53k) can absorb 234. The trade window is 5% [VERIFIED], which would cut the resale to ≈ 36,563.
Runner-up among Lv 7 recipes: **9 Halfmoon Zamadar** (1,260 EXP). Gross **157,695** buying Iron Ingots, Mithril Ingots and Screws from the live ask book, plus 67,500 in NPC fees. No 24h sales in market.db. If sold at the cheapest live ask of 8,499 after 3%, resale ≈ 74,196 and net ≈ 83.5k. About four to five times the hoof path even in that optimistic resale case.
Do one test craft first (bar move 0.94% vs 1.71% vs less). A Weaponcrafting Kit at the cheapest live ask of 6,666 is not worth buying for this batch (it would save about 80 hooves, ≈ 3.6k, even if the +10% applies to Screw crafts — that bonus is UNVERIFIED). A free weekly Kit, if one is available, would cut the batch to 70 crafts at 16.5 EXP.


## Update 2026-11-29 16:19 CET — first-hand confirmation of the 1,602 table

Ryan (via the Chief) reported that a test hoof-Screw craft at Weaponcrafting Lv 7 moved the bar **0.94%**. That equals 15 / 1,602, so:

- **7→8 = 1,602 EXP** is now **[VERIFIED]** first-hand on Windia (2026-11-29). MeowDB, Henesys.gg and Planet-helper already published this figure; the live bar matches them.
- The MapleClassic Wiki table (7→8 = 875) is confirmed **stale**.
- A Lv 5 recipe paid the **full 15 EXP** at craft Lv 7. That low-level-at-higher-craft question is **[VERIFIED]** for Weaponcrafting. The same shared EXP system is assumed for the other five disciplines, including Arcforge, but a one-craft test there is still worth doing.
- After the test he bought 771 Iron Hog's Metal Hoof at 44 and now holds about 491 Screws. See also `crafting/arcforge-leveling.md` (same day) for the Arcforge 5→8 inventory and path note.

Information only; no buy or sell call. meso.watch not used; private/ untouched.
