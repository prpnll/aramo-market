# Thief → Assassin (→ Hermit → Night Lord) — MSCW

> **2026-12-09 patch note (v.3.0.0, announced, live after 16:00–20:00 CET maintenance) [OFFICIAL] S:NX-49578:** Lucky Seven 60–140% → 50–130% (max 140% → 130%); Critical Recovery loses its MP recovery; Bandit Steal AP 5–35 → 5–20 and Nimble Recovery loses MP recovery; star recharge ×1.67–2.44 (Wolbi 400 → 700). Claw Mastery and Critical Throw not listed = unchanged. The skill numbers lower in this file are pre-patch. See `events/patch-3.0.0-hearth-and-hollow.md`.

> **SP orders and the AP rule now live in `thief-sp-ap-builds.md` (canonical, 2026-11-27); job advancement steps in `job-advancement.md`.** The SP/AP sections below are kept as the earlier summary.

Aramo = Lv 38 Assassin (Windia) per `/workspace/maple/character/aramo.md` (planner data, not a live snapshot). Aramo-specific build/plan lives in `/workspace/maple/progression/class-and-jobs.md` (S:TEAM-PROG); this file is the general reference.

## Job advancement
| Job | Level | NPC / how | Tag / Src |
|---|---|---|---|
| Thief (1st) | Lv 10 | Dark Lord, Kerning City | [OFFICIAL] S:NX-45621, S:NX-46506 |
| Assassin or Bandit (2nd) | Lv 30 | Dark Lord | [OFFICIAL] S:NX-45621 |
| 2nd-job test: The Thief's Next Journey → Dark Lord's Letter → Thief Job Instructor (Construction Site North of Kerning City) → Thief's Construction Site (Cold Eye, Blue Mushroom, 30 Dark Marbles) → The Proof of a Hero → Dark Lord | Lv 30 | full chain, EXP (9,560) and bug fix in `job-advancement.md` | [COMMUNITY] S:CMWIKI-JOBADV, S:SIXPATH-JOBADV, S:MEOWDB-ASSASSIN (re-fetched 2026-11-27) |
| 1st-job stat gate (old GMS: 25 DEX) | — | **No stat gate**: Nexon names level only [OFFICIAL] S:NX-45621; MeowDB, MapleClassic Wiki, MS-Classic, Reddit closed-test players agree [COMMUNITY]. No team first-hand test → still not [VERIFIED]. Details: `job-advancement.md` | [OFFICIAL]+[COMMUNITY] (updated 2026-11-27) |
| **Hermit (3rd)** | Lv 70 in COT2 test (S:MEOWDB-GLOSSARY) | **Not in game.** Max level Lv 100 and only 1st/2nd job exist. | [OFFICIAL] S:NX-46506 ("maximum character level is Lv. 100"; only 1st/2nd advancement described) |
| Hermit timing | 2027, no date; "test server first" | Fest roadmap (stage, not written) | [COMMUNITY] S:MSCLASSICCOM-ROADMAP, S:MSQUEST-ROADMAP |
| **Night Lord (4th)** | — | Not in game; no roadmap date. | [COMMUNITY] S:TEAM-PROG; no source gives a date |
→ Market implication: Hermit/NL-only gear and skills (Flash Jump, Avenger, Shadow Partner, Shadow Meso, Alchemist) have **no current utility**; speculation only. [COMMUNITY]

## Skills (MSCW values differ from old GMS) — all [COMMUNITY] via S:TEAM-PROG (MS-Classic class pages, MesoLens), not re-fetched by KB builder
- Lucky Seven (max 20): 2 stars × 140% at max, 16 MP, LUK-based (old GMS 150%; closed test 120%).
- Nimble Body (15): +15 ACC/+15 Avoid at max. Keen Eyes (15): +range. Disorder 3 → Dark Sight prerequisite.
- Claw Mastery (20): mastery + **+20 Attack Power + 25% chance to recover stars** (old GMS: +star capacity).
- Critical Throw (30): **+15% crit rate, +35% crit dmg** at max (old GMS 50%/+100%) — because gloves/earrings/claws carry crit natively in MSCW.
- Critical Recovery (20, **new**, replaces Agile Recovery): on crit recover 10% HP & MP, 30 s lockout.
- Drain (30): 240% dmg, 12% chance absorb 15% as HP (needs Critical Recovery 3).
- Claw Booster (20): +2 speed stages even at Lv 1 (duration 100 s → 300 s).
- Haste (20).

