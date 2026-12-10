# Aramo Lv 38→40 (urgent brief) + ACC formula conflict — 2026-11-26 17:55 CET
## ACC: the two formulas (MSCW)
**A. MeowDB / maplestory.quest / ms-classic / MeowDB class guides (use this).** [COMMUNITY; maplestory.quest says "reverse engineered from the Public Release client by @Slash and @ohmi… Verified"; MeowDB meowdb.com/msclassic/formulas; accessed 2026-11-26]
- Thief base ACC = trunc((1.2·DEX + 2·Lv + 0.6·LUK)/4 + 15); total = base + gear ACC + Nimble Body (+15 at max). Avoid = trunc(LUK/3)+trunc(DEX/6)+5.
- L = max(0, mobLv − yourLv); A = ACC·100/(10L+255); D = A − mobAvoid; f = 0.15 + 0.20/(1+e^(D/12)); roll R ~ U(1−f, 1+f); hit if A·R ≥ mobAvoid. P(hit)=1 if q≤1−f, 0 if q≥1+f, else (1+f−q)/(2f), q=avoid/A. Auto-hit if D ≥ 25 + L·(Lv/2+15).
- maplestory.quest writes the same roll as BaseChance = Acc·100/((max(0,L)·2+51)·5) (=same thing).
**B. mapleclassic.wiki/wiki/Accuracy.** base ACC = floor(DEX/3)+floor(LUK/6)+5; A = ACC·100/((L+51)·5) (level penalty half as steep); f = 0.3/(1+e^((A−avoid)/12)); roll U[0.95−f, 1.05+f]. Wiki says "best model available… may be refined"; its base-ACC formula is class-independent (old-GMS style), contradicting class-specific values MeowDB/maplestory.quest read from the client. **Verdict: A is right for MSCW (two independent reverse-engineering sources + 4 sites agree + MeowDB's per-mob "ACC to never miss" numbers reproduce from it; wiki's formula is a minority/unsourced).** Fast in-game check (VERIFIED if Ryan reads his stat window): A predicts ACC ≈ 87 at Lv38 (DEX 35, LUK 182, +1 cape, +15 Nimble Body); B predicts ≈ 62.
Aramo (character/aramo.md planner data, DEX 34+1, LUK 168+14, Lv38): base = trunc((42+76+109.2)/4+15) = 71; +15 NB +1 cape = **87** (Lv39–40: 88; Lv45: 91 if no more DEX/LUK AP).
## Hit chance, Aramo (ACC 87 @38 / 88 @39-40) — formula A (derived by me; uses MeowDB displayed avoid, ±2%)
| Mob (Lv, avoid) | @Lv38 | @Lv39 | @Lv40 |
|---|---|---|---|
| Lorang (38, 24) | 100% | 100% | 100% |
| Lupin (37, 27) | 97% | ~99.5% | ~99.5% |
| Glowshroom (39, 25) | 100% | 100% | 100% |
| Raffle (40, 25) / Cold Eye (40, 25) | 97% | 100% | 100% |
| Zombie Lupin (41, 29) | 60% | 70% | 77% |
| Golden Stirge (42, 29) / Aqumander (43, 27) | 53% / 61% | 63% / 70% | 70% / 77% |
| Wraith (48, 32) | 0% | 4% | 10% |
Under formula B (ACC 62): Lupin 24%, Lorang 53%, Glowshroom 38%, Raffle 34% at Lv38 — i.e. nobody's logged 100–130K EXP/h would be possible, another reason B is wrong.
## Quests reachable by 40 [COMMUNITY MeowDB FH guide upd 2026-11-19]
- Lv 39 (needs Lv 39 to START): Grendel chain 5 quests 32,759 EXP: Roots of Regret (25 Luminous Magical Resonance from Lupins; 7,990), A Fairy's Insight (5,593), Tracing the Resonance (Arwen, 25 Rotten Root Fragments from **Cold Eyes**; 7,990; Hat ACC scroll Intermediate/Greater 50/50), The Yawning Abyss (5,593), Welcome to the Hollow (5,593 + random Greater attack scroll). Zelya (FH town) Zelya's Map (25 map fragments from Glowshrooms; 7,990) + Natural Adhesive (40 Raffles, 25 petals; 7,990) = 15,980. **Total 48,739.** The "~120k" (119,759) is every Hollow quest Lv39–49 (Myen Lv40 16,560; A Step Toward Home Lv42 9,060; Lv45 20,800; Myra Lv49 24,600), not reachable by Lv 40.
- MeowDB: finishing Welcome to the Hollow opens Zelya/Myen/etc.; MrShaco: "Welcome to the Hollow first. Everything needs it." → Zelya's 15,980 depends on finishing the Grendel chain, which needs the Cold Eye roots. Quest items assumed to drop only with the quest active (standard MapleStory; gms-hub says materials are quest items; not explicitly tested in MSCW).
- Cold Eyes: Another Path (23, 100% Cold Eye), The Tunnel That Lost Light I/II, Drake's Meal Table, Wild Kargo, Sanctuary Entrance — all Sleepywood dungeon; only 4 in Tree Dungeon Forest Up North VII [MeowDB monster 37]. Far from Ellinia/Monkey Forest.
- Lv 38 Florina Beach quests open (MeowDB EXP table milestone) — details not captured → gaps.
## Gear facts
- Steel Avarice: Lv 40, **DEX 40, LUK 85**, W.ATK 28 avg (25–31), 7 slots, NPC 11,500 [COMMUNITY MeowDB id 695 via team equips.json; wiki agrees]. Silver Guardian: Lv35 DEX35 LUK75 W.ATK 26 (23–29) [MeowDB 693]. Aramo total DEX 35 (34 base +1 gear): needs +5 DEX AP for Avarice. Blood Avarice same req, 29 W.ATK +1 ACC.
- Warrior Potion "Attack Power": MeowDB admin note (May 12 2026): AP ≠ Weapon Attack, "roughly 10 AP ≈ 2 WATK" [COMMUNITY]; MapleClassic Wiki and maplescanner list it as W.ATK/ATT +10. Unresolved; treat as +2 W.ATK worth. MeowDB item pages (222, 243): Warrior Potion/Drake's Blood/Cider share slot "Attack Power", "do not stack; last one used replaces". The wiki's generic Use-items text claims same-stat buffs stack additively — it's a generic paragraph, MeowDB's per-item stacking data is item-specific → MeowDB wins.

