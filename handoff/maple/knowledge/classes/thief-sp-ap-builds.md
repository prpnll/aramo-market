# Thief (Rogue) → Assassin: SP orders and AP rule — MSCW

Built 2026-11-27 (KB builder / MapleStory Expert). **This is the canonical SP/AP file for the claw Thief line;** `thief-assassin.md` keeps skills/gear/market notes and points here. Advancement steps: `job-advancement.md`. Bandit builds: `thief-bandit.md`.
Tags: [OFFICIAL] Nexon · [COMMUNITY] fan site/DB/Reddit · [VERIFIED] team first-hand · [COMPUTED] our arithmetic. Source keys → `sources.md`. Skill numbers on every community site below come from the game client (MeowDB, MetaCW, mapleclassic.wiki say so); **Nexon publishes no skill tables, so nothing here is [OFFICIAL] except SP/AP counts.**

## 0. Facts that shape every order
- [OFFICIAL] SP: 1/level Lv 1–9 (Beginner skills only), **3/level from Lv 10 up**, **+1 at the 1st job and +1 at the 2nd job**; SP Reset Scroll refunds everything except Beginner skills. S:NX-GUIDE-46103. [OFFICIAL] You will **not** get enough SP to max every 1st/2nd-job skill. S:NX-GUIDE-46485.
- [COMMUNITY] Thief 1st job: 61 SP by Lv 30 (= 1 + 3×20); six skills would need 110 to max, so 49 short. Assassin: 121 SP at Lv 70 (1 + 3×40); all six skills = 140, so **19 short at Lv 70** (→ Drain is the skill left short). S:MEOWDB-THIEF/-ASSASSIN, S:METACW-ASSASSIN.
- [COMMUNITY] **2nd-job SP cannot be spent on 1st-job skills** (MeowDB, MetaCW). MS-Classic/Team notes say another source disagrees — **CONFLICT, untested**; finish the 61 Thief SP by Lv 30 (spend the Lv-30 level-up SP *before* advancing). S:MEOWDB-ASSASSIN, S:METACW-ASSASSIN, S:MSCLASSIC-THIEF1-30.
- No Magic Guard / Endure for Thieves (the user-brief list "Magic Guard" is a Magician skill). The MSCW Assassin has **six** skills — Claw Mastery, Critical Throw, Claw Booster, Critical Recovery, Drain, Haste — **no Endure** (Critical Recovery replaced Agile Recovery per closed-test coverage). [COMMUNITY] S:MCWIKI-CLASSES (client skill list), S:MSCLASSIC-ASSASSIN.

## 1. Rogue / Thief (1st job) skills — MSCW numbers
| Skill | Max | Prereq | Numbers [COMMUNITY] |
|---|---|---|---|
| **Lucky Seven** | 20 | — | 2 stars × **140%** at Lv 20 for **16 MP** (Lv 1: 60%, 8 MP); LUK-only damage, forces W = 3.0 and mastery 0.5 so it ignores Claw Mastery; range 200. Closed test 120%, old GMS 150%. S:MEOWDB-THIEF, S:MCWIKI-CLASSES, S:MSCLASSIC-THIEF1-30 |
| Nimble Body | 15 | — | +15 ACC and +15 Avoid at max (old GMS had a higher max — not sourced here). S:MEOWDB-THIEF |
| Keen Eyes | 15 | Nimble Body 3 | +200 throw range at max (400 px total); ~+50 from the first point. S:MEOWDB-THIEF |
| Disorder | 20 | — | Lv 3: enemy Attack Power −7, WDEF −1 for 12 s. S:MEOWDB-THIEF |
| Dark Sight | 20 | Disorder 3 | Lv 8: 43 MP, −13 Speed; Lv 20: 30 MP, no Speed penalty (Lv 1: 50 MP). Can't attack while hidden. S:MEOWDB-THIEF, S:MCWIKI-CLASSES |
| Double Stab | 20 | — | dagger only; 2 × 160% for 16 MP at max; skipped on every claw build. S:MSCLASSIC-THIEF1-30 |
- Thief ACC (not changed by job): `floor((1.2·DEX + 2·Lv + 0.6·LUK)/4 + 15) + Nimble Body + gear` [COMMUNITY] S:MEOWDB-THIEF (see `training/aramo-38-40-and-acc.md`).

