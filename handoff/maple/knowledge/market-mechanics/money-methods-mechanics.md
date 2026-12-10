# Money-method mechanics (MSCW / Windia) — 2026-11-27

Dated **2026-11-27 ~23:50 CET** (Europe/Berlin, UTC+1). Written for the Market Historian’s clean-slate review of Ryan’s Windia Free Market plan (same-night Intermediate-scroll and older-NX flips, 10%/10k net rule, about 6.25M cash, 24 shop slots, no equips or trade-once items). **Information only — not a buy, sell, or strategy recommendation.**

**Character context:** Aramo is a Lv 38 Assassin. Only Weaponcrafting is on file (Lv 7 at 27.90%). Training EXP/hr is prioritized, so time-heavy methods compete with that. Craft Lv 8 needs character Lv 40; craft Lv 9 needs 45. Citizenship Gloves Attack Lesser needs Grade 9 and character Lv 52.

**Conventions:** [OFFICIAL] Nexon; [COMMUNITY] fan sites / MeowDB / wiki; [VERIFIED] first-hand team observation. Source IDs in `../sources.md`. Nothing invented. Market figures in §Snapshot are a **read-only collector snapshot** from `/workspace/maple/data/market.db` (no mesos.watch API call; meso.watch not used), labelled with the read time. They are context, not a standing price table.

Related files: `free-market-and-stores.md`, `trading-restrictions.md`, `second-account-shop.md`, `../crafting/recipes-lv1-9.md`, `../crafting/weaponcrafting-leveling.md`, `../scrolls/scroll-system.md`, `../scrolls/scroll-list-full.md`, `../scrolls/glove-scrolling-ev.md`, `../potions-npc-shops/`, `../bosses/`, `../party-quests/README.md`, `../quests/README.md`.

---

## 1. Crafting

Six professions, all unlockable from character Lv 10, no cap on how many one character can learn [OFFICIAL] S:NX-GUIDE-46485. Cap is **Lv 9** as of Nov 18 [OFFICIAL] S:NX-48255. Lv 10 rows exist in recipe data and cannot be crafted yet [COMMUNITY] S:MEOWDB-CRAFT.

| Profession | NPC / town | What it makes (high level) |
|---|---|---|
| Smithing | Silas Irons, Perion | Ingots; metal armor, helms, shields, some gloves/boots; housing |
| Weaponcrafting | Mr. Thunder, Perion (needs Silas first) | Screws; melee weapons and claws; housing station |
| Tailoring | Francois, Ellinia | Processed Cloth, thread; cloth hats/shoes; Fairy Tapestry (Lv 9) |
| Woodcrafting | Vicious, Henesys Market | Processed Wood; bows/crossbows; arrows; chairs |
| Leatherworking | JM From tha Streetz, Kerning | Processed Leather; leather armor; Fairy Study Books (Lv 9) |
| Arcforge | Chrishrama, Sleepywood | Gems, parchment; wands/staves; **Enchant scrolls (Lesser only)** |

**Gates.** Crafting Lv N needs character Lv **5×N** (Lv 6 = char 30, 7 = 35, 8 = 40, 9 = 45). The EXP bar parks at 100% until the character level catches up; crafts made at the cap are wasted; one more craft after reaching the character level ticks over [COMMUNITY] S:MEOWDB-CRAFT-EXP. Equipment recipes pay **20 × recipe level** EXP; material recipes pay 3 × level in the usual pattern (Screw exceptions: 3 EXP for the Lv 1 batch, 15 EXP for the Lv 5 hoof recipe) [COMMUNITY] S:MEOWDB-CRAFT. EXP table used here: 7→8 = 1,602, 8→9 = 2,214 [COMMUNITY] S:MEOWDB-CRAFT-EXP, S:HENESYS-CRAFT. CONFLICT: mapleclassic.wiki still shows 875 / 1,187 (likely stale). Full 376-recipe table: `../crafting/recipes-lv1-9.md`.

**“Lv 30–70 recipes”** in this brief = recipes at craft Lv 6–9 (usable in the character 30–45+ band) plus the material recipes that feed them. Lower-level recipes stay usable at a higher craft level; whether they still pay full EXP at craft 7/8 is **UNVERIFIED**.

**Fees** are NPC crafting fees (a game rule), paid on a successful attempt. No disassembly or refund mechanic was found [COMMUNITY] absence; UNVERIFIED in-game.

**Success / fail.** No base failure chance is documented (Nexon, MeowDB, Henesys.gg, ms-classic, wiki). Recipes are described as always producing the item [COMMUNITY, absence]. The only published fail chance is a **catalyst’s 10%** in exchange for a bonus-stat swing of about ±5 [COMMUNITY] S:GMSHUB-APPR. The Scroll catalyst gives a chance the Lesser comes out as Intermediate / Greater / Chaos at an **unpublished** rate [COMMUNITY] S:MSC-SCROLLTIERS. Failed crafts: wiki says materials are consumed and EXP is only paid on success — unconfirmed. Catalysts are optional and tradable; they drop from field bosses and King Slime [COMMUNITY] S:MEOWDB-CRAFT, S:MEOWDB-BOSSES.

**Tradeability of inputs and outputs.** Ores, ingots, leather, cloth, wood, screws, gems, parchment, Fragment of Magic, Kits and all four catalysts are ordinary tradable items (not in the MeowDB `untradeable` flag set; accessed 2026-11-26). Crafted **equipment and Lesser scrolls** are likewise unflagged — they are normal tradeable gear/use items [COMMUNITY] S:MCWIKI-TRADE, MeowDB item flags. A short-term trade lock on a *fresh* craft was not found; UNVERIFIED first-hand. Using a catalyst is not documented to change tradeability; it only changes bonus stats (equipment) or scroll tier (Arcforge).