## Travel: Ellinia → Forgotten Entrance III and Florina Look-Out Shed (2026-11-26 17:40 CET)

### Ellinia → Forgotten Entrance III (5 maps, on foot) [COMMUNITY]
MeowDB pathfinder (meowdb.com/msclassic/maps/010006060, acc 2026-11-26); portal sides from Six Path (sixpath.wiki/map/10006060, file data, some "not tested"); confirmed live by S:MEOWDB-FH, S:GMSHUB-FH, S:MRSHACO-FH, S:MSCLASSIC-FH. Anyone can walk in at any level (GMS-Hub); the Lv 39 Grendel quest is not a gate on the portal.

1. **Ellinia** — portal on the **left side, upper level** (↖) → The Field Up North of Ellinia (arrive right, lower).
2. **The Field Up North of Ellinia** — **left side, middle** (←) → The Tree That Grew I (arrive right, lower).
3. **The Tree That Grew I** — **left side, lower** (↙) → The Forest North of Ellinia (arrive right, lower).
4. **The Forest North of Ellinia** — go **down**, middle/lower: several portals all lead into **The Tree Tunnel At the Forest Up North** (Six Path lists portals 10/12/13/14 at middle-lower / middle of the map; any of them).
5. **The Tree Tunnel At the Forest Up North** — go to the **bottom (middle, lower level)** and use the portal into Forgotten Entrance III. MeowDB/GMS-Hub/MrShaco: "ride the tree passage all the way down." Six Path: a **scripted / possibly unmarked** portal at middle-lower (file reading, tagged "not tested"); you arrive on the **right side, middle level** of FE III. The east/right portal of FE III returns to this tunnel.

**Luma / Cave Fairy Store is not on FE III.** From FE III walk **west** (left, lower portal) through Forgotten Entrance II → Forgotten Entrance I → Primeval Forest III → Primeval Forest II → Primeval Forest I → **Forgotten Hollow** (town, no monsters) = **6 more maps** [MeowDB map 010006000, 11 maps Ellinia→town]. In town: **lower door with the potion sign** = Cave Fairy Store (Luma grocery + Torin); upper-left door = Cave Fairy Sanctuary (Zelya, Nyroth) [S:MEOWDB-FH]. Luma sells Subi (500), Lemon (150), Meat/pots, Return Scroll - Nearest Town (400), **Return Scroll to Forgotten Hollow (800)**. First visit must be walked; after that the 800-meso scroll skips the 6-map walk back.