## 2. Rogue SP orders (Lv 10–30, 61 SP) — end state is identical: **L7 20 / NB 15 / KE 15 / Disorder 3 / Dark Sight 8 / Double Stab 0**
All four consensus sources agree on this endpoint (MeowDB, MetaCW, MS-Classic, Team) [COMMUNITY]. They differ only in order:
| Order | Sequence | Why | Source |
|---|---|---|---|
| **A — MeowDB default (recommended; most-cited)** | Lv 10 L7 1 → 11 NB 3 → 12 KE 1 + L7 2 → 13–17 L7 15 (L7 18) → 18 L7 +2, KE +1 → 19–22 KE 12 → 23 KE +1, NB +2 → 24–26 NB 9 → 27 NB +1, Disorder 2 → 28 Disorder 3 (+DS 2) → 29–30 Dark Sight to 8 | L7 is your only attack; NB 3 + KE 1 by Lv 12 buys +50 range early (QoL) for a one-level delay on max L7 (Lv 18) | S:MEOWDB-THIEF |
| **B — MetaCW "Budget"** | L7 20 by **Lv 17** (+NB 2) → NB 15 by 22 → KE 15 by 27 → Disorder 3 + Dark Sight 8 by 30 | Avoid (NB) saves potions now; accuracy matters later | S:METACW-ASSASSIN |
| C — MetaCW "Pro" | L7 20 by Lv 17 → KE 15 by 23 → NB 15 by 27 → Disorder 3/DS 8 | range first, you can afford potions | S:METACW-ASSASSIN |
- Reasons for the endpoint: max Lucky Seven (your attack to Lv 70+); NB 15/KE 15 (accuracy/avoid and range — misses still cost 2 stars + 16 MP); Disorder 3 only to open Dark Sight; leftover 8 into Dark Sight as travel/safety. Double Stab = 0 because you wield a claw. [COMMUNITY] S:MEOWDB-THIEF, S:MSCLASSIC-THIEF1-30.
- Dagger/"Bandit no-reset" order (Double Stab 20 / NB 15 / Disorder 6 / DS 20) is in `thief-bandit.md` and S:MEOWDB-THIEF — not for Assassins.
- Confidence: endpoint **high** (4 independent sources); the A/B/C order **medium** (all valid, differences are 1–2 levels).