**Exceptions (crafted outputs that are untradeable):** Woodcrafting Lv 2 **The Yellow Relaxer** and Lv 5 **The Red Relaxer** are flagged `untradeable` in MeowDB [COMMUNITY]. Other crafted housing (stations, lights, beds, chests, Fairy Tapestry / Study Books, chairs such as the Red Chair) is **not** flagged untradeable in that dump. Boss-drop housing (Mano Statue, Stumpy Figure, etc.) is still **unknown / to verify** (`../bosses/boss-drops.md`). Untradeable non-craft items that can be confused with outputs: Citizenship earrings, beginner weapons, Citizenship chairs [COMMUNITY] MeowDB flags.

### Material / refine recipes (fees are NPC fees)

| Profession | Lv (char gate) | Output | Inputs | Fee |
|---|---|---|---|---|
| Smithing | 1 (10) | Bronze / Iron Ingot | 5 of that ore | 100 |
| Smithing | 2 (10) | Mithril Ingot | Mithril Ore ×5 | 200 |
| Smithing | 3 (15) | Adamantium / Gold Ingot | 5 of that ore | 300 |
| Smithing | 4 (20) | Silver Ingot | Silver Ore ×5 | 400 |
| Smithing | 5 (25) | Orihalcon Ingot | Orihalcon Ore ×5 | 500 |
| Weaponcrafting | 1 | Screw ×10 | Bronze Ingot ×1 + Iron Ingot ×1 | 0 (ingot fees 200 if made from ore) |
| Weaponcrafting | 5 (25) | Screw ×3 | Iron Hog's Metal Hoof ×10 | 0 |
| Tailoring | 1 | Processed Cloth | Pig's Ribbon ×10, or Leaf ×10, or Animal Fur Bundle ×5 | 100 |
| Tailoring | 1 | Spool of Thread ×10 | Animal Fur Bundle ×1 | 100 |
| Tailoring | 9 (45) | Processed Cloth | Tablecloth ×10 | 900 |
| Woodcrafting | 1 / 2 / 3 / 5 | Processed Wood | Tree Branch ×10 / Firewood ×5 / Seedling ×5 / Wooden Board ×5 | 100 / 200 / 300 / 500 |
| Leatherworking | 1 / 4 / 6 / 9 | Processed Leather | Leather ×5 / Jr. Necki Skin ×10 / Ligator Skin ×10 / Croco Skin ×10 | 100 / 400 / 600 / 900 |
| Arcforge | 1–6 | Gems (1 ore → 1 gem) | Garnet/Aquamarine 200; Emerald/Topaz 400; Sapphire 600; Opal 800; Amethyst 1,000; Diamond / Black Crystal 1,200 | as listed |
| Arcforge | 2 (10) | Processed Parchment | Leather ×3 | 200 |
| Woodcrafting | 1 / 4 / 7 | Arrows ×500 (bow or xbow) | Processed Wood + Stiff Feather (+ Bronze/Iron Ingot at 4/7) | 0 |
| Woodcrafting | 1 | Convert 100 arrows of one type → 50 of the other | — | 0 [OFFICIAL] S:NX-47298 (50 per craft) |

Lv 10 arrow recipes exist in data and are not available.

### Arcforge Lesser-scroll recipes (all use a Scroll Crafting Catalyst, optional)

Every recipe makes a **Lesser**. Inputs are Processed Parchment ×1 + Fragment of Magic + gems. Fee 10,000 at Lv 2–7; 20,000 at Lv 8 (earring stat Lessers); 30,000 at Lv 9 (Gloves Accuracy / Crit. Rate Lesser, and Fragment of Magic ×45 instead of ×10) [COMMUNITY] S:MEOWDB-CRAFT; Lv 9 pair also [OFFICIAL] S:NX-48255. Cape STR/DEX/INT/LUK Lesser recipes are **Lv 10 (n/a)**. There is no Arcforge recipe for Gloves Attack, Claw Attack, or any Intermediate/Greater/Chaos as a guaranteed output.

### Notable equipment recipes in the Lv 30–70 band (tradeable inputs and outputs, unless noted)

Full ingredients and fees are in `recipes-lv1-9.md`. Highlights that come up in merching:

- **Weaponcrafting 6** (char 30): Steel / Mithril / Adamantium Guards (claws). Fees 6,500 / 1,000 / 2,000 (upgrades of Steel Guards).
- **Weaponcrafting 7** (char 35; open to Aramo): Halfmoon Zamadar (fee 7,500); Bronze Guardian (9,000) and its upgrades Silver Guardian (1,000) / Dark Guardian (2,000); several Warrior 35 weapons (9,000).
- **Weaponcrafting 8** (char 40): Gephart (9,500); **Steel Avarice** (11,500; base for the Lv 9 claws); Warrior 40 weapons (11,500). No upgrade-only recipe at 8.
- **Weaponcrafting 9** (char 45): Blood / Adamantium / Dark Avarice (Steel Avarice + 5 Garnet / Adamantium Ingot / Black Crystal); Yellow / Indigo Mop. Fees 40,000–45,000 [OFFICIAL] list; fees [COMMUNITY].
- Smithing / Tailoring / Leatherworking 6–9: armor, gloves, boots, hats (fees from ~1,800 up to 58,800 for Smithing Lv 9 Emerald/Dark Dome).
- Arcforge 6–9: Mithril Wand, Wizard Wand, Fairy Wand, Arc Staff (Lv 9 fee 115,000).

