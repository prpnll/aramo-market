# Gaps — missing / unverified (running list, grouped by topic)

Format: `- [ ] <gap> — why it matters — who cares — next step`. Tick and move to changelog when resolved. Last updated 2026-12-09 18:45 CET (study sprint round 4 pre-patch; round 3 18:20; earlier: study sprint round 2; round 1 17:25; earlier: 2026-12-06 10:05 CET weekly deep sweep).

## Cash shop
- [ ] Per-item rates for **past** rotations (Founder's, Rot 1, Halloween, Rot 2, older Mystery Styles) — Nexon reuses the rates page — Historian — search web archives (archive.org snapshots of general-post/46331), community wikis.
- [ ] **Archive current Rot 3 + BF rates before Dec 2** — done in `_raw/nexon/gp_46331.txt`, `gp_48411.txt` (2026-11-26). Re-snapshot if Nexon edits.
- [x] What replaces Rot 3 / BF crate after Dec 2 08:59 CET — CLOSED 2026-12-02: new 50-item Mystery Fashion Crate Dec 2 09:00 → Dec 16 08:59 CET, rates on gp 46331 [OFFICIAL] S:NX-48936, S:NX-GP46331. See cash-shop/current-rotation.md.
- [x] Mystery Hair coupon tradability — RESOLVED v0.2, re-confirmed 2026-11-26 18:28 CET on the actual item page (5150000, MeowDB 1511, not a generic "Style" coupon): "Tradeable once. One bought from another player cannot be resold. Cannot be traded when it expires in under 25 hours." [COMMUNITY] S:MEOWDB-COUPON. Same explicit sentence on SP Reset Scroll (5051001, MeowDB 1534) [COMMUNITY] S:MEOWDB-SPRESET. Still worth an in-game tooltip check → [VERIFIED]. Mystery Face and other 14-day style coupons are expected to match but were not re-checked item-by-item this pass.
- [x] Mystery Palette Exchange Coupon (2430045, **live alert 5993**) is **not** trade-once — re-confirmed 2026-11-27 10:03 CET and again in the 2026-11-28 00:03 widen add-on. Official "Coupon is tradable, resulting item cannot be traded"; MeowDB 2875 badge is "Tradeable" (not "Tradeable once"), "Cannot be dropped." Rule 2 does **not** exclude it (the coupon does not lock after a trade). Alert 5993 is keyed to 2430045 and cannot match the redeemed Mystery Palette (5782002, MeowDB 3186, **Untradeable**). 2430045 is not in Beauty Essentials (stamp shop only). [OFFICIAL] S:NX-45819; [COMMUNITY] S:MEOWDB-PALETTE, S:MEOWDB-MYSTERY-PALETTE. Open: whether the 25 h near-expiry block also applies to this 14-day coupon.
- [~] **MFC cash-equip tradability after a player-to-player sale.** Working ruling as of 2026-11-27 10:07 CET (page-checked again 2026-11-28 00:05–00:06 CET for Slime Slippers 1077029 and Prisoner Top 1047023: same badge-without-resale-sentence pattern) for crate copies of Angel Halo, Bunny Slippers, Dark Suit, Blue Pajama Hat, and other ended-crate NX in the widen proposal: **TRADEABLE-UNTIL-EQUIPPED [COMMUNITY]** (official "prior to being equipped"; MeowDB badge "Tradeable once" still omits the "cannot be resold" sentence it uses on Hair Coupon, SP Reset, sealed crates, *and* the Cash Shop equip Dark Rider; launch-week Reddit says crate fashion can be resold until equipped). Not [VERIFIED]. A wrong TRADE-ONCE ruling would still delete a valid flip alert, so do not delete. Next step: buy one unequipped crate copy (Angel Halo or Dark Suit) from a player store and try to list or trade it again → [VERIFIED], or downgrade to TRADE-ONCE if it locks. Pack copies of Bunny Slippers / Blue Pajama Hat stay untradable [OFFICIAL]. See market-mechanics/trading-restrictions.md.
- [ ] 25 h "no trade near expiry" rule: documented by MeowDB for Mystery Hair Coupon and sealed MFCs; not written on the Palette Exchange Coupon page. Confirm in-game for Palette and other 14-day coupons.
- [ ] Special Store Permit item count (24 per community; not in Nexon text).

## Market mechanics
- [x] **3% store fee** — RESOLVED 2026-11-26 [VERIFIED: first-hand store data] (990,495 → 960,785; 2.9995%). See market-mechanics/free-market-and-stores.md.
- [~] Fee rounding method (per-sale floor? guess from 4.85-meso shortfall; Reddit tool example 570 → 553 (fee 17 vs exact 17.1) also fits a per-sale floor of the fee) — Flip Scout margin math — single-sale screenshots. **Round 3 (2026-12-09 18:20 CET): store-fee rounding = per-sale FLOOR, best evidence is one receipt (22,222 → fee 666), https://mesoindex.com/learn/guides/selling [COMMUNITY]; marked [~]. Trade-fee rounding: no source.**
- [x] **Trade-window meso fee: 5%** — RESOLVED 2026-11-26 [VERIFIED: Ryan first-hand, 2026-11-26]. Still open: which side pays, and rounding.
- [ ] Max mesos a store can hold / max price per listing — unknown.
- [ ] Whether FM rooms are per-channel (assumed) and exact room count per Zenith channel.
- [ ] Hired Merchant release plans — none announced.
- [ ] Store fee differences by permit type (assumed same).
- [ ] Cross-world trading (Windia↔Zenith) — no source.
- [ ] RMT ban shared with regular GMS — community claim only.
- [~] Regular / Pink Store Permit tradability. **2026-11-29: CONFLICT, working ruling NOT resellable.** Live MeowDB pages: 1540 (5140000, the Regular on sale) and 1542 (Pink 5140002) both say "Untradeable"; 5679 (5140006, an unsold Regular) says "Tradeable once". SixPath says the game files make them tradable. Next step: in-game Trade/Store test on a bought permit → [VERIFIED]. See free-market-and-stores.md. (Old note: Cash Shop NX; MeowDB dump does not set untradeable; Special/Event are untradable [OFFICIAL]). S:SIXPATH-FM (upd 2026-11-19) says game files mark bought permits tradable and giftable from Lv. 12, “not tested in Classic World.” Still needs an item-page or in-game check.
- [ ] Whether two characters of one account can be logged in at once (needed for a second simultaneous shop; Hired Merchants still unsold). Official note not found.
- [ ] Max mesos a store can hold / max price per listing — still open (also listed above).
- [ ] Which side pays the 5% trade-window meso fee, and rounding — still open. **Round 3 (18:20 CET): still open. No source states it; the flat 5% (no tiers) is confirmed by Ryan + https://metaroad.gg/maplestory-classic/news/maplestory-classic-world-everything-we-know-so-far. Two search-summary claims "receiver pays" were not backed by their pages and were discarded. Cheapest fix: record sent vs received on the next trade-window sale.**
- [ ] Can a Subi-only grocer (Len, Luma, Valen) recharge Wolbi or other stars it does not sell? — still open (`training/aramo-38-40-and-acc.md`).
- [ ] Citizenship shop per-day purchase limits; whether shop Lessers use a distinct item id — still open.
- [ ] Published or first-hand **mesos/hr** on Windia training maps. MeowDB’s “Best Money Making Grind Maps” page was not cached and was not fetched this pass (MeowDB rate-limited earlier on 2026-11-27).
- [ ] Windia paid-leech / carry rates — still open.
- [~] Hwabi Throwing Stars: MeowDB source list empty / mseaRef — confirm they exist in MSCW. **Round 3: item exists in the game data (29 W.ATK, stack 800, https://maplelandhub.com/classic/en/guides/classic-throwing-stars); no Classic-confirmed source. Item exists = closed; source = open.**
- [ ] Tradability of boss-drop housing items (Mano Statue, Stumpy Figure, etc.) — still open.
- [ ] Scroll Crafting Catalyst upgrade odds (Lesser → Inter/Greater/Chaos) — still unpublished.

- [ ] Whether the 96-hour first-NX Cash lock blocks **using** a newly bought Store Permit (opening a shop), or only gifting/selling the Cash item. Official text names gift/sell and megaphones only. — second-account shop plan — in-game test after a first NX buy.
- [ ] Official rule, if any, on two official MSCW clients on one PC, or two machines on one household IP. Not in the Nexon America ToS or MSCW news posts as of 2026-11-28. Community comments are not a ruling.
- [ ] How (or whether) Nexon treats meso/item transfers between two accounts held by the same person. Unstated. Debt System names RMT and “unfair trading” / illegitimately obtained mesos, without defining a same-person transfer.
- [ ] Store Permit shop uptime edge cases: any hidden duration (one unverified ~20 h self-close report in S:SIXPATH-FM); whether a channel change closes the shop; any AFK/idle kick timer (no official timer found; Reddit reports disagree).
- [x] Phone / 2FA as a requirement to trade or open a shop in MSCW — no official MSCW requirement found as of 2026-11-28 (optional Nexon-account 2FA exists as general Support). Negative finding, not a first-hand check of every Support article.

## Classes
- [x] Only Thief/Assassin covered — STALE, closed 2026-11-29: classes/ already has thief-bandit.md, warrior.md, magician.md, bowman.md (v0.5, 2026-11-27).
- [x] Assassin skill numbers/SP order re-checked v0.2 (MeowDB, MS-Classic, MesoLens, games.gg, mapleclassic.guide).
- [x] SP order and AP rule — RESOLVED by consensus v0.2 (Mastery → CT → Haste; DEX = next claw's level). Metaroad Haste-first is a minority variant.
- [~] 1st-job DEX gate: Nexon says level only; ≥6 community sources + Reddit closed-test players say no gate; no [VERIFIED] team test (see `classes/job-advancement.md`). Closes if anyone advances a low-stat Beginner and reports it.
- [x] Claw stat requirements Lv 40–70 — RESOLVED 2026-11-29 (items/gear-thief.md "Claw availability"): reqs confirmed on live MeowDB pages. Only the Lv 40 Avarice family is obtainable today (craft). Slain needs Weaponcrafting Lv 10 (cap 9). Gigantic/Scarab have only reference drops, "not seen in Classic yet". [COMMUNITY]

## Training
- [~] Player-logged EXP/hr ranges now in maps-mobs-drops/training-by-level.md (MeowDB Grind Tracker). Still missing: Assassin-specific logs. (only MeowDB spawn models: Line 2 ~161k, Forbidden Entrance ~121.5k). Fetch MeowDB "best grind maps" guide (zh-cn summary quoted 81–114k Lv 50 / 96–142k Lv 51 on Line 2 — unverified) and its EN version; Reddit/YouTube EXP/hr posts.
- [ ] Forgotten Hollow ACC requirements per mob.
- [ ] Lv 60–100 spots post-v2.1.0.

## Scrolls
- [ ] No Nexon-published scroll table — rates are data-mined consensus.
- [~] "100% Enhancement Scroll" (Oct 15 patch) — 2026-11-29: official wording confirmed (S:NX-46523 raw copy saved). No item has that name; FullBoosts reads it as 100% Lesser scrolls [COMMUNITY]. Open: what the "Lucky Day effect" is.
- [ ] Scroll Crafting Catalyst upgrade odds — unpublished.
- [x] NPC Lesser scroll prices: 30k/60k at launch (El Moth); 25k/50k was COT2 Orbis.
- [ ] Scroll drop tables & rates.

## Items
- [ ] CONFLICT: roll variance (team formula ±min(ceil(10%),5) vs mesos.guide −4/+5 W.ATK). Need observed claw/glove rolls.
- [~] Full equips-by-slot-and-level tables for all classes; Lv 50–70 thief gear — thief weapons/armor 10–70 are in gear-thief.md. 2026-11-29: Lv 50–70 claw *availability* done. Open: availability of the Lv 50–70 dagger and armor.
- [ ] Equip requirement verification for thief gear (via NiaDB pages directly).

## Events / patches
- [ ] Dec 9 update content is Fest-stage only; await Nexon patch notes (~Dec 8).
- [ ] Bodies of 46523, 46321, 47370, 48256 not re-fetched (summaries via News Analyst).
- [ ] "Up and Up" GM event details.

## Sources not yet mined (v0.1)
- [ ] r/MapleStoryClassic, r/MSClassicWorld (search beyond one thread), metacw.com, maplestory-classic.com guides, YouTube descriptions, MeowDB guides beyond glossary/maps, MesoLens, MrShaco, GMS Hub.

## Planned folders (empty)
- [ ] maps-mobs-drops · quests · party-quests · bosses · potions-npc-shops · crafting · pets · economy · community — see each README.

## Added v0.2 (2026-11-26)
- [~] Trade lock: **3 days after Lv. 15** per Nexon's Nov 11 Discord notice (wording: “new characters”); no later change on nexon.com as of the 2026-11-28 00:02 CET CMS check (newest post still S:NX-49052). Sixpath's 168 h (updated Nov 19) is stale. Remaining: a [VERIFIED] fresh-alt test; whether a new character on an already-unlocked account is locked again; whether the Nov 6 “reviewed every 24 hours / may lift early” rule still applies to the 3-day lock (not restated on Nov 11). See `market-mechanics/second-account-shop.md`.
- [x] (RESOLVED 2026-11-26, 5% [VERIFIED: Ryan first-hand, 2026-11-26]) Trade-window fee: community said a **flat 5%** (test-era notes, RMT sites); not official, not live-verified. Test: send exactly 100,000 between two accounts.
- [ ] Reddit: a full top/hot sweep of r/MSClassicWorld (last 2 months) was not possible; listings are blocked from the box, so only threads found via search were read. Also check whether r/MapleStoryClassic exists and has a separate community.
- [x] Orange Potion: RESOLVED. Orange Potion = 150 mesos / +250 HP everywhere; "Orange 50 / 50 MP" is the fruit Orange.
- [ ] Forgotten Hollow full drop list (108+, loads dynamically on MeowDB). Rotten Mushmom drops beyond the Cap (Crafting Catalysts unconfirmed).
- [x] Boss stats/respawns/locations for 7 field bosses (v0.4, bosses/README.md); Faust location/drops still unknown; real respawn (60–120 min reported) and drop rates unknown; drop lists are vote-ranked, no rates (bosses/boss-drops.md).
- [~] Lv 71–100 training: outlook written (`maps-mobs-drops/lv71-100-outlook.md`); live content for Lv 71–100 doesn't exist yet; which Lv 71+ mobs spawn on live maps: unknown / to verify.
- [ ] Spearman: is Hyper Body absent from 2nd job in MSCW? (it is not in MeowDB's target table).
- [ ] Page: the elemental charges question (3rd job in old GMS; confirm none in 2nd).
- [x] Hermit section in the MeowDB assassin guide: future-facing — RESOLVED 2026-11-27: 3rd job not live; MeowDB itself says El Nath/3rd job not in game, test server early 2027 (`classes/job-advancement.md` §6).
- [ ] Exploit-period price distortion windows for the Historian: dupe (Aug 9–10, test phase?), Steal (Oct 6–10). Confirm whether the Aug events were pre-launch (COT2) or live.
- [ ] Chunk 1 not done: (e) equips by slot/level for merch items + full scroll list with rates; (f) pets, full NPC shop inventories, citizenship shops, crafting recipe tables.

## Added v0.3 (2026-11-26)
- [ ] Nexon MSCW Maple Guides (46102 scrolls, 46103 character stats, likely more: trade, pets, FM). JS-rendered; read with the browser to get [OFFICIAL] rule text. Could also settle the trade fee.
- [~] Citizenship "(Alt)" scroll IDs: MeowDB items API (saved 2026-11-26) has a distinct `(Alt)` id for all ten Citizenship Lessers listed in Nexon 48255 (2040324 Earring Crit. Damage, 2040325 Earring Evasion, 2040412 Topwear DEF, 2040520–2040523 Overall STR/DEX/INT/LUK, 2040612 Bottomwear DEF, 2040816 Gloves Attack, 2040817 Gloves Magic Attack), empty sources. Non-Alt ids can have npc/mob sources. Likely mapping: Alt = account-only shop copy, non-Alt = FM/drop. **Not [VERIFIED] in-game** (tooltip / Citizenship shop). The widen proposal flags four non-Alt ids in the universe and excludes the Alt ids. See `market-mechanics/widen-tradeability-2026-11-28.md`. Settling test: open the Citizenship shop and compare both ids’ tooltips.
- [ ] Scroll Crafting Catalyst upgrade odds, and Weapon/Armor catalyst bonus-stat odds: unpublished.
- [ ] Pet hunger tick interval in MSCW; pet level table not checked in MSCW.
- [ ] Equip roll formula CONFLICT (team ±10% cap 5 vs mesos.guide −4/+5) still open; collect first-hand rolls on Steel Slain / Dark Pilfer. UPDATE 2026-12-09 17:25 CET: no published formula exists; NiaDB says the spread is crowdsourced (https://www.reddit.com/r/MSClassicWorld/comments/1vfw1up/help_the_community_crowdsource_mob_drops_and/). Best public envelope is mesos.guide's −4/+5 W.ATK, ±3 DEF, 0/±1 small stats; our 443 Steel Avarice sales fit inside both models. Keep as an observed-range envelope, not a formula.
- [ ] Equips not yet covered: Lv 10–30 starter merch, warrior/archer armor sets, shields, more earrings/capes; full per-slot level tables.
- [ ] MeowDB Citizenship: Max's shop and storage fee are still COT2 values.
- [ ] Drop rates: none published; MeowDB drops are community votes.

## Added in v0.4 (chunk 3, accessed 2026-11-26)
- [x] Nexon guides 46102/46103/46485/46649/46101 integrated as [OFFICIAL] (sources.md). Official list has **no trade, Free Market, store, fee, pet or Crafting guides**.
- [x] **Direct-trade fee: RESOLVED 2026-11-26, 5% [VERIFIED: Ryan first-hand, 2026-11-26].** Nexon publishes no official trade or store fee. The store 3% is [VERIFIED: first-hand store data, 2026-11-26]. The direct-trade fee stays **[COMMUNITY] 5% and unverified** until a first-hand test: trade a known meso amount with an alt and check Received (record both numbers).
- [ ] Official guide groups "Dagger/Claw" scroll category; item data has separate Claw and Dagger families. Does a Dagger scroll work on a Claw? Test with the in-game tooltip: unknown / to verify.
- [ ] "Some Chaos scrolls destroy on failure" (official, vague) vs MeowDB 50% on all 52 Chaos: confirm per family; exact fail/boom rate first-hand: unknown / to verify.
- [ ] Equip roll formula still CONFLICT (team avg±min(ceil10%,5) vs mesos.guide); gear tables use the team formula.
- [ ] Exact SP/AP level boundaries (Lv 10 and 30 level-ups, job +1/+extra AP): unknown / to verify.
- [ ] Faust location/drops; Setup (housing) drop tradability; boss respawn real window.
- [ ] Gear tables list no drop monsters (use `maps-mobs-drops/notable-drops.md` or MeowDB item pages).

## Added 2026-11-26 (Weaponcrafting Lv 7→9 brief) — see `crafting/weaponcrafting-leveling.md`
- [ ] Live crafting EXP table: MeowDB 1,602/2,214 vs wiki 875/1,187. Test: one Lv 7 craft moves the bar 8.74% (MeowDB) or 16.0% (wiki).
- [ ] Char-level gate: reaching craft Lv N needs char 5N (Henesys.gg) or crafting at Lv N does (wiki)? What happens at char 38 with the Lv 7 bar at 100%?
- [ ] Do lower-level recipes, and the Lv 5 hoof Screw (15 EXP, 0 fee), pay full EXP at craft Lv 7/8? Test: bar moves 0.94% per hoof craft at Lv 7.
- [ ] Base craft failure chance (none documented); do failed crafts give EXP; catalyst +10% fail is from one site (GMS Hub).
- [ ] Does EXP overflow carry across a level-up? Is the Kit's +10% applied per craft and to Screw crafts? Which helper quest is this week's?
- [ ] Iron Hog's Metal Hoof drop rate in MSCW (40% is OSMLib reference data); can Aramo kill Iron Hog (P.DEF 500)?
- [ ] Trade lock on fresh crafts; no disassembly/refund mechanic found anywhere (confirm in game).
- [ ] Reddit (Oct 30) says an update "reduced exp req tremendously": no Nexon patch note found.
- [OPEN 2026-11-26] Is 'Attack Power' on Warrior Potion/Drake's Blood W.ATK (metacw/wiki) or a weaker stat (MeowDB note)? Is same-slot overwrite verified in-game? Do Warrior Pills/Elixirs exist in MSCW?

## Updated 2026-11-26 17:45 (Weaponcrafting follow-up)
Resolved enough to use, still not first-hand:
- [~] NPC sell: Screw = 1 meso; Zamadar 7,500; Gephart 9,500; Silver Guardian 9,500; Dark Guardian 10,000; Steel Avarice 11,500. Game-data `npc_price`, and upgrade fees differ, so this is not a fee/sell mix-up. Still worth one in-game vendor check.
- [~] Lorang / FH material drops (lists only, rates unverified): Lorang = Garnet + Orihalcon Ore, no Iron/Mithril/Silver/Leather/hooves. Glowshroom = Silver + Emerald Ore. Raffle = Adamantium + Orihalcon + Amethyst Ore. Curse Eye (also in some FH maps) = Orihalcon + Topaz Ore. Full FH list still incomplete.
- [x] Aramo Smithing / Arcforge / Leatherworking: no record in character/, knowledge/, briefs/, or progression/. Only Weaponcrafting 7 at 27.90% is known.

Still open (cheap tests in `crafting/weaponcrafting-leveling.md`):
- [ ] Live crafting EXP table (1,602/2,214 vs 875/1,187).
- [ ] Low-level / hoof-Screw EXP at craft Lv 7 and 8.
- [ ] Overflow carry on a legal level-up; 99.99% bar rounding at char 38; tick-over at char 40.
- [ ] No-catalyst craft rolls; whether upgrades inherit the Bronze Guardian's roll.
- [ ] Base fail chance without a catalyst; trade lock on a fresh craft.
- [ ] Counted MSCW Iron Hog hoof rate (40% is still reference data; drop itself confirmed).
- [ ] This week's helper-quest rotation; whether the Kit's +10% applies to Screw crafts (and how 15×1.1 is rounded).
- [x] Raffle claw drop CONFLICT: Blood Avarice (S:MEOWDB-FH, MeowDB drop data, MaplelandHub) vs Steel Avarice (S:TEAM-PROG only). 2026-11-27: lean Blood (3 vs 1); MeowDB drop data puts Steel Avarice on Aqumander. No in-game drop seen. **CLOSED 2026-12-09 18:45 CET (Round 4): Raffle → Blood (Classic-confirmed, no rate), Zombie Lupin → Blood (ref 0.006%), Aqumander → Steel (Classic-confirmed); "Raffle → Steel" unsupported. https://maplelandhub.com/classic/en/item/1472015 , /1472014 [COMMUNITY]. Rates still unmeasured.**

## Added 2026-11-26 17:55 (urgent training brief)
- [OPEN] Aramo's real ACC (stat window): formula A predicts 87 @Lv38, wiki formula B predicts 62. One look settles it.
- [OPEN] Curse Eye (Lv33) avoid/ACC gate — FE III has 11; not fetched.
- [OPEN] Per-map crowding on Windia: no head-count source; only Reddit anecdotes (Monkey Forest crowded Oct 27; Florina Beach easy to party Oct 25).
- [OPEN] Post-Nov-18/24 player-logged EXP/hr for Lv 38-40 on MF I, Lorang, FE III: only MeowDB (logged at Lv43-48) and Progression's maplequesttracker numbers; no Reddit/YouTube log found this session. maplestory.quest 'EXP/hr' values (e.g. 1.33M Lorang Lorang) are theoretical ceilings, not usable.
- [OPEN] Do quest items drop only while the quest is active in MSCW? Standard MapleStory; not explicitly confirmed.
- [OPEN] Does Zelya's chain really require Welcome to the Hollow (Cold-Eye-gated)? MeowDB/MrShaco say yes.
- [OPEN] FH PQ (Dec 9, Lv41+): party size, mechanics, rewards unpublished; 2.0.0 files hold FHPQ copies of 9 FH mobs Lv41-49 + Darkwood Lv50 (50,570 HP) [Six Path 2026-11-20, reading].
- [OPEN] Leech norms on Windia, and 40-50+ band logged EXP/hr beyond MeowDB: not researched this pass (time).
- [OPEN] Warrior Potion 'Attack Power' = W.ATK? (MeowDB admin: ~2 W.ATK per 10) vs wiki W.ATK.
- [OPEN 2026-11-26] Can Len, Luma or Valen recharge Wolbi stacks, or only Max? Unconfirmed. Recharge rate would be 0.4/star if they can.
- [OPEN] Ellinia Regular Cab fare table AND destinations not recorded (wiki page has neither; wiki Lith Harbor page lists only Henesys/Kerning/Perion cabs as serving Lith). Henesys fares known (400/800 to Lith).
- [OPEN] Is Pison's Florina→Lith return free?
- [OPEN] Tree Tunnel bottom portal: Six Path marks the scripted portal "not tested"; live guides agree it is the entrance.
- [OPEN] Aramo's real L7 damage and HP (planner has no HP/MP). 3-cast Lupin kill is calculated, not measured.
- [OPEN] Windia paid-leech norms / rates.

## Added 2026-11-26 20:45 (glove-scrolling EV)
- [OPEN] Does Ryan have an account character Lv 52+ (Citizenship Grade 9, Guardian of the Village) to buy Gloves Attack Lesser at 40k? Daily limits? See scrolls/glove-scrolling-ev.md.
- [OPEN] Steel Pow Crit Rate roll: fixed (thief-gloves.md) vs 2-4 (gear-thief.md, supported by Windia sales with crit 2 and 4 on 5-slot copies). Treat as 2-4.
- [OPEN] +8 W.ATK Pow tier (12.4M median) rests on 6 sales; +9 and above has no sales, only asks.
- [OPEN] Slots-left premium on scrolled Pows beyond +2 (one +4 / 2-slot sale at 2.79M).

## Added 2026-11-27 (job advancement + Thief SP/AP)
- [OPEN] No first-hand test that any 1st-job instructor accepts a low-stat Beginner (all sources are [COMMUNITY]/Nexon-silent). Also: free Beginner weapon for Warrior/Bowman at 1st job? (Thief Garnier+Zamadar and Magician wand are reported; Six Path can't say for the others.)
- [OPEN] 2nd-job test details: Dark Marbles per kill, time limit, respawn, shared test maps, marbles kept if you leave, where you land on death (Six Path "reportedly" Job Instructor's field map).
- [OPEN] Does 2nd-job SP ever work on 1st-job skills? MeowDB/MetaCW "no"; MS-Classic reports another source says yes. Untested.
- [OPEN] 1st/2nd-job bonus AP: Nexon says "additional AP is given for specific Job Advancements" (S:NX-GUIDE-46103) but MeowDB sample builds imply +0 at 1st/2nd job (our inference). Which job(s) give extra AP?
- [OPEN] 2nd-job HP/MP bonus measured only for Bowman and Thief (Warrior/Magician 2nd job assumed = 500 split). Late advance (Lv 12+) for non-Warrior untested.
- [OPEN] Does Claw Mastery's +20 Attack Power apply to Lucky Seven's min damage? (MetaCW assumes yes, unconfirmed.)
- [OPEN] Post-Lv 70 SP into 2nd-job skills (all six Assassin skills maxed by Lv 77 = 140 SP) — logically follows (no 3rd job) but not confirmed.
- [OPEN] Thief Job Instructor route via "Sunset Sky": single source (classicmaplewiki).
- [OPEN] Critical Throw crit damage: launch client +35% (Aramo file, MS-Classic, MeowDB) vs pre-launch Maplecon +30%; treat +35% as current (client data) — one in-game look at Lv 30 CT would settle it.
- [OPEN] Mid-level Haste/Claw Booster values (only Lv 1 / max in sources).
- [OPEN] MeowDB live fetch blocked (rate limit, 1 req/10 s per its tool rules, 2026-11-27 01:03 CET). Future MeowDB refreshes must throttle ≥10 s between requests or use `_raw/meowdb/` copies; email contact@meowdb.com for access (not done).

## Added 2026-11-27 (Progression posts verify pass)
- [x] Sauna Robe chain EXP: 49,140 / 8,593 (5 sources, per-step sums match); Metaroad 29,289 / 6,926 = pre-launch write-up (edits Sep 3 only). Cause not proven.
- [x] Gigantic claw reqs 60 DEX / 125 LUK: MS-Classic + MeowDB item DB.
- [x] Return Scrolls on Florina Beach: map rule "Return Scrolls do nothing" (MeowDB map page + 3 sites).
- [x] John's JQ start NPC: John, Lith Harbor; entry via Mysterious Statue, Sleepywood.
- [OPEN] Do Warrior Potion / Drake's Blood / Cider really share one buff slot in game? MeowDB item pages say yes, wiki generic text says same-stat buffs stack. Needs one in-game test.
- [OPEN] Pason as tour guide (1,500) vs "storage NPC" (one source cited by MS-Classic). Pison return fare.
- [OPEN] MeowDB best-grind live re-check (raw copy 2026-11-26) pending — MeowDB still blocks our fetches; request access via contact@meowdb.com (not sent; needs Ryan/Chief of Staff).
- [OPEN] Warrior Improved HP Recovery +50% to item HP: MeowDB Warrior guide only.

## Added 2026-11-27 08:55 CET (daily refresh)
- [ ] Post-Dec-2 crate rotation is **still unannounced** at 2026-11-27 08:55 CET (Nexon CMS, Steam RSS, GCMaple checked). Old crates end Dec 2 08:59 CET; the Nov 18 announcement came out ~Nov 17 17:00 CET, so expect the next one around Dec 1. Next refresh should re-check the CMS index first.
- [ ] Is a Global version of China/Taiwan Classic's Maple Leaf coin event coming? Community report only (S:MSCLASSICCOM-CNLEAF). Watch the Dec 9 patch notes.
- [ ] Reddit r/MSClassicWorld: no new threads from the last 48 h turned up in web search (search indexing lags). Not a full check.


- 2026-11-28 08:55 CET: still open: post-Dec-2 Cash Shop rotation (expect a notice before Dec 2 or the Dec 9 maintenance); a written Nexon post for the Dec 9 Guild/Hollow PQ/Happyville roadmap; which side pays the 5% trade fee; 25 h Palette rule. New: GM-summoned boss loot (event loot vs field drops) is player-reported only; Nexon's ban/report statement has no CMS copy.

## Added 2026-11-29 09:59 CET (weekly deep sweep)
- [ ] Do Slain claws become craftable when Weaponcrafting Lv 10 opens? No date announced. Watch the Dec 9 patch notes. — Flip Scout / Historian: any Lv 50+ claw on the market today has no confirmed source.
- [ ] Is Brown Scarab really a Jr. Balrog drop in MSCW? PlanetHelper says it is in the Beta 2 data, MeowDB says "not seen in Classic yet". Needs a drop report.
- [ ] Claw scroll Greater/Chaos gains: MeowDB +4/+5 vs PlanetHelper (Beta 2) +3/+4. CONFLICT, low priority; KB uses +4/+5.
- [ ] Trade-window soft-lock bug (hit by a mob or entering a PQ mid-trade, relog needed; forum report 2026-11-13). Has it been fixed? Not in the v2.0.0 or v2.1.0 notes.
- [ ] "Lucky Day effect" (Oct 15 fix): what gives it? Not documented anywhere checked.
- [ ] Lv 50–70 dagger/armor availability in MSCW (same check as the claws; many have blank sources).
- [ ] Reddit r/MSClassicWorld: web search still returns no threads from the last 7 days (indexing lag). Not a full check.


## Added 2026-12-02 20:05 CET (weekly refresh)
- [x] Post-Dec-2 rotation (also listed 2026-11-27/28 above) — CLOSED: S:NX-48936.
- [~] Archive rates before overwrite — Rot 3 copy saved as `_raw/nexon/gp_46331_rot3_2026-11-26.txt`; Dec 2 pool saved as `gp_46331.txt`. Next overwrite expected around Dec 16 — re-snapshot before then.
- [~] Dec 9 maintenance / patch notes (guilds, Forgotten Hollow PQ, Happyville, Christmas events): **2026-12-06 partial** — preview S:NX-49181 (Dec 2) and Nexon press release S:NXNEWSROOM-HH (Dec 3: Dec 9 date, guild fee 500k, PQ rules) found; maintenance times and full patch notes still not on CMS at 2026-12-06 ~10:00 CET. Earlier note: still no Nexon post at 2026-12-02 ~20:00 CET. Last cycle the notes came ~1 day before (Nov 17 for Nov 18). Re-check CMS index Dec 8. — Chief of Staff, Progression Advisor, Market Analyst.
- [ ] What did the manipulated "Player Support" screenshot claim (Nexon Discord notice, Nov 30)? Not stated by Nexon; no community source found via search. Low priority. S:CCPLZ-FAKESS-1130.
- [ ] What replaces Mystery Hair/Face (Nov 25 list) and the 100 NX permit after the Dec 9 maintenance? Not announced.
- [ ] Reddit r/MSClassicWorld: web search still returns no threads from the last 7 days (indexing lag). Not a full check.

## Added 2026-12-06 10:05 CET (weekly deep sweep)
- [~] Dec 9 update content — PARTIAL (see entry above): preview + press release recorded in events/, bosses/, party-quests/, economy/. Next: fetch the patch notes (expected ~Dec 8) and the Dec 9 maintenance post; re-snapshot gp 46331 if a new rotation is posted. — Chief of Staff, Market Analyst, Progression Advisor.
- [ ] Guild costs beyond creation: capacity expansion steps/fees (GMS Hub reads 20 starting slots from the preview screenshot [COMMUNITY]) and Inky emblem fee — meso sink size — Market Analyst — patch notes.
- [~] King Clang (Lv 50) HP, drop table, spawn timer; The Road Home PQ reward list, daily limit, channels; tradability of Happyville / Winter Box rewards — PARTIAL 2026-12-09 17:25 CET: Road Home channels (Windia 10–14, Zenith 5–6), 3–4 players, 5 stages, 45 min, Darkwood Lv 50 HP 50,570, Zelya's Magic Box untradable, Firefly Earrings known [COMMUNITY] https://meowdb.com/msclassic/guides/forgotten-hollow-party-quest-fhpq-guide. Still unknown: King Clang HP/drops/timer, Road Home drop table and daily limit, giver of 'Light for the Road', Happyville/Winter Box tradability. ROUND 2 (17:58 CET): no new data (patch not live); 'Light for the Road' giver still unpublished; King Clang HP/drops/timer still 'After Dec 9' on MeowDB.
- [x] New gear (Manhole Cover, Iron Truncheon, Spiked Mace…): CLOSED 2026-12-09 17:25 CET — stats/levels in Nexon notes: Manhole Cover Lv 30 shield (Warrior or Thief, W.DEF +56) and six Lv 45 warrior-only weapons (W.ATK 64–70); **no new claw or thief weapon**. Drop sources still not stated. [OFFICIAL] S:NX-49578, see `events/patch-3.0.0-hearth-and-hollow.md`.
- [x] "Job Balancing" in the Dec 9 update: CLOSED 2026-12-09 17:25 CET — all four classes; Thief (Lucky Seven, Critical Recovery, Nimble Recovery, Steal, star recharge) nerfed, Warrior/Bowman/Magician buffed; Assassin = Lucky Seven −10 pts, Critical Recovery loses MP. [OFFICIAL] S:NX-49578.
- [x] What 100 NX permit / Mystery Hair & Face replacements come at the Dec 9 maintenance: CLOSED 2026-12-09 17:58 CET — Mystery Hair Coupon 5,500 NX and Mystery Face Coupon 3,500 NX (14 days, to Dec 23 07:59 UTC), Holiday Store Permit 1,200 NX (30 days, 18 items, to Dec 30 07:59 UTC), Aurora Stamp holiday deals to Dec 29. [OFFICIAL] Nexon 'Classic World Cash Shop Update: Dec. 9' as relayed on https://freemarketclassic.com/avisos?hl=en (the Nexon post itself was not opened; it is not in the CMS index I could read).
- [~] Max price per store listing: MetaCW scraper (2026-12-06) shows listings priced above 2,147,483,647 mesos (e.g. a Squishy Liquid listing shown as 3,736,928,711, seen 2026-12-06 07:31 CET; quantity not shown). Either the store accepts prices above the 32-bit meso cap (unbuyable troll prices) or the scraper misreads the value; unknown which. MapleClassic Wiki "Meso" page (search snippet says cap 2,147,483,647) returned HTTP 522. Not resolved. — Flip Scout (troll-price listings skew scraper medians).
- [x] 3rd job / Hermit: re-checked after the Dec 9 notes — CLOSED 2026-12-09 17:25 CET: the notes mention no 3rd job; still only a test server announced for early 2027; no Zakum/Orbis date. [OFFICIAL] S:NX-49578 (silent) + [COMMUNITY] https://mesostory.app/blog/maplestory-classic-world-roadmap, https://maplestory-classic.com/guides/whats-not-in-classic-world-at-launch (search results 2026-12-09).
- [ ] Reddit r/MSClassicWorld: web search still shows no threads from the last 7 days (indexing lag). Not a full check.


## v.3.0.0 (added 2026-12-09 07:15 CET)
- [ ] Unit of the star-recharge numbers in the notes (per star vs per 1,000 vs per stack) — STILL OPEN 2026-12-09 17:25 CET, evidence stronger: the 8 old values match MeowDB per-star recharge ×1,000 (Subi 0.3 … Ilbi 0.9); MeowDB item pages not yet updated (Wolbi page still 0.4). Best reading per 1,000 stars: Wolbi 0.4→0.7 meso/star = 350 per 500-stack. — Aramo's cost — check at Max/Len. See `maplestory-expert-study-2026-12-09.md` §2. ROUND 2 (17:58 CET): unchanged; patch not live yet (maintenance to ~20:00 CET). Test: recharge one empty Wolbi stack: 350 = per 1,000, 700 = per stack, 0.7 = per star.
- [ ] New multiplier numbers for 1H sword/axe/blunt and Crossbow (notes give none; MeowDB decode gives axe 1.8→2.4, 2H axe 2.5→3.0, spear/polearm 2.5→3.5) — gear demand — re-check MeowDB after game files update.
- [ ] Which monsters newly drop Mokbi/Tobi/Steely; which items lose drop rate on faster-respawn monsters — STILL OPEN 2026-12-09 17:25 CET: databases (henesys.gg, MeowDB, MegaPhone) have not loaded the v3.0 client data. Pre-patch baseline saved in the study file §4 for a diff (Mokbi: Cold Eye, Jr. Wraith, Skeledog; Tobi: Dark Stone Golem, Stone Golem, Mushmom; Steely: Red Drake, Tauromacis). — star supply, drop merch — re-check MeowDB drops Dec 10+. ROUND 2 (17:58 CET): patch not live, no refreshed data. No game-file drop table exists (drops are player reports + old-version rates), so new drops will only show as new votes. Baseline widened: Steely also reported from Zombie Mushmom (MegaPhone). Respawn-cut monsters that drop stars: Cold Eye, Stone Golem, Red Drake, Tauromacis. See study file R2.1.
- [ ] Ingredients for new Weaponcrafting recipes (Fireman's Axe, War Hammer Lv 6; Blue Counter, Jacker Lv 8) — STILL OPEN 2026-12-09 17:25 CET: checked henesys.gg, mscwmegaphone.com/crafting, maplefm.gg (no entry; mapleclassic.wiki 522, MeowDB 403). Note Weaponcrafting 10 (Steel Slain and variants) is still locked: craft cap is 9. — Aramo's WC 7→9 route — check in-game/MeowDB. ROUND 2 (17:58 CET): Nexon lists names and levels only; no database has ingredients. Correction: Blood/Adamantium/Dark Avarice are Weaponcrafting 9 (official S:NX-48255), only Steel Avarice is WC 8.
- [ ] Does Claw Mastery's 25% star recovery apply to Lucky Seven — STILL OPEN (needs an in-game count) 2026-12-09 17:25 CET: the skill text has no Drain-only wording and two guides (mscw-guidebook.com, MeowDB assassin guide) model it as applying to Lucky Seven (2 stars/cast, ~1.5 net); MetaCW flags that the +20 attack power for Lucky Seven is unconfirmed. [COMMUNITY] see study file §3. — Aramo — throw 1,000 Lucky Sevens and compare stars used. ROUND 2: still open; MeowDB says Claw Mastery attack power applies to Lucky Seven, MetaCW says unconfirmed; no in-game test published.
- [ ] Post-patch player reaction — PARTIAL 2026-12-09 17:25 CET: two creator videos (CM3, tniru) and a Bandit player's take found, no Reddit thread dated Dec 9 yet. Links in study file §1. Re-search Dec 10+. ROUND 2 (17:58 CET): patch is NOT live yet (status board shows maintenance until ~20:00 CET), so no reactions can exist; re-search after the servers return.


## Round 2 additions (2026-12-09 17:58 CET)
- [ ] Weaponcrafting 10 (Steel/Blood/Sapphire/Dark Slain and four Lv 50 warrior weapons): will the craft cap rise, and when? — no Nexon statement found; Dec 9 notes silent; only a fan recap of the Fest panel says equipment stops at Lv 50 for now [COMMUNITY https://metammo.com/maplestory-classic-guide/updates] — Aramo's claw plan, Slain supply — re-check Nexon notes each month.
- [ ] Steel Slain Classic-measured drop rate and whether Myewood really drops it (Stone Golem 67 up / 15 down votes; Sporewood also listed; MaplefM's Myewood page omits it) — claw supply — NiaDB votes after Dec 9.
- [ ] Is v3.0.0 live? As of 17:56 CET: no (status board 'under maintenance' until ~20:00 CET). Round 1 of the study sprint wrongly said live at 17:25. — all post-patch gaps — re-check after 20:00 CET. **Round 3 (18:16 and 18:20 CET): still NO. Nexon end time 11:00 AM PST = 20:00 CET (https://maplestory-classic.com/server-status); CMS has no post newer than 49578. Check order is in study file R3.1.**

## Round 3 additions (2026-12-09 18:20 CET)
- [~] NPC-bought gear has clean stats: stated by MeowDB item pages and https://mesos.guide/guides/equipment-stats [COMMUNITY], not independent, no in-game test. Open: one first-hand check.
- [ ] Equipment stat-roll range/formula: still no published formula; MeowDB "Observed Stat Rolls" empty for the Avarice claws, Silver/Dark Guardian and Brown Scarab (https://meowdb.com/msclassic/item-db/695). Ryan's own sales data is the only crowd source.
- [x] Steel Avarice drop source — CLOSED 2026-12-09 18:45 CET: Aqumander (Lv 43) is Classic-confirmed (https://maplelandhub.com/classic/en/item/1472014). My Round 3 entry claiming craft-only / Raffle not a Blood drop was WRONG (MeowDB drop panel was unloaded). Rate still unmeasured.
- [ ] Claw scroll Intermediate/Greater Classic drop rates: only Jr. Wraith and Raffle are Classic-confirmed for Greater, no rate (https://maplelandhub.com/classic/en/item/2044702); Intermediate list seen only in a search snippet (https://metacw.com/db/item/2044701).
- [ ] Potion/MP use after the Critical Recovery change: no measurement; only the modelled ≈19,100 mesos/hr (study §2). Servers down.
- [ ] Post-maintenance changes (servers back, known issues, extended maintenance): nothing to read before 20:00 CET.
## Round 4 additions (2026-12-09 18:45 CET, pre-patch)
- [ ] Happyville "once per world": per character or per account? Nexon says only "per world" (https://g.nexonstatic.com/maplestory/cms/v1/news/49578). Check on the first quest after servers return.
- [ ] Stats of Firefly Earrings and the four Antennae hats: unpublished by Nexon; a creator's guess (+1 evasion / +2 crit; Lv 45 hats, ~4 stat) is unverified (https://www.youtube.com/watch?v=FXRmGltoN7I).
- [ ] Is The King's Sandbar only a boss map or also a training map? Unpublished.
- [ ] Decayed Tunnel I "Assassin janitor lane" (bottom-floor Evil Eyes beside a Lv 50 party): single auto-narrated video, unverified; patch improved Decayed Tunnel II, not I (https://www.youtube.com/watch?v=7AjYx-wZkhM).
- [ ] Guild tag fee payer (leader or each member): unknown; creator reading only.
- [ ] Reddit/forum reaction to the actual v3.0 numbers: still nothing dated Dec 8–9 found (searches 18:30–18:45 CET; index lag). Existing line "Post-patch player reaction" stays PARTIAL.
- [x] Nexon Steam announcements checked: Dec 8 post only carries the intro and links to nexon.com; Dec 7 post repeats the maintenance times (https://steamcommunity.com/app/216150/announcements/).
- Round 4 correction: Aramo's claw gate is DEX 40 (snapshot DEX ~35 at Lv 38 on 2026-11-26), not LUK 85 (LUK 168). Re-check current AP.