## 3. Assassin (2nd job) skills — MSCW numbers (client data)
| Skill | Max | Prereq | At max / key levels [COMMUNITY] S:MCWIKI-CLASSES, S:MSCLASSIC-ASSASSIN, S:MEOWDB-ASSASSIN, S:METACW-ASSASSIN |
|---|---|---|---|
| **Claw Mastery** | 20 | — | Mastery 10, **+20 Attack Power**, **25% star recovery** (5% Lv 1, 9% Lv 5, 25% Lv 20). Old GMS: +star capacity instead. Does **not** change Lucky Seven's range (L7 uses fixed 50% mastery); the +20 Attack Power raises L7's *minimum* hit (1-/2-shot breakpoints) — MetaCW notes it hasn't confirmed AP applies to L7 and assumes it does |
| **Critical Throw** | 30 | Claw Mastery 3 | **+15% crit rate, +35% crit damage** at Lv 30 (Lv 3: +1% / +7%). **CONFLICT (superseded):** pre-launch Maplecon thread listed +30% crit dmg (r/MSClassicWorld "Maplecon New Info Deep Dive") S:REDDIT-MAPLECON; launch client = +35% (Aramo's character file `/workspace/maple/character/aramo.md` lists Lv 3 = +1% rate / +7% dmg ⇒ 35% at Lv 30). Old GMS: 50% / +100% |
| **Claw Booster** | 20 | Claw Mastery 5 | **+2 attack-speed stages at every level** (Lv 1 already gives the full boost, ≈17% more attacks); extra SP only lengthens (100 s → 300 s) and cheapens (30 → 10 HP and MP) |
| **Critical Recovery** (new in MSCW) | 20 | — | on a crit: Lv 1 = 20% chance, 1% HP/MP; Lv 12 = 64%, 6%; **Lv 20 = 100%, 10% of max HP and MP**; **30 s lockout** at every level |
| **Drain** | 30 | Critical Recovery 3 | Lv 11: 200%, 5% chance to absorb 8%, 18 MP; **Lv 30: 240%, 12% to absorb 15%, 28 MP**; absorb ≤ 25% of your max HP and ≤ target max HP. Lucky Seven out-damages Drain per cast at Lv 70 (Drain 11 ≈ half of L7 for the same MP); MetaCW: Drain 30 does ~85% of L7 per cast but 48% per MP |
| **Haste** | 20 | — | Lv 1: Speed +10, Jump +1, 100 s; **Lv 20: party Speed +30 / Jump +10, 300 s, 35 MP** (old GMS +40/+20 per `thief-assassin.md`) |
- Differences vs old GMS/v62/v83, all [COMMUNITY]: no Endure; Critical Recovery is new; Claw Mastery gives Attack Power + star recovery instead of capacity; Critical Throw weaker (gear carries crit natively); Claw Booster full effect at Lv 1; Drain costs Critical Recovery 3; Haste weaker (+30/+10). Lucky Seven 140%, not 150%. No 3rd/4th-job skills (Flash Jump, Shadow Partner, etc.) exist yet — see `job-advancement.md` §6.

## 4. Assassin SP orders (Lv 30–70, 121 SP)
**Opening — every source agrees (52 SP by Lv 47): Haste 1 → Claw Mastery 5 → Claw Booster 1 → Claw Mastery 20 (by 37) → Critical Throw 30 (by 47).**
Level table [COMMUNITY] S:MEOWDB-ASSASSIN (upd 2026-11-22): 30 Haste +1 · 31 Mastery +3 · 32 Mastery +2, Booster +1 · 33–37 Mastery +15 (=20) · 38–47 Critical Throw +30.
Reasons: Haste 1 is the first 2nd-job point and is immediately useful (Speed +10); Mastery starts at 31 so Lv 32 unlocks Booster cleanly (Booster 1 is the cheap +2-stage speed); Mastery before Critical Throw because +20 Attack Power lifts the *minimum* hit (reliable one-shots) and by Lv 40 the two skills' average output is close (Aramo's planner agrees; Aramo is on this path: CM 20, CB 1, Haste 1, CT 3 at Lv 38 = 25/25 SP).

### Order 1 — MeowDB DEFAULT ("Booster/Haste-first after CT"; most-cited) [COMMUNITY] S:MEOWDB-ASSASSIN; same family as MS-Classic Plan A, MetaCW "Pro", Team S:TEAM-PROG
| Lv | Spend | Result |
|---|---|---|
| 48–53 | Haste +18 | Haste 19 |
| 54 | Haste +1, Booster +2 | Haste 20, Booster 3 |
| 55–56 | Booster +6 | Booster 9 (180 s) |
| 57–62 | Critical Recovery +18 | CR 18 (Drain unlocked at CR 3) |
| 63 | CR +2, Booster +1 | CR 20, Booster 10 |
| 64–66 | Booster +9 | Booster 19 |
| 67 | Booster +1, Drain +2 | Booster 20, Drain 2 |
| 68–70 | Drain +9 | **Drain 11** (200%/5%/8%) |
End at Lv 70: Mastery 20, CT 30, Haste 20, Booster 20, CR 20, Drain 11. Why: Haste (party speed/jump, fewer walking pauses) then Booster long enough to rebuff with Haste (300 s), CR's potion refunds, Drain last because it's an emergency heal, not a grind skill. Swap noted by MeowDB: Booster 9 at Lv 50 instead of 56 (and Haste 20 at 56 instead of 54) if rebuffing every 100 s annoys you.
- MS-Classic "Plan A" (S:MSCLASSIC-ASSASSIN) and MetaCW "Pro" reach the same Lv 70 endpoint with small ordering differences (e.g. MetaCW Pro: Haste 20 by 54 → Booster 20 by 60 → CR 20 by 67 → Drain 11).