NPC sell prices of several crafted claws/daggers sit at or near the **from-scratch fee** (Zamadar 7,500, Gephart 9,500, Steel Avarice 11,500); upgrade sell prices are independent (Silver Guardian 9,500 with a 1,000 fee; Dark Guardian 10,000 with a 2,000 fee). Screw NPC sell = 1 meso [COMMUNITY] game-data `npc_price`, 2026-11-26; not first-hand.

Aramo: Stage 1 of Weaponcrafting 7→8 (~1,155 EXP) is open now; Lv 8 tick-over needs char 40; Lv 9 needs char 45. Smithing / Arcforge / Leatherworking ranks for Aramo are unknown.

---

## 2. NPC buy and sell prices (floors and ceilings)

NPC prices are fixed game rules, not market prices [COMMUNITY] S:MEOWDB-SHOPS, S:MEOWDB-ITEMS (accessed 2026-11-26). `stats.price` in MeowDB is the **NPC sell-back** (what an NPC pays you). Shop tables in `../potions-npc-shops/npc-shops-full.md` are what NPCs **charge**. El Nath / Orbis shops are COT2 (those towns are not open). Kerning citizenship-shop prices are before the town discount.

### Scrolls

- **NPC sell-back of every scroll, all four tiers, is 1 meso.** Not a useful floor [COMMUNITY] MeowDB `price` on all 208+ scroll items.
- **NPC shops sell Lessers only** (no Intermediate / Greater / Chaos in any shop on file).
- **El Moth** (The Tree That Grew III, Victoria Road, launch): 1H / dagger Attack Lesser **30,000**; 2H / claw / bow / crossbow / spear / polearm / wand / staff Lesser **60,000** [COMMUNITY] S:MEOWDB-SHOPS, in-game shop screenshots 2026-10-12. No purchase-limit is documented.
- **Tulcus** (The Swamp of Despair II, launch): Hat Acc/HP/MP, Topwear DEF, Bottomwear DEF, Shield DEF Lesser **20,000**; Overall DEF, Shoes Evasion, Cape W.DEF / M.DEF / Accuracy Lesser **40,000** [COMMUNITY] same. No Gloves Attack or Claw Attack here.
- **Citizenship shops** (Henesys Raymond / Kerning Max, launch prices): see §3 and `../potions-npc-shops/citizenship.md`. Those Lessers are **tradable within the account only** since v2.0.0 [OFFICIAL] S:NX-48255 — they are not a player-to-player ceiling.

### Stars (shop buy, recharge, sell-back)

| Star | W.ATK | Stack | Shop buy | Recharge / star | NPC sell-back | Source of supply |
|---|---|---|---|---|---|---|
| Subi | +15 | 500 | **500** (most town grocers, Luma, 24 Hr Mobile Store) | **0.3** (150 to fill 500) | 250 | NPC + mob |
| Wolbi | +17 | 500 | **1,000** at **Max** (Kerning Civic Center), Helpful Stranger (grade 3) | **0.4** (200 to fill 500) | 500 | NPC (Max) + Fire Boar |
| Mokbi | +19 | 700 | not sold | 0.5 (350 / 700) | 1,000 | drop (Jr. Wraith) |
| Kumbi | +21 | 700 | not sold | 0.6 (420 / 700) | 1,500 | drop (Drake, Lupin; Lupin ref rate very low) |
| Tobi | +23 | 1,000 | not sold | 0.7 | 2,500 | drop (Dark Stone Golem) |
| Steely | +25 | 1,000 | not sold | 0.8 | 10,000 | drop (Red Drake, Tauromacis) |
| Ilbi | +27 | 800 | not sold | 0.9 | 20,000 | drop (Mushmom); also reported on Zombie Mushmom (votes mixed) |
| Hwabi | +29 | 800 | not sold | 1.0 | 25,000 | MeowDB source list empty / `mseaRef` — **unconfirmed in MSCW** |
| Wooden Top | +19 | 800 | not sold | 1.0 | 500 | drop (Dark Axe Stump, Stumpy) |
| Icicle | +21 | 800 | not sold | 1.0 | 500 | drop (Cold Eye) |

All star figures [COMMUNITY] S:MEOWDB-ASSASSIN, MeowDB item `unitPrice` / `price` / `slotMax`, accessed 2026-11-26. Recharge: “at an NPC that sells stars” [COMMUNITY] MS-Classic. **Whether a Subi-only grocer (Len, Luma, Valen) will recharge Wolbis is unconfirmed.** Only Max is confirmed to *sell* Wolbis. Empty stacks do not vanish; you recharge the same set [COMMUNITY] wiki Throwables, item text. Wolbi’s 1,000 shop price and Helpful Stranger rank: Max’s other rows are still partly COT2, but the 1,000 Wolbi price was confirmed 2026-10-29 [COMMUNITY] S:MEOWDB-SHOPS.

### Ores, ingots, gems, processed mats

Pattern in game data [COMMUNITY] MeowDB `price` + recipe fees:

- **Mineral ingot NPC sell = the refine fee** (Bronze/Iron 100, Mithril 200, Adamantium/Gold 300, Silver 400, Orihalcon 500). **Ore NPC sell = one-fifth of that** (20 / 20 / 40 / 60 / 60 / 80 / 100). Five ore sell for the same mesos as one ingot, so refining and then selling the ingot to an NPC **loses the fee**.
- **Gems are 1 ore → 1 gem.** For Garnet through Diamond, refined NPC sell equals the refine fee, and the ore sells for one-fifth of that, so refine-then-NPC-sell nets zero and underperforms selling the ore. **Black Crystal is the exception in the data:** ore sells for 500, fee is 1,200, refined sells for **2,500** → NPC path nets 1,300 vs 500 for the ore. That is a game-data pattern, not a market result. First-hand vendor check still open (same as other `npc_price` rows).
- Processed Leather / Cloth / Wood / Parchment NPC sell **10** (fees are 100–900) — not an NPC-refine sink that pays.
- Screw NPC sell **1**; hoof 28; Leather 10; Fragment of Magic 10; dyes **250** sell-back vs shop buy **1,000**.