### Ellinia → A Look-Out Shed Around the Beach (Florina) [COMMUNITY]
Fastest: **do not walk**. Lith Harbor has no Regular Cab; Phil only rides *out* of Lith.

1. Talk to **Regular Cab in Ellinia** and take it to **Lith Harbor** if listed (every other Regular Cab serves Lith). **Ellinia's fare table is not recorded** (mapleclassic.wiki Regular Cab (Ellinia) has no fares; maplestory-classic.com route planner, acc 2026-11-26, estimates from other towns). Other towns at Lv 20+: Lith Harbor is 800 (from Henesys) or 1,000 (from Kerning) or 1,200 (from Perion). If Lith is missing, cab **Ellinia → Henesys** (likely 1,000 at 20+, by analogy with the Henesys↔Ellinia 500/1,000 table) then **Henesys Regular Cab → Lith Harbor (800 at Lv 20+)** [wiki Regular Cab (Henesys)].
2. In Lith Harbor talk to **Pason** (tour guide) → Florina Beach, **1,500 mesos** [mapleclassic.wiki Pason / Florina Beach; msclassicmap.com Lith Harbor].
3. Walk **one map east** to **A Look-Out Shed Around the Beach** [MeowDB 010007010; ms-classic.com map page]. Valen (grocer) is on the Florina Beach town map, not on the Shed.

**Return:** **Pison** at the **west end of Florina Beach** sends you back to **where you came from** (Lith Harbor if you used Pason) [wiki Florina Beach / Pason]. From Lith, **Phil** rides to Ellinia for **1,200 mesos at Lv 20+** (600 at 10–19) [wiki Phil]. Or use a **Return Scroll to Ellinia (500)** from Len. Pason's 1,500 fare is one-way; the return is Pison (cost not separately listed — "returns you"; whether that's free is unconfirmed).

**Time:** both cabs and Pason's boat are instanced rides (seconds + loading), then one short beach map. Expect a couple of minutes, not a long walk. No stopwatch source.

### Wolbi recharge at Len / Luma / Valen — UNCONFIRMED
- Recharge price is **0.4 mesos/star** (200 to fill a 500-stack) from item data [MeowDB item 295, wiki, dhkang, S:MEOWDB-ASSASSIN]. Buying a new stack from Max is 1,000.
- Len, Luma and Valen **sell Subi only** (500 mesos, recharge 0.3/star). **Only Max** (Kerning Civic Center, Helpful Stranger) sells Wolbi [MeowDB 294/295; our npc-shops-full.md].
- MS-Classic: "Recharge at an NPC that sells stars." That wording does **not** settle whether a Subi grocer can recharge a Wolbi stack. **No source I read says Len, Luma or Valen can — or cannot — recharge Wolbis.** Try Len before leaving Ellinia. If the shop will not recharge them, only Max is confirmed. Carry spare stacks tonight either way (L7 will not throw at 0). Empty stacks do not vanish; you recharge the same set [wiki Throwables; MMOJUGG 2026-10-29; item text "Once they run out, they need to be recharged"].

## Lucky Seven costs and damage (Aramo, 2026-11-26)

### (a) MP and stars [COMMUNITY]
Yes: at max (Lv 20) Lucky Seven costs **16 MP** and throws **2 stars** (2 hit lines). A miss still spends both [S:MEOWDB-ASSASSIN, MeowDB skill page, ms-classic.com/skills/lucky-seven, mapleclassic.wiki Lucky Seven]. Per-level (same four sources, game text):

| Lv | MP | Dmg % | Lv | MP | Dmg % |
|---|---|---|---|---|---|
| 1–4 | 8 | 60/64/68/72 | 12–13 | 12 | 104/108 |
| 5–7 | 9 | 76/80/84 | 14–15 | 13 | 112/116 |
| 8–9 | 10 | 88/92 | 16–17 | 14 | 120/124 |
| 10–11 | 11 | 96/100 | 18–19 | 15 | 128/132 |
| | | | **20** | **16** | **140** |

Aramo has L7 20 (planner). Claw Mastery 20 returns stars 25% of the time, so net ≈ 1.5 stars/cast expected (2 × 0.75).