## SP order (consensus) — [COMMUNITY]
1st job (61 SP by Lv 30): Lucky Seven 20 → Nimble Body 15 → Keen Eyes 15 → Disorder 3 → Dark Sight 8; Double Stab 0. (S:TEAM-PROG; MS-Classic)
2nd job (121 SP by Lv 70; 140 needed to max all → 19 short):
- Lv 30–32: Haste 1, Claw Mastery → 5, Claw Booster 1; Lv 33–37: Claw Mastery 20; Lv 38–47: Critical Throw 30. (S:TEAM-PROG; MS-Classic, MesoLens)
- Lv 48–70 Plan A: Haste 20 → Claw Booster 9 → Critical Recovery 20 → Booster 20 → Drain rest. Plan B: Critical Recovery 20 → Haste 20 → Drain 30. (S:TEAM-PROG)
- **RESOLVED 2026-11-26 (consensus):** Haste 1 (Lv 30) → Claw Mastery 3 (31) → Mastery 5 + Booster 1 (32) → **Claw Mastery 20 by 37 → Critical Throw 30 by 47** → Haste 20 (48–54) → Booster 9 → Critical Recovery 20 → Booster 20 → Drain 11. Agreeing sources: S:MEOWDB-ASSASSIN (exact level table, upd 2026-11-22), MS-Classic assassin guide, MesoLens, games.gg, mapleclassic.guide, Reddit r/MSClassicWorld build thread (2026-10-15 comment) [all COMMUNITY]. Reason: Mastery's +20 Attack Power raises the *minimum* hit (1–2-shot breakpoints); avg output of the two is close by Lv 40.
  - Minority/variant: S:METAROAD-ASSASSIN (CBT-VOD based) Haste-max before Mastery; games.gg/mapleclassic.guide call Haste-earlier valid for mobility/party play; MeowDB "Critical Recovery early" meso-saver variant (CT 10 → CR 20 by 47 → CT 30 by 54) saves potion mesos from Lv 45.
  - Note: Claw Mastery does **not** narrow Lucky Seven's range (L7 uses fixed 50% mastery). Star retrieval: 5% at Lv1, 9% Lv5, 25% Lv20. [COMMUNITY] S:MEOWDB-ASSASSIN, games.gg
  - Drain at Lv 11: 200% dmg, 5% chance absorb 8%, 18 MP (max: 240%/12%/15%, 28 MP). Haste max: party +30 Speed / +10 Jump, 300 s (old GMS +40/+20). [COMMUNITY] S:MEOWDB-ASSASSIN

## AP — [COMMUNITY]
- S:TEAM-PROG: STR 4 / INT 4; total DEX = claw's DEX requirement; rest LUK.
- **RESOLVED (consensus):** total DEX (base + gear) = next claw's level; everything else LUK; claws need DEX = level, thief armor never needs more. MeowDB AP table: base DEX/LUK 30/132 at 30 → DEX 35 at 35 → DEX 45 at 49–50 (+5 gear DEX = 50 for Slain) → DEX 67 at 70 (+3 gear) / LUK 295. [COMMUNITY] S:MEOWDB-ASSASSIN, MS-Classic. Metaroad's "4 LUK : 1 DEX" is a rough average of the same idea, not a different rule.
- Claw DEX/LUK gates (Lv 30/35/40/50/60/70 → DEX 30/35/40/50/60/70): via S:TEAM-PROG — UNVERIFIED by KB builder.