### Potions, returns, elixir

| Item | NPC buy (shop) | NPC sell-back | Ratio | Notes |
|---|---|---|---|---|
| Red / Orange / White / Blue Potion | 50 / 150 / 350 / 220 | 5 / 15 / 35 / 22 | 10% | Every town grocer, launch |
| Warrior / Magic / Sniper / Dexterity / Speed Potion | 500 | 250 | 50% | Buffs; Warrior Potion shares one attack-buff slot with Drake's Blood and Cider [COMMUNITY] |
| Supreme Sniper / Supreme Dexterity | 600 | 300 | 50% | Citizenship shops |
| Sharpness / Destructive Potion | 750 | 375 | 50% | Helpful Stranger |
| Elixir | **3,000** at Grade 10 (Citizen of Honor, both towns) | 500 | — | Account-tradable only since v2.0.0 [OFFICIAL] S:NX-48255. Also a mob/quest drop. |
| Power Elixir / Mana Elixir | no shop on file | 2,500 / 1,000 | — | Quest (and similar) |
| Drake's Blood | not sold (Drake drop) | 300 | — | |
| Return Scroll – Nearest Town | 400 | 200 | 50% | |
| Return to town (Henesys, Kerning, Lith, Ellinia, Perion) | 500 | 250 | 50% | |
| Return to Sleepywood / Forgotten Hollow | 600 / 800 | 300 / 400 | 50% | |
| Return Scroll to My Home | 300 (Max, Visitor; COT2-tagged row, confirmed Oct 22) | 150 | 50% | |

Orange Potion is the fruit-Orange confusion resolved: the potion is 150 / +250 HP [COMMUNITY] S:MEOWDB-SHOPS.

Basic arrows appear in some shops at listed price **1** (unit; pack size not re-checked here). Woodcrafting also makes stacks of 500 at 0 fee.

---

## 3. Scroll creation and tier conversion

**No scroll-exchange NPC, no tier-conversion NPC, and no stamp-shop scroll craft was found** in the 43-shop dump, Nexon Cash Shop / stamp posts, or the scroll guides. Absence, not a first-hand “I talked to every NPC” check.

What *does* exist:

1. **Monster drops and quests** — Intermediate and Greater; some Chaos. Rates unpublished [COMMUNITY] S:MSC-SCROLLTIERS, S:TEAM-PROG. Stumpy quest (Lv 34) is cited in launch data for a guaranteed Gloves Crit. Rate Chaos [COMMUNITY] (same).
2. **El Moth and Tulcus** — Lesser only, prices in §2. A hard **player-to-player ceiling** exists only for those exact Lessers, at 30k / 60k / 20k / 40k, because the shops restock (no limit documented).
3. **Citizenship shop Lessers** — Topwear / Bottomwear DEF Lesser at Grade 5 (20,000); Earring Crit Dmg (Henesys) / Earring Evasion (Kerning) at Grade 3 (40,000); Overall STR/DEX (Henesys) or LUK/INT (Kerning) Lesser at Grade 7 (40,000); **Gloves Attack and Gloves Magic Attack Lesser at Grade 9 / char Lv 52, 40,000, both towns** [COMMUNITY] S:MEOWDB-CITIZEN. Since Nov 17 these are **tradable within the account only**, not to other players [OFFICIAL] S:NX-48255. Per-day purchase limits and whether shop copies use a distinct item id: **unknown**. Aramo (Lv 38) cannot buy the Gloves Attack Lesser yet. An account character at Lv 52+ with Grade 9 can move them to Aramo through storage.
4. **Arcforge** — crafts Lessers only (§1). A Scroll Crafting Catalyst *may* upgrade a craft to Inter / Greater / Chaos at an unpublished rate. That is the only “tier conversion” on file, and it is chance-based and unpublished, not a 1-for-1 exchange.
5. **Aurora Stamp Shop** — Season 1 until 2027-01-13 08:59 CET. Stamps are same-account, same-world only. Stock is fashion / palette / cleanser / event coupons, not Enchant scrolls [OFFICIAL] S:NX-45819, S:NX-48409.
6. There are **no** 30%/70% scrolls, White Scrolls, or Clean Slates in MSCW [COMMUNITY] S:MSC-SCROLLTIERS; Nexon’s guide lists none [OFFICIAL] S:NX-GUIDE-46102.

---

## 4. Tradeability

Full item-level rulings: `trading-restrictions.md`. Short version for money methods:

**Account-level locks** (on top of item flags):

- New-character trade lock is **3 days** (Nexon Discord notice Nov 11, “shortened from 7 days to 3 days”; launch text of “24 h after Lv 15” is superseded) [OFFICIAL via Discord mirror]. Whether the 3 days count from creation or from Lv 15 is still open. CONFLICT: Sixpath (updated Nov 19) still says 168 h — treated as stale. Not [VERIFIED] on a fresh alt.
- First NX purchase: **96-hour Cash-item trade restriction**, and since Nov 5 also blocks all Megaphones for every character on that account in that world [OFFICIAL] S:NX-47580.
- Debt System blocks Store Permits, Hired Merchants, trading, CS gifting, and dropping items [OFFICIAL] S:NX-47102.
- No Windia↔Zenith transfer was found. Netherlands MFC rewards are account-tradable only [OFFICIAL] S:NX-45819.