### (b) Wolbi recharge 0.4 / stack behaviour
Confirmed 0.4 mesos/star, 200 per full 500-stack [S:MEOWDB-ASSASSIN table; MeowDB 295; wiki]. New buy 1,000 at Max. Stack does **not** vanish at 0 (see above). Recharge *before* 0 only so you can keep throwing mid-map; carry a spare.

### (c) Damage estimate [COMMUNITY, derived]
Lupin: Lv 37, HP **1,336**, EXP **75**, P.DEF **5**. Glowshroom: Lv 39, HP **1,377**, EXP **82**, P.DEF **15**. [MeowDB monsters 35, 54]

Formula [MeowDB formulas/damage + explaining-the-damage-formula, upd 2026-11-18; thief-class-guide]. Lucky Seven forces **W = 3.0** and **M = 0.5** (Claw Mastery does not raise L7's mastery term; its **+20 Attack Power** still applies).

```
K = 1.40
MIN = K × WATK × (0.8 + (LUK × 0.5 × 3 + STR + DEX + 2×AP) / 100)
MAX = K × WATK × (1.0 + (LUK × 3 + STR + DEX + 2×AP) / 100)
AVG = K × WATK × (0.9 + (LUK × 0.75 × 3 + STR + DEX + 2×AP) / 100)
After DEF:  × 100 / (P.DEF + 100)
Level gap: 1 if mobLv≤you; if 1–9 above you, × 1/(1+gap²×0.005)
```

Aramo (planner): LUK 182, DEX 35, STR 5, WATK 43 (26+17), AP 20 (Mastery 20), L7 20. Per line before DEF: **MIN 261, AVG 349, MAX 437**.

| Target | After DEF (and gap) per line min/avg/max | Per cast (2 lines) avg | Casts to kill |
|---|---|---|---|
| Lupin (DEF 5, no gap) | 248 / 332 / 416 | **664** | **Always 3.** 2-cast max = 832 < 1,336; 3-cast min = 1,488 > 1,336. |
| Glowshroom @38 (DEF 15, gap 1, ×0.995) | 226 / 302 / 378 | **604** | **Usually 3, rarely 4.** 2-cast max = 756 < 1,377; 3-cast min = 1,353, just under 1,377, so a very low roll needs a 4th. At 39 the gap vanishes (avg ~607); still never a 2-shot. |

Crit (gear 3% + CT 3 = +1% rate / +7% dmg, plus base 5%/20% and earring +2% dmg → ≈9% rate, 29% dmg) adds only ~2.6% expected and does not make a 2-shot possible. Hits ~97% (Lupin) / 100% (Glowshroom) at 87–88 ACC. Unverified in-game; one test cast on a Lupin confirms it.

Lorang (HP 1,714, DEF 10): avg ~634/cast → mix of 3 and 4, never 2. Matches the draft's "3 casts/kill" as a planning number, a bit optimistic on Lorang.

### (d) Lupin incoming damage [COMMUNITY, derived from MeowDB monster 35 + incoming-hit formula]
- Touch: listed 243–284 (base 203 × 1.2–1.4). After Aramo's ~155 W.DEF (154 gear + 1 from STR): **~194–231**, midpoint **~212**.
- Banana (ranged shot, 125% of P.DMG, 300 px, 167 px/s, **5 s recovery**, 1.75 s attack animation): raw ~304–355 → taken **~250–298**, midpoint **~274**. Hits harder than touch.
- Frequency: one shot, then 5 s recovery; not a measured shots/min. If he stands in the 65–300 px band he will get shot; **max Keen Eyes is 400 px**, so 300–400 px may be outside the banana. Aramo's HP (base+job) is not in the planner — only +15 from gear — so I cannot give a reliable potions/hour. Budget: Meat 160 HP / 80 mesos, Red 100 / 50 (Len). One banana ≈ 2 Meat or 3 Reds.

## Windia leech (brief)
No Windia price or "leech channel" source found. Mechanics [COMMUNITY, MeowDB via FullBoosts 2026-10-29]: eligible if on the same map and active (attack, take damage, or use a skill) in the last 10 s. Kill EXP is split **80% by level, 20% by damage**, then the party bonus: +10%/20%/30% for 2/3/4+ members; +5% more per extra member who also damaged that mob (max +55% at 6). A same-level 2-person leech who deals 0 damage still gets 40% of the kill × 1.10 = 44% of the mob's EXP; the killer keeps 66%. Six same-level players need ~4–5× the kills of a solo to match solo EXP/head [S:MEOWDB-GRIND]. Florina was described as easy to party (Reddit 2026-10-25). Paid-leech rates on Windia: unknown.

### Travel corrections (2026-11-27, verify pass)
- **Return Scrolls do nothing on the Florina Beach town map** (map rule). Walk one map east to A Look-Out Shed Around the Beach first, or use Pison. [COMMUNITY] S:MEOWDB-MAP-FLORINA (meowdb.com/msclassic/maps/010007000), S:CLASSICMAPLEWIKI-FLORINA, S:MCGUIDE-FLORINA-QUEST, S:FULLBOOSTS-FLORINA (accessed 2026-11-27). Upgrades the earlier single-source note.
- **Which cabs reach Lith Harbor:** mapleclassic.wiki Lith Harbor page: "Regular Cab from Henesys, Kerning City or Perion brings you in; no Regular Cab leaves this town." Ellinia's (and Sleepywood's) Regular Cab destinations are **not recorded** — don't assume Ellinia → Lith. Henesys → Lith Harbor 400 (below Lv 20) / 800 (Lv 20+); "fares double from level 20, except to and from Sleepywood" [COMMUNITY] S:MCWIKI-CAB-HENESYS, S:MCWIKI-CAB (accessed 2026-11-27). Beginners: taxis 90% off [COMMUNITY] S:MEOWDB-BEGINNER.
- Pason 1,500: wiki Pason + Florina Beach pages, msclassicmap, FullBoosts agree; MS-Classic's travel guide notes another source lists Pason as a storage NPC → keep "reported".