### Order 2 — "Critical Recovery early / meso saver" [COMMUNITY] S:MEOWDB-ASSASSIN variant, S:METACW-ASSASSIN "Budget"
MeowDB variant: after Mastery 20 → Critical Throw 10 (Lv 38–41) → **Critical Recovery 20 by Lv 47** → Critical Throw 30 by 54 → Haste 20 by 60 → Booster 19 by 66 → Booster 20 + Drain 2 (67) → Drain 11. MetaCW Budget: Mastery 20 + CR 1 (Lv 37) → CR 20 by 44 → CT 30 by 54 → Haste 20 by 60 → Booster 20 by 67 → Drain 11.
Why: from ~Lv 45 you keep more mesos after potions because every crit (once per 30 s) refunds 10% HP and MP — MeowDB's Lv 70 example (2,154 HP / 1,633 MP, 26% crit, ~100 L7/min) ≈ **430 HP + 330 MP per minute** at CR 20 vs 260/200 at CR 12 (≈7,800 mesos/hour of Lemons in MP alone). Cost: slower Haste (a little behind in EXP at Lv 50–55 from walking) and weaker early crit (CR fires less at low crit rate). Reddit r/MSClassicWorld (2026-10-29, S:REDDIT-CRITREC): "go critical recovery if you're trying to go meso positive… if you're buying NX go damage/haste"; another player regrets CR 1–4 "doesn't feel impactful" — **put in CR only to 20, not scattered points**.

### Order 3 — "Drain-max" (Plan B) [COMMUNITY] S:MSCLASSIC-ASSASSIN
After CT 30: Critical Recovery 20 → Haste 20 → Drain 30; Booster stays 1 until after Lv 70. Only if you really use Drain to heal. xBucc's build (S:MEOWDB-ASSASSIN): Haste 1 at 30, Mastery 5/Booster 1 by 32, CR 1 early, Mastery 20 by 38, CT 30 by 53, Haste 20 + CR 20 by 60, Booster 20 + Drain 11 by 70.
- **Recommended for planning:** Opening + **Order 1** if you buy potions/NX and want party Haste; **Order 2** if the goal is meso-positive training. Drain beyond 11 only with the 19 post-70 SP (all six skills maxed by Lv 77 [COMPUTED]; post-70 use of 2nd-job SP unconfirmed).
- Confidence: opening **high** (6 sources); Order 1 **high/medium** (multiple sources, tables exact to Lv); Order 2 **medium** (two sources + Reddit anecdote); Order 3 **medium-low** (one guide).