**Item flags:**

| Class | Ruling | Tag |
|---|---|---|
| Ordinary equips, stars, ores, pots, drop/quest scrolls (including Inter / Greater / Chaos not on the Citizenship list) | Freely tradeable; store-sellable | [COMMUNITY] MeowDB / wiki flags; Trade QA rulings 2026-11-26–27 |
| **Scrolled equips** | Remain tradeable. Scrolling is not documented to change the trade flag. Windia store **sales** of scrolled Steel Pows (+2 through +8, 0 slots) are in the collector DB — the items listed and sold after being scrolled | [VERIFIED: Windia store sales in `market.db`, 2026-11-05…27]; mechanics [OFFICIAL] S:NX-GUIDE-46102 (silent on locking) |
| Cash crate *rewards* (unequipped) | **TRADEABLE-UNTIL-EQUIPPED [COMMUNITY]**, not [VERIFIED]. Official: “traded to other players or exchanged for 1 Aurora Stamp … prior to being equipped” [OFFICIAL] S:NX-45819. MeowDB’s “Tradeable once” badge on these pages **omits** the “cannot be resold” sentence it uses on Hair Coupons, SP Reset, sealed crates, and the CS equip Dark Rider. A buy-and-relist test is still the missing check. **Leaving the crate’s Cash Shop rotation is not documented to change the flag** (the rule is “before equipped,” not “while the crate is on sale”). | |
| Sealed Mystery Fashion Crates | Trade-once; cannot be resold after one player-to-player trade; 25 h near-expiry block [COMMUNITY] | |
| Mystery Hair Coupon, SP Reset Scroll (Cash Shop copies) | Trade-once; Hair Coupon also has the 25 h rule [COMMUNITY] | |
| Essentials / pack copies (incl. Special Store Permit, pack AP/SP Reset, Beauty Essentials outfits) | Untradable [OFFICIAL] S:NX-45819, S:NX-47857 | |
| Citizenship shop Lessers and Elixir | Tradable within the account only [OFFICIAL] S:NX-48255 | |
| Stamp-shop coupons (Palette, Cleanser, Turkey, etc.) | Coupon tradable; resulting item untradable [OFFICIAL] | |
| Mystery Palette Exchange Coupon | Freely tradeable; the redeemed Palette is untradeable [OFFICIAL] + [COMMUNITY] | |
| Black Sack: Mano / Stumpy | Freely tradeable [COMMUNITY] MeowDB “Tradeable”; KPQ Companion’s Magic Box; returned in v2.1.0 at a lower chance, 5 min despawn [OFFICIAL] S:NX-49052 | |
| Aurora Stamps | Same account, same world only [OFFICIAL] | |

Regular / Pink Store Permits: Cash Shop NX items. MeowDB cash dump does not set `untradeable` on them; Special and Event permits are untradable [OFFICIAL]. Whether unused Regular/Pink permits are freely tradeable, trade-once, or account-bound was **not confirmed** on an item page this pass. **2026-11-29 update:** live MeowDB pages mark bought Regular (5140000, MeowDB 1540) and Pink (5140002, MeowDB 1542) permits **"Untradeable"** [COMMUNITY], which conflicts with SixPath. Working ruling: not resellable. Details in `free-market-and-stores.md` (Permit tradability CONFLICT).

---

## 5. Shop rules

| Permit | Slots | NX cost | Duration | Tradability |
|---|---|---|---|---|
| Regular Store Permit | **12** [OFFICIAL] | 1,500 NX; **100 NX once per world until the start of Dec 9 maintenance** [OFFICIAL] S:NX-47857 | 90 days | NX; see open question in §4 |
| Pink Store Permit | **18** [OFFICIAL] | 3,000 NX | 90 days | same |
| Special Store Permit | **24** [COMMUNITY] S:SIXPATH-FM, S:FULLBOOSTS-FM; Nexon does not state the count | Only in Monthly Essentials (9,900 NX, once/world, rebuy after 30 days) | 30 days | Untradable [OFFICIAL] |
| Event Regular Store Permit | 12 | Free, New Journey check-in days 4 & 12 (until Dec 17 00:59 CET) | 7 days | Untradable [OFFICIAL] S:NX-48255 |

CONFLICT: wiki client data still says Regular 16 / seasonal 24. **Nexon item text is 12 / 18.** Use 12/18. Fall permit was removed Nov 18.