## Aramo planner snapshot, Lv 39 (2026-11-28 16:30 CET)
Source: Ryan's Metaroad planner jnETV85X saved at /workspace/maple/progression/build-planner-2026-11-28.txt (allocation confirmed; gear at BASE stats, not his rolls).
- HP 1,347 (+15 gear) · MP 1,106 · STR 5 · DEX 35 (34+1) · INT 5 · LUK 187 (172+15) · 1 AP unspent · ACC 89 · Avoid 87 · W.DEF 155 · crit 11% / 132%.
- Gear: Silver Guardian + Wolbi, Dark Guise, Emerald Earrings, Old Raggedy Cape, Black Knucklevest top/pants, Gold Arbion, Squishy Shoes.
- 1st job: NB 15, KE 15, Disorder 3, DS 8, L7 20. 2nd job IDs s_101=20, s_102=6, s_104=1, s_105=1 → inferred Claw Mastery 20, Critical Throw 6, Booster 1, Haste 1.
- [COMPUTED] L7 per star 241–422 (avg ~330; +20 AP variant 265–446). Hit 100% vs Lorang/Lupin/Glowshroom/Raffle at ACC 89 Lv 39, Zombie Lupin ~72%. Casts/kill (20k sim, 11% crit): Lupin 2:39%/3:61%; Lorang 3:89%/4:11%; Glowshroom 3:95%; Raffle 3:44%/4:56%.
- [COMPUTED] Bananas ~250–298 each → survives 4 always, 5 kills on avg/high rolls.

## CORRECTION 2026-11-28 (real gear, per Chief)
- Real claw: personal Silver Guardian +7 (7x Claw Attack Lesser) = 33 att, 0 slots, +1 crit [VERIFIED planner itemCustomizations + ledger]. With Wolbi: WATK 50 (not 43). Last AP already in LUK → total LUK ~188.
- Other gear actual rolls: Dark Guise LUK4/WDEF29; Black Knucklevest top LUK4/WDEF46; pants LUK3/WDEF32; Gold Arbion LUK3/crit2; Squishy Shoes +1 all; Emerald Earrings crit dmg+2; Old Raggedy Cape WDEF12/ACC1.
- Lucky Seven vs Lorang (DEF 10) at WATK 50: ~256–448 per star, ~700–730 per cast avg [COMPUTED, MeowDB community formula] → ~3 casts per Lorang (1,714 HP).
- Marginal values [COMPUTED]: +1 weapon att ≈ +2.0% dmg; +1 LUK ≈ +0.38%; +1 STR/DEX ≈ +0.17%; +1% crit rate ≈ +0.31%.
- Shopping analysis script: /workspace/maple/expert-work/aramo_shop.py