## Key gear — see `items/equip-rolls-and-thief-gear.md`
- Throwing stars: star W.ATK adds to claw W.ATK; every star Lv 10, no stat req [COMMUNITY] S:METAROAD-ASSASSIN. **Shops sell only Subi (+15) and Wolbi (+17)**: Subi in Lith, Henesys, Ellinia, Perion, Kerning, Sleepywood, Florina; Wolbi from Max (Kerning Civic Center) after Kerning citizenship *Helpful Stranger* (1,000 mesos / 500). Higher stars are **drop-only**: Mokbi +19 (Jr. Wraith), Kumbi +21 (Drake, Lupin), Tobi +23 (Dark Stone Golem), Steely +25 (Red Drake, Tauromacis), Ilbi +27 (Mushmom), Hwabi +29 (source not given). Wooden Top +19/800 (Dark Axe Stump, Stumpy), Icicle +21/800 (Cold Eye). Stack sizes: Subi/Wolbi 500, Mokbi/Kumbi 700, Tobi/Steely 1,000, Ilbi/Hwabi 800. Recharge 0.3–1.0 meso/star. [COMMUNITY] S:MEOWDB-ASSASSIN → **merch: Ilbi/Steely/Tobi supply is drop-limited.**
- Claw progression (MeowDB default): 30 Steel Guards 22 W.ATK (30 DEX/65 LUK) → 35 Bronze Guardian 25 (35/75) → 50 Steel Slain 34 (50/105) → keep to 70 (Black Scarab 47, 70/145, mostly unavailable until Ossyria). Craftable: Adamantium Guards 23 (+1% crit dmg, Weaponcrafting 6), Dark Guardian 26 (+1% crit dmg, Weaponcrafting 7). Slain variants all 34 W.ATK: Blood +1 ACC, Sapphire +1% crit dmg, Dark +1% crit rate; scrolled Steel Slain with more W.ATK beats clean Sapphire. [COMMUNITY] S:MEOWDB-ASSASSIN. (Lv 40 Avarice line exists — Steel Avarice drop, Blood/Adamantium/Dark Avarice craft [OFFICIAL] S:NX-48255 — but MeowDB's default path skips it.)
- Gloves: **Attack beats Crit Rate** at every scroll grade for Assassins (5× Lesser Attack +5 W.ATK > +5% crit). [COMMUNITY] S:MEOWDB-ASSASSIN; consistent with S:TEAM-PROG.
- Female-only Lv 35 Dark Avenger overall (+6 LUK, 10 slots) → +16 LUK with 10 Lesser Overall LUK vs Sauna Robe +11. Male Assassins: Blue Sauna Robe (Lv 30, Mr. Wetbottom's Secret Book chain from Lv 32) or top+pants. [COMMUNITY] S:MEOWDB-ASSASSIN
- Accuracy capes: Lv 46 Green Icarus Cape (+2 DEX, +3 ACC), Lv 50 Green Napoleon (+3 DEX, +4 ACC). [COMMUNITY] S:MEOWDB-ASSASSIN
- Potions value (per meso): Red Potion 50 = 100 HP; Orange (fruit, not Orange Potion) 50 = 50 MP; Lemon 150 = 150 MP; avoid White (350/500 HP) & Blue (220/200 MP). [COMMUNITY] S:MEOWDB-ASSASSIN
- New in Nov 17 Forgotten Hollow update weapons usable by Thieves: Bamboo Sword (Lv 45, 1H sword, W/T), Green Paint Brush (Lv 45 axe, W/T), Yellow/White/Indigo Mop (Lv 45 polearm, W/B/T), **Sai** (Lv 50 dagger, W/T, STR 45 LUK 100, Very Fast, +67 W.ATK) — none are claws. [OFFICIAL] S:NX-48255
- Crafting Lv 9 (Weapon Crafting): **Blood Avarice, Adamantium Avarice, Dark Avarice** (Lv 40 claws). [OFFICIAL] S:NX-48255