- A store sells only while that character **stays logged in at it** [COMMUNITY] S:MSC-FM. It can be opened in fields or the FM; it **closes if you are attacked or killed**; not usable in towns [OFFICIAL] S:NX-45819, S:NX-47298.
- **Hired Merchants are not obtainable** as of 2026-11-27 (not in any Cash Shop post through Nov 25; NiaMeowDB “not currently sold”). Client items exist (FM only, sell offline, auto-removed after 24 h, collect at Fredrick, 12 items per item text) [COMMUNITY] S:WIKI-SHOP, S:FULLBOOSTS-FM. Nexon’s Debt System names them, so the server feature exists [OFFICIAL] S:NX-47102. No release date.
- **Second merchant / more than 24 slots.** One shop per character is the described use. Permits do not combine to 36 or 48 in any source found (UNVERIFIED). 24 is the highest slot count on file, and only on the Special permit. A second *simultaneous* shop would need a second character that stays logged in at it, plus a permit. Whether MSCW allows two characters of one account online at once was **not found** in official notes; classic Maple is one character per account at a time. A second *account* would face the 3-day trade lock and the 96 h Cash lock if it buys NX. Account storage is 50 slots, shared, 100 mesos to deposit [COMMUNITY] S:MSC-FM.
- **Fee:** 3% deducted from store sales, seller keeps ~97%, buyer pays the listed price [VERIFIED: Ryan’s Windia store window, 2026-11-26] (990,495 → 960,785). Rounding (per-sale floor?) is still a guess. No source says the fee differs by permit type.
- **Trade window:** 5% on mesos [VERIFIED: Ryan first-hand, 2026-11-26]. Which side pays, and rounding, still open.
- **FM:** 20 rooms [OFFICIAL] S:NX-46800 (wiki’s “11” is stale). Windia 40 channels, Zenith 10 [OFFICIAL]. Rooms per channel are assumed (mesos.watch coverage of rooms 1–20 is consistent with that, but this file does not call that API). No auction house; stalls are not indexed in-game [COMMUNITY]. Fredrick reclaims items when a contract expires. Max mesos a store can hold, and max list price, are unknown (`gaps.md`).
- Megaphones: channel / world / item; Lv 15+; English only [OFFICIAL]. The v2.0.0 Social tab hides some megaphone ads [OFFICIAL] S:NX-48255.

---

## 6. Other money methods (mechanics only)

Rough mesos/hr are given **only** where a source or our collector data supports a number, and are marked as estimates. No published MSCW mesos/hr table is in this KB. MeowDB’s grind guide refers to a separate “Best Money Making Grind Maps” page that was **not cached** this pass; that page was not fetched (MeowDB rate-limited us earlier today).

### Field bosses and sacks

Seven field bosses, one spawn each, **per channel** (Windia 40, Zenith 10). Six have a 60-min map timer with reported real respawns of 60–120 min; Jr. Balrog is 3 h [COMMUNITY] S:MEOWDB-BOSSES. Respawn is “more randomized” [OFFICIAL wording via ms-classic].

At Aramo’s range: **Stumpy** (Lv 35) and **Mushmom** (Lv 40) are in reach; Shade is 48. Mano is Lv 20 (easy, fame-scam hotspot — `community/bugs-exploits-scams.md`). Jr. Balrog (80) and Rotten Mushmom (60) are well above him. **Zakum / first raid boss is not live**; Ossyria is not open; a raid boss is on a 2027 community roadmap with no date [COMMUNITY] S:MSCLASSICCOM-ROADMAP. A Zakum Helmet row exists in item data (`items/gear-any-class.md`) — presence in data is not a live drop.

Every listed boss has vote-reports of all four **Crafting Catalysts**, plus Intermediate (and some Greater/Chaos) scrolls and a few equips. Rates unpublished; votes are not rates (`bosses/boss-drops.md`). Mushmom: Ilbi stars and Gloves Attack Intermediate / Chaos are among the more-voted drops. Stumpy: earring Intermediate scrolls and Gloves Magic Attack / Crit Rate Chaos; Wooden Top.

**Black Sack: Mano / Stumpy** are freely tradeable use items from the Companion’s Magic Box (KPQ / First Time Together), returned at a lower chance in v2.1.0, 5 min despawn [OFFICIAL] S:NX-49052. Collector snapshot (§Snapshot): Windia 24 h median sale **150,000** (Mano, n=113) and **124,999** (Stumpy, n=132) as of 2026-11-27 23:42 CET. That is a sale price, not mesos/hr: spawn time, contest, and sack drop chance from the box are not measured here.

### Drops while training (Lv ~38–50 band)

Notable freely tradeable drops, rates unpublished unless noted [COMMUNITY] `maps-mobs-drops/notable-drops.md`:

- Stars: Wolbi (Fire Boar), Mokbi (Jr. Wraith), Kumbi (Drake; Lupin also, ref ~0.005% and MeowDB “unconfirmed”), Wooden Top, Icicle, Tobi / Steely at higher maps.
- Materials: Leather / fur (boars), Dragon Skin and Drake's Blood (Drakes; Dragon Skin is in 23 recipes), FH ores (Lorang: Garnet + Orihalcon; Glowshroom: Silver + Emerald; Raffle: Adamantium + Orihalcon + Amethyst).
- Equips / scrolls: Steel Slain (Lv 50 claw, Stone Golem; drop-only — Weaponcrafting 10 is not live); Blood Avarice (Raffle — CONFLICT vs one source that said Steel Avarice; lean Blood); FH scrolls and hats (Rafflesia earring LUK, Aqumander Blue Pilfer, etc.); Squishy Shoes (King Slime / KPQ).

### Quests with sellable or merch-relevant rewards

- **Mr. Wetbottom’s Secret Book** (Lv 32, Sleepywood): 49,140 EXP, 8,593 mesos, 40 Blue Potions, Blue/Red Sauna Robe (Lv 30, 10 slots) [COMMUNITY, multi-source, 2026-11-27]. Robe NPC sell 5,400. Needs Lupin / Curse Eye / Pig's Head / a Diamond.
- **KPQ Proof of Companionship** (one-time): 1,870 EXP, 687 mesos, 1 fame, a random Intermediate Earring stat scroll [COMMUNITY] S:MEOWDB-KPQ. King Slime can drop Squishy Shoes (heavily traded on metacw).
- **Caretaker’s Ledger** (Lv 28): 24,540 EXP, 5,352 mesos, Elixir ×10, Mana Elixir ×10, Faded Maple Leaf Earrings [COMMUNITY] S:MEOWDB-CARETAKER.
- **Shumi jump quests** (Lv 35): mesos 1,111 / 1,111 / 10,000 plus potions and return scrolls [COMMUNITY] S:MEOWDB-JQ.
- **John’s Deep Forest of Patience** (Lv 65 — above Aramo): run 2 can give a job glove (Steel Pow for Thief); run 3 Pink-Flowered Earrings [COMMUNITY] S:MEOWDB-JQ.
- Forgotten Hollow quest chain (Lv 39+): 34 quests, 402,899 EXP / 48,049 mesos total [COMMUNITY] S:MEOWDB-FH, sums computed. Reward items’ trade status was not re-audited this pass.
- Nov 17 Perion / Sleepywood / Ant Tunnel quests: rewards unknown / to verify [OFFICIAL] S:NX-48255 names only.