## 5. AP build — Thief 1–30 and Assassin 30–70
**Rule [COMMUNITY]: STR 4, INT 4 stay. Raise DEX only until your TOTAL DEX (base + gear) equals the next claw's required DEX; everything else goes to LUK.** Claws require DEX = their level (and a LUK minimum); Thief armor needs DEX = level − 10 (from Lv 20), so the claw always sets DEX. An item's own bonus never counts toward its own requirement. S:MEOWDB-THIEF/-ASSASSIN, S:MSCLASSIC-ASSASSIN, S:METACW-ASSASSIN, S:REDDIT-DEXLESS ("Lowest dex ideal thief build without ap reset is 5 dex").
- Start 4 STR / 5 DEX / 4 INT / 12 LUK (25 AP, no dice); Lv 2–10: all LUK → **4/5/4/57 at Lv 10** (no DEX needed to advance). S:MEOWDB-THIEF.
- **Claw gates (MeowDB table):** Lv 15 Steel Titans DEX 15 / LUK 35 · Lv 20 Steel Igor 20/45 · Lv 25 Meba 25/55 · Lv 30 Steel Guards 30/65 · Lv 35 Bronze/Silver Guardian 35/75 · **Lv 40 Avarice 40/85** · Lv 50 Slain 50/105 · Lv 60 Gigantic 60/125 · Lv 70 Scarab 70/145. (Lv 15–30 and 30/35/50/70 from S:MEOWDB-THIEF/-ASSASSIN; 40/60 from S:MSCLASSIC-ASSASSIN and Aramo's item data.) LUK minimums are always far below what an LUK build has.
- **AP table, claw plan (base stats, gear DEX ignored)** [COMMUNITY] S:MEOWDB-THIEF/-ASSASSIN: Lv 10 4/5/57 → 14–15 DEX +5 (DEX 15) → 20 DEX +5 → 25 DEX +5 → 30 DEX +5 = **4/30/132 at Lv 30** (DEX 5→30 for Titans/Igor/Meba/Guards; the rest LUK) → 31–34 LUK → **35 DEX +5 (35/152)** → 36–48 LUK → **49–50 DEX +5 each (45) + 5 gear DEX = 50 for Slain** → 51–65 LUK → 66 DEX +2/LUK +3 → 67–70 DEX +5 → **67 DEX base (+3 gear = 70) / LUK 295 at Lv 70**.
- **Simple rule of thumb** (MS-Classic): from Lv 31 to 70 put **+1 DEX / +4 LUK per level** — lands exactly on each claw (132 + 160 = 292 LUK; 30 → 70 DEX) [COMMUNITY S:MSCLASSIC-ASSASSIN; arithmetic check COMPUTED]. Metaroad's "~4 LUK : 1 DEX" is the same idea. Gear DEX lets you hold lower base DEX: Green Icarus Cape (Lv 46, +2 DEX, +3 ACC), Green Napoleon (Lv 50, +3 DEX, +4 ACC), Squishy Shoes (+1 DEX), Sauna Robe (+1). MS-Classic's "20–30 gear DEX" estimate is its own guess for launch (unverified).
- **Why LUK:** Lucky Seven damage uses LUK × 3.0 (W = 3.0) while STR/DEX add 1 each → one LUK ≈ 2.5–3× a DEX point ("LUK counts 2.5 times as much as DEX in every throw" — MetaCW; MeowDB: one LUK adds 125% more average raw stat damage than one STR/DEX for L7). LUK also adds evasion, a little ACC (+0.15 per LUK) and cuts EXP lost on death. Formula: `MAX = (1.0 + (LUK·W + STR + DEX)/100 + AttackPower/50) × total W.ATK × skill%`, `MIN` uses mastery on LUK (L7: W 3.0, mastery 0.5). [COMMUNITY] S:MEOWDB-THIEF. HP/MP don't come from AP (no HP washing) — AP in HP/MP is wasted for a Thief.
- **Steel Avarice (Lv 40, DEX 40 / LUK 85, 28 W.ATK; variants Blood/Adamantium/Dark Avarice 29) — Aramo note.** Source of the req: MeowDB item 695 via `training/aramo-38-40-and-acc.md` (S:MEOWDB-ITEMS; MS-Classic also lists Avarice 40/85). **MeowDB's default path skips the Lv 40 tier** (Guardian 35 → Slain 50), but the claw is craftable (Steel Avarice Weaponcrafting 8) and buyable. Aramo at Lv 38: base DEX 34 + gear 1 = **35 total** (Silver Guardian OK); Avarice needs **+5 DEX** by Lv 40 (5 of the 10 AP from Lv 39–40, or DEX on gear). [COMPUTED, my arithmetic on MeowDB's formula; assumptions: Claw Mastery +20 AP, Wolbi +17, LUK 192 vs 187, STR 5, other stats equal] Steel Avarice 28 vs Silver Guardian 26 ⇒ **≈ +3% max hit** after paying 5 LUK for 5 DEX (+5% for a 29-W.ATK Avarice variant); the LUK is only moved earlier — the 10 DEX needed for Lv 50 Slain (DEX 50) is bought anyway, so the real cost is holding 5 less LUK for ~10 levels. Silver Guardian's +1% crit isn't in that number. Treat as a small, claw-price-dependent upgrade; Lv 50 Slain is the big one.
- Confidence: rule **high** (5+ sources, identical); exact AP table **high** (MeowDB sample); Avarice calc **medium** (formula is MeowDB's; Attack Power term assumption unconfirmed).

## 6. Open questions → `gaps.md`
- Does Claw Mastery's +20 Attack Power count toward Lucky Seven's min damage in-game? (MetaCW assumes yes; unconfirmed.)
- 2nd-job SP into 1st-job skills: conflict, untested.
- Post-Lv 70 SP into 2nd-job skills (Lv 77 completion) — unconfirmed.
- Exact Aramo gear-DEX plan for Lv 40 Avarice; Avarice claws' real crit/ACC variants (Blood +1 ACC, Adamantium/Dark crit) not tabulated.
- Haste/Booster values at mid levels (only Lv 1 / max / a few mid points in sources).

## Verify-pass notes (2026-11-27)
- **Gigantic claws (Lv 60): DEX 60 / LUK 125 confirmed in two sources** — MS-Classic and the MeowDB item DB (team `meowdb/equips.json`: Bronze, Blood, Sapphire, Dark Gigantic all Lv 60 / 60 / 125; no NPC or drop source listed). [COMMUNITY] S:TEAM-MEOWDB.
- **Highest NPC-sold claw = Meba (Lv 25)**: in equips.json only Garnier, Steel Titans, Steel Igor and Meba have an `npc` source. [COMMUNITY] S:TEAM-MEOWDB.
- **Avarice drops:** MeowDB drop data — Blood Avarice from Raffle (Lv 40), Steel Avarice from Aqumander (Lv 43); MeowDB FH guide + MaplelandHub agree on Raffle → Blood. The "Raffle → Steel Avarice" note was TEAM-PROG only → lean Blood. [COMMUNITY] S:MEOWDB-FH, S:TEAM-MEOWDB.
- **Gloves Attack vs Crit Rate (Assassin):** MeowDB's statement is a calculation, not a test ("Five Attack scrolls add more expected damage… same at every grade"). [COMMUNITY] S:MEOWDB-ASSASSIN.
- **Throwing stars:** wiki Throwables: "Every throwable in the current build shares a level 10 requirement and carries no stat requirement"; table matches MeowDB. [COMMUNITY] S:MCWIKI-THROWABLES (accessed 2026-11-27).

## "Dexless" / low-DEX Assassin in MSCW (added 2026-11-28 21:50)
- True dexless (≈5 base DEX) does not work for Assassins: every claw from Lv15 needs total DEX = its level; best unscrolled gear DEX at Lv40 ≈21 [COMMUNITY S:SIXPATH-THIEFVARIANTS https://sixpath.wiki/guides/thief-variants upd 2026-11-08; maplestoryclassicworld.wiki/classes/assassin; mesostory.app assassin guide; accessed 2026-11-28].
- Practical "low-DEX": DEX pieces (mostly green/blue/marine color variants of thief armor) cover part of the claw req, so more AP goes to LUK. DEX gear by slot (MeowDB via market.db equip_roll_stats, avg (range)): hat Green Burgler L35 DEX3(2-4), Green Pilfer L40 DEX4(3-5), Green Sonata L50 DEX5; shoes Green White-Lined L35 DEX3, Black Green-Lined L40 DEX4(3-5)+avoid4, Green Goni L50 DEX5; gloves Steel Arbion L35 DEX3, Red Cleave L40 DEX4, Blue Moon Gloves L50 DEX5; overall Blue Avenger L35 DEX6(5-7) (10 slots); top/bottom Marine/Purple Shadow L40 DEX4 each. DEX scrolls only for earring, overall, cape [COMMUNITY sixpath].
- Whether other gear's DEX counts toward the claw req: MeowDB/KB rule says total DEX (base+gear) counts, item's own bonus doesn't; sixpath says "not confirmed" → CONFLICT; check in-game.
- Math [COMPUTED]: moving 1 AP DEX→LUK ≈ +0.21% Lucky Seven damage (Lv40, LUK~200). Swapping a LUK piece for an equal-DEX piece nets 0. ACC: dumping all DEX at Lv40 costs only ~5 ACC (LUK also adds ACC); Lorang (Lv38, avoid 24) stays ~100% hit.
- AP Reset Scroll: Cash Shop, 7,000 NX [COMMUNITY S:MEOWDB-BEGINNER], resets all stats [OFFICIAL S:NX-GUIDE-46103]; 0 Windia FM sales in 72h to 2026-11-28 (likely untradeable).