### Party quests

- **KPQ:** 4 players, Lv 21+, no cap, 30 min, Windia ch 3–12. Bonus room (1st Accompaniment <Bonus>) logged **50–57K EXP/hr** at Lv 33; a fast party ~10 runs/h [COMMUNITY] S:MEOWDB-GRIND. That is EXP/hr, not mesos/hr. Meso income is King Slime drops (Squishy Shoes), stage loot, and the one-time Intermediate scroll, plus any paid carry — **Windia carry/leech rates are unknown**.
- **Moon Bunny PQ** (event): 3 players, Lv 11+, **3 clears/day shared by all characters in the world**; ends **2026-12-10 00:59 CET** [COMMUNITY] S:MEOWDB-MBPQ; announced [OFFICIAL] S:NX-48255. Rewards are event hats/foods (many world-tradable until a stated expiry), not a general meso method.
- **Ludibrium PQ, Orbis PQ:** not in the game (Victoria Island + Forgotten Hollow only) [COMMUNITY] `party-quests/README.md`. **Forgotten Hollow PQ** is on a community Fest-panel roadmap for Dec 9 CET; dates can move; not a Nexon dated post [COMMUNITY] S:MSCLASSICCOM-ROADMAP.

### Star recharge as a margin (mechanics + snapshot)

Recharge cost is a few hundred mesos per stack (§2). NPC sell-back is also low (250–20,000). Player-store prices for drop-only stars sit far above both (see §Snapshot): e.g. 24 h Windia median sales ~250k Mokbi, ~800k Kumbi, ~4.0M Tobi, ~19M Steely, ~262k Wooden Top, ~1.10M Icicle (stack as listed; n and ranges in the snapshot). A recharged empty stack is the same item (stacks do not vanish). Whether a given shop will recharge a star it does not *sell* is confirmed only in the general “NPC that sells stars” wording, and is **open for Wolbi at Subi grocers**. This file does not compute a net margin or recommend buying empties.

Subi (shop 500 / recharge 150) and Wolbi (shop 1,000 / recharge 200) have an NPC restock. Wolbi typ7 in an older 11-25 summary was 1,499 with a cheapest of 1,100; there were **no Wolbi or Subi rows in the last-24h sales pull** used below (those items may be thinly collected). Treat any Wolbi “above shop price” figure as stale until Flip Scout refreshes it.

### Potion and ore refining (mechanics + snapshot)

- **HP/MP potions** trade *below* the NPC shop price in the 24 h sales pull (Orange med 139 vs shop 150; Red 37 vs 50; White 310 vs 350; Blue 209 vs 220; n in the thousands). NPC *buy* is therefore a practical ceiling for those four; NPC *sell-back* (10%) is the floor. Buying from an NPC and relisting is not supported by these medians (and a 3% store fee would apply). Elixir typ7 799 (summary as of 11-25) vs sell-back 500 vs Citizenship buy 3,000 account-only.
- **Refine-to-NPC** is a loss for minerals and for gems other than Black Crystal (§2). **Refine-to-player-store** depends on ore vs ingot market prices (snapshot: several of those summaries are from 11-25/11-26 and have no 24 h sales in this pull). Example of the *kind* of comparison, not a call: 11-26 typ Iron Ore 299 × 5 + fee 100 = 1,595 vs Iron Ingot typ 1,500; Black Crystal Ore typ 3,333 + fee 1,200 = 4,533 vs crystal typ 4,995. Those typings are 30+ hours old.
- Hoof → 3 Screws (0 fee): 24 h med hoof 49 × 10 = 490 vs 3 × Screw med 168 = 504, before time and the 3% fee — a wash in this snapshot, and a leveling recipe more than a meso method.
- Processed Leather median_unit 700 vs Leather typ 100 × 5 + fee 100 = 600 (Leather typ from 11-25; no 24 h pull).

### Citizenship shop scrolls (account-only)

Gloves Attack Lesser at 40,000, Grade 9, char Lv 52, both towns, account-tradable only [OFFICIAL] S:NX-48255 + [COMMUNITY] S:MEOWDB-CITIZEN. `scrolls/glove-scrolling-ev.md` models what those copies do on a Steel Pow **if** an account character can buy them; Aramo cannot. This is a within-account supply path, not an FM flip.

### Leeching / paid carry

MSCW party EXP: 80% split by level, 20% by damage, then +10/20/30% for 2/3/4+ members, +5% more per extra member who damaged that mob (max +55% at 6). A member must act (attack, take damage, or use a skill) in the last 10 s [COMMUNITY] S:MEOWDB-GRIND, S:MEOWDB-GLOSSARY. A same-level 2-person leech who deals 0 damage still gets 44% of the mob’s EXP after the 2-person bonus. Community calls classic AFK leech “mostly patched out” [COMMUNITY] S:REDDIT-NEWLEECH. **Paid-leech / carry rates on Windia: unknown** (`gaps.md`).

### Mesos/hr

No first-hand or published mesos/hr figure is in the KB to quote. EXP/hr logs exist for training maps (e.g. KPQ bonus 50–57K EXP/hr; Camp 3 / Remains <Tomb> IV 138–195K EXP/hr at Lv 70) [COMMUNITY] S:MEOWDB-GRIND — those are experience, not mesos. Drop mesos plus loot value would have to be measured against current Windia prices and crowding (crowding on Windia is itself an open gap).

---

## Snapshot — Windia collector prices (context only)

Read-only from `/workspace/maple/data/market.db`. Collector `last_prices_at` **2026-11-27 23:31:32 CET**; sales/listings query **2026-11-27 23:44 CET**; feed heartbeat 23:41:42 CET. World = Windia. “24 h” / “7 d” sales are unit-price medians from the `sales` table with `sold_at` in those windows. `typ7` is the latest 7-day `price_summaries.typical` (some rows were last built 11-25 or 11-26 — the as-of time is given). Cheapest listings can be outliers (bad rolls, bait); prefer medians. **Not a recommendation.**

| Item | 24 h sales median (n) | 7 d sales median (n) | typ7 (as-of) |
|---|---|---|---|
| Mokbi Throwing Stars | 250,000 (308) | 240,000 (824) | 209,999 (11-27 23:31) |
| Kumbi Throwing Stars | 799,999 (308) | 777,777 (1,321) | 728,888 (11-27 23:31) |
| Tobi Throwing Stars | 4,000,000 (73) | 3,850,000 (421) | 3,799,999 (11-27 23:31) |
| Steely Throwing Knives | 19,000,000 (3) | 18,888,888 (20) | 14,999,999 (11-27 23:31) |
| Wooden Top | 262,222 (252) | 250,000 (617) | 220,000 (11-27 23:31) |
| Icicle | 1,100,000 (150) | 920,000 (1,013) | 918,888 (11-27 23:31) |
| Subi / Wolbi / Ilbi / Hwabi | no rows in this 24 h pull | Wolbi typ7 1,499 @11-25 (stale); others missing or uncollected | — |
| Orange / Red / White / Blue Potion | 139 (3,706) / 37 (1,203) / 310 (2,917) / 209 (2,055) | similar | Orange typ7 139 @11-25 |
| Elixir | no 24 h rows | typ7 799 @11-25 (sales 6,781) | |
| Screw | 168 (1,321) | 169 (2,139) | 172 @11-26 |
| Iron Hog's Metal Hoof | 49 (688) | 50 (1,181) | 51 @11-26 |
| Black Sack: Mano | 150,000 (113) | 144,999 (879) | 145,000 (11-27 23:31) |
| Black Sack: Stumpy | 124,999 (132) | 122,222 (924) | 122,999 (11-27 23:31) |
| Claw Attack Lesser / Inter / Greater | 63,999 (68) / 638,999 (335) / 65,000 (789) | 64,000 / 500,000 / 59,000 | Inter/Greater typ7 at 11-27 23:31; Lesser typ7 64,000 @11-25. El Moth Lesser is 60,000. |
| Gloves Attack Lesser / Inter / Greater | 635,000 (148) / 1,722,000 (520) / 599,999 (434) | 625,000 / 1,499,999 / 449,999 | Inter/Greater typ7 11-27 23:31 |
| Gloves Crit. Rate Lesser | 55,000 (112) | 57,000 (694) | 57,000 @11-25 |
| Steel Avarice (all rolls; wide spread) | 39,999 (390; p25 29,999 / p75 294,999) | 43,999 (961) | 45,555 (11-27 23:31) |
| Silver Guardian | 29,999 (122) | 30,000 (944) | 33,000 @11-26 |
| Steel Slain (wide spread; rolls/slots) | 1,733,333 (230; p25 679,999 / p75 2,388,888) | 1,899,999 (742) | 1,960,000 (11-27 23:31) |

Ores, ingots, gems, catalysts, processed mats: few or no 24 h sales in this pull. Last typ7 / `items.median_unit` (many @11-25 or 11-26): Iron Ore typ 299, Iron Ingot typ 1,500, Silver Ingot typ 888, Black Crystal Ore typ 3,333, Black Crystal typ 4,995, Leather typ 100, Fragment of Magic typ 190, Processed Leather median_unit 700, catalysts median_unit ~25k–73k (thin, stale). Flip Scout should refresh these before any margin math.

---

## Open questions

1. Live Weaponcrafting EXP table (MeowDB 1,602/2,214 vs wiki 875/1,187); hoof-Screw EXP at craft 7/8; overflow carry; base fail chance without a catalyst; fresh-craft trade lock.
2. Scroll Crafting Catalyst upgrade odds; Weapon/Armor catalyst swing odds.
3. Can Len / Luma / Valen recharge Wolbi (and other stars they do not sell)?
4. Citizenship shop daily limits, and whether shop Lessers are a distinct item id.
5. Regular / Pink Store Permit tradability; Special permit slot count (24 is community-only); whether two characters of one account can be online; store meso/price caps; which side pays the 5% trade-window fee.
6. Cash-equip relist test (unequipped crate copy bought from a store).
7. Windia paid-leech / carry rates; crowding; mesos/hr on training maps; MeowDB “Best Money Making Grind Maps” page (not cached).
8. Hwabi existence in MSCW; Ilbi/Hwabi collector coverage; boss housing tradability; FH PQ details if/when it goes live; Nov 17 quest rewards.
9. Aramo’s ranks in Smithing, Arcforge, Leatherworking, and Citizenship (Grade 6 is reachable at 38; Gloves Attack Lesser is not).
