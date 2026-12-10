# Common merch equips: stats, roll ranges, grades, scroll strategy
Sources: item stats and requirements [COMMUNITY] S:TEAM-MEOWDB (`/workspace/maple/meowdb/equips.json`, built 2026-11-26 01:04 CET from NiaDB + MapleClassic Wiki; referenced, not copied wholesale). Voted drops [COMMUNITY] S:MEOWDB-DROPS (`/msclassic/api/drops?itemId=`, accessed 2026-11-26; community-voted, rates unknown). Trade popularity [COMMUNITY] S:METACW ("Most sold equipment, last 30 days", accessed 2026-11-26): 1 Emerald Earrings 13,015 sold · 2 Blue Sauna Robe 9,012 · 3 Dark Pilfer 5,376 · 4 Blue Starlight 5,166 · 5 Squishy Shoes 4,801 · 6 Weighted Earrings 4,708 · 7 Blue Arten 4,230. Volumes only; **no prices in the KB**. Most-traded overall is **Orange Potion** (34,750 trades), then White Potion, Iron Ore, Leather, Blue Potion, Cursed Doll.

## Definitions (how to grade a roll)
- **clean** = never scrolled, all original slots. A market listing's "slots" is the *remaining* count (S:TEAM-MEOWDB).
- **average** = the listed clean stat. **Range** = avg ± min(ceil(10% × avg), 5) (team formula S:TEAM-MEOWDB; validated by observed edge rolls on Fairy Wand and Dark Guise). CONFLICT: mesos.guide says W.ATK −4/+5 (items/equip-rolls-and-thief-gear.md).
- **Grades (derived from the range; KB convention, not a game term):** *below average* < avg · *average* = avg · *good* = avg+1 … max−1 · **godly** = range max on the key stat ("god roll" = top-end base stats, S:MEOWDB-GLOSSARY). Where dev = 1 (e.g. LUK 4 → 3–5), +1 already is godly.
- Key stat by slot: weapon W.ATK (wand M.ATK); claw W.ATK; hat/overall/gloves = class stat or LUK/INT; earrings = crit dmg / MDEF; shoes = all four stats on Squishy; capes = DEX/ACC.
- Gloves have no base W.ATK, and hats/tops/bottoms/shoes have no stat scrolls, so a class stat on those slots is always a base roll (scrolls/scroll-system.md).

## metacw top-traded (last 30 d, 2026-11-26)
| Item | Slot | Lv / job / reqs | Slots | Clean avg → range (min–max) | Sources (MeowDB flags) · voted drops |
|---|---|---|---|---|---|
| Emerald Earrings | Earring | 30 / any / — | 5 | CRITDAMAGE 2 (1–3); MDEF 27 (24–30) | mob,box · Wraith (Lv 48) |
| Blue Sauna Robe | Overall | 30 / any / — | 10 | WDEF 75 (70–80); STR 1 (0–2); DEX 1 (0–2); INT 1 (0–2); LUK 1 (0–2); HP 10 (9–11); MP 10 (9–11) | quest · — |
| Dark Pilfer | Hat | 40 / Thief / DEX 25 LUK 60 | 7 | WDEF 33 (29–37); LUK 4 (3–5) | mob,quest · Drake (Lv 50) |
| Blue Starlight | Overall | 40 / Mage / INT 70 LUK 30 | 10 | WDEF 57 (52–62); MDEF 66 (61–71); INT 8 (7–9) | mob · Cold Eye (Lv 40) |
| Squishy Shoes | Shoes | 28 / any / — | 5 | WDEF 18 (16–20); MDEF 7 (6–8); STR 1 (0–2); DEX 1 (0–2); INT 1 (0–2); LUK 1 (0–2) | mob · King Slime (Lv 32) |
| Weighted Earrings | Earring | 20 / any / — | 5 | MDEF 22 (19–25); AVOID 1 (0–2) | npc,mob,quest · Zombie Mushroom (Lv 24), Wild Boar (Lv 25), Evil Eye (Lv 27) |
| Blue Arten | Gloves | 40 / Mage / INT 70 LUK 30 | 5 | CRITRATE 2 (1–3); WDEF 8 (7–9); MDEF 10 (9–11); INT 4 (3–5) | craft · — |

## Thief — claws
| Item | Slot | Lv / job / reqs | Slots | Clean avg → range (min–max) | Sources (MeowDB flags) · voted drops |
|---|---|---|---|---|---|
| Steel Guards | Claw | 30 / Thief / DEX 30 LUK 65 | 7 | WATK 22 (19–25) | mob,craft · Iron Hog (Lv 28) |
| Adamantium Guards | Claw | 30 / Thief / DEX 30 LUK 65 | 7 | WATK 23 (20–26); CRITDAMAGE 1 (0–2) | craft · — |
| Bronze Guardian | Claw | 35 / Thief / DEX 35 LUK 75 | 7 | WATK 25 (22–28) | mob,craft · Jr. Boogie 1 (Lv 35), Jr. Boogie 2 (Lv 35), Evil Eye (Lv 27) |
| Silver Guardian | Claw | 35 / Thief / DEX 35 LUK 75 | 7 | WATK 26 (23–29); CRITRATE 1 (0–2) | craft · — |
| Dark Guardian | Claw | 35 / Thief / DEX 35 LUK 75 | 7 | WATK 26 (23–29); CRITDAMAGE 1 (0–2) | craft · — |
| Steel Avarice | Claw | 40 / Thief / DEX 40 LUK 85 | 7 | WATK 28 (25–31) | mob,craft · Aqumander (Lv 43) |
| Blood Avarice | Claw | 40 / Thief / DEX 40 LUK 85 | 7 | WATK 29 (26–32); ACC 1 (0–2) | mob,craft · Raffle (Lv 40, Classic-confirmed, no rate); Zombie Lupin (Lv 41, ref 0.006%) [corrected 2026-12-09 18:45 CET, S:MAPLELANDHUB-AVARICE] |
| Adamantium Avarice | Claw | 40 / Thief / DEX 40 LUK 85 | 7 | WATK 29 (26–32); CRITRATE 1 (0–2) | craft · — |
| Dark Avarice | Claw | 40 / Thief / DEX 40 LUK 85 | 7 | WATK 29 (26–32); CRITDAMAGE 1 (0–2) | craft · — |
| Steel Slain | Claw | 50 / Thief / DEX 50 LUK 105 | 7 | WATK 34 (30–38) | mob · Stone Golem (Lv 56), Myewood (Lv 54), Sporewood (Lv 59) |
| Blood Slain | Claw | 50 / Thief / DEX 50 LUK 105 | 7 | WATK 34 (30–38); ACC 1 (0–2) |  · — |
| Sapphire Slain | Claw | 50 / Thief / DEX 50 LUK 105 | 7 | WATK 34 (30–38); CRITDAMAGE 1 (0–2) |  · — |
| Dark Slain | Claw | 50 / Thief / DEX 50 LUK 105 | 7 | WATK 34 (30–38); CRITRATE 1 (0–2) |  · — |

## Thief — daggers
| Item | Slot | Lv / job / reqs | Slots | Clean avg → range (min–max) | Sources (MeowDB flags) · voted drops |
|---|---|---|---|---|---|
| Stinger | Dagger | 22 / Warrior/Thief / STR 17 LUK 44 | 7 | WATK 39 (35–43) | npc,mob · Jr. Necki (Lv 21), Ligator (Lv 31) |
| Korean Fan | Dagger | 40 / any / LUK 70 | 7 | WATK 55 (50–60); ACC 1 (0–2); AVOID 1 (0–2) | mob · Lorang (Lv 38) |
| Sai | Dagger | 50 / Warrior/Thief / STR 45 LUK 100 | 7 | WATK 67 (62–72) | mob · Duskmander (Lv 50) |
| Serpent's Coil | Dagger | 60 / Warrior/Thief / STR 55 LUK 120 | 7 | WATK 77 (72–82) |  · — |

## Thief — armor & accessories
| Item | Slot | Lv / job / reqs | Slots | Clean avg → range (min–max) | Sources (MeowDB flags) · voted drops |
|---|---|---|---|---|---|
| Blue Pilfer | Hat | 40 / Thief / DEX 25 LUK 60 | 7 | WDEF 33 (29–37); MP 40 (36–44) | mob · Aqumander (Lv 43), Skeledog (Lv 44) |
| Dark Avenger | Overall | 35 / Thief / DEX 25 LUK 60 | 10 | WDEF 83 (78–88); LUK 6 (5–7); HP 5 (4–6) | mob · Duskmander (Lv 50) |
| Red Sauna Robe | Overall | 30 / any / — | 10 | WDEF 75 (70–80); STR 1 (0–2); DEX 1 (0–2); INT 1 (0–2); LUK 1 (0–2); HP 10 (9–11); MP 10 (9–11) | quest · — |
| Blue Calas | Overall | 50 / Mage / INT 90 LUK 40 | 10 | WDEF 68 (63–73); MDEF 77 (72–82); INT 10 (9–11) | mob · Echopus (Lv 45) |
| Green Icarus Cape | Cape | 46 / any / — | 5 | WDEF 21 (18–24); MDEF 9 (8–10); DEX 2 (1–3); ACC 3 (2–4) | quest · — |
| Green Napoleon | Cape | 50 / any / — | 5 | WDEF 22 (19–25); DEX 3 (2–4); ACC 4 (3–5) | quest · — |
| Faded Maple Leaf Earrings | Earring | 28 / any / — | 5 | CRITDAMAGE 1 (0–2); MDEF 26 (23–29); MP 8 (7–9) | quest · — |
| Pink-Flowered Earrings | Earring | 60 / any / — | 5 | CRITDAMAGE 5 (4–6); MDEF 44 (39–49) | quest · — |

## Other classes — popular
| Item | Slot | Lv / job / reqs | Slots | Clean avg → range (min–max) | Sources (MeowDB flags) · voted drops |
|---|---|---|---|---|---|
| Fairy Wand | Wand | 40 / Mage / INT 80 LUK 30 | 7 | WATK 48 (43–53); MATK 69 (64–74) | mob,craft · Mushmom (Lv 40) |
| Cromi | Wand | 50 / Mage / INT 100 LUK 40 | 7 | WATK 58 (53–63); MATK 83 (78–88) | mob · Malady (Lv 55), Myewood (Lv 54) |
| Gold Arbion | Gloves | 35 / Thief / DEX 25 LUK 60 | 5 | CRITRATE 2 (1–3); WDEF 16 (14–18); LUK 3 (2–4); HP 5 (4–6) | craft · — |
| Vaulter 2000 | Bow | 40 / Bowman / STR 40 DEX 85 | 7 | WATK 60 (55–65); KNOCKBACK 20 (18–22) | mob,craft · Raffle (Lv 40) |
| Olympus | Bow | 50 / Bowman / STR 50 DEX 105 | 7 | WATK 70 (65–75); KNOCKBACK 20 (18–22) | mob · Echopus (Lv 45), Wild Kargo (Lv 62) |
| Heckler | Crossbow | 40 / Bowman / STR 30 DEX 85 | 7 | WATK 59 (54–64); KNOCKBACK 30 (27–33) | mob,craft · Zombie Lupin (Lv 41) |
| Rower | Crossbow | 50 / Bowman / STR 40 DEX 105 | 7 | WATK 72 (67–77); KNOCKBACK 30 (27–33) | mob · Clang (Lv 49), Sporewood (Lv 59) |
| Silver Crow | Crossbow | 45 / Bowman / STR 35 DEX 95 | 7 | WATK 67 (62–72); KNOCKBACK 30 (27–33) | mob,craft · Rotten Mushroom (Lv 56), Fairy 3 (Lv 29) |
| Lion's Fang | Two-Handed Sword | 50 / Warrior / STR 105 DEX 50 | 7 | WATK 73 (68–78) | mob · Sporewood (Lv 59) |
| Red Whip | One-Handed Sword | 35 / any / — | 7 | WATK 52 (47–57); SPEED 15 (13–17) | mob · Wraith (Lv 48) |
| Bamboo Sword | One-Handed Sword | 45 / Warrior/Thief / STR 90 DEX 40 | 7 | WATK 60 (55–65); ACC 1 (0–2) | mob · Raffle (Lv 40) |
| Sledgehammer | Two-Handed Blunt Weapon | 35 / Warrior / STR 75 DEX 35 | 7 | WATK 60 (55–65) | mob,craft · Iron Hog (Lv 28) |
| Serpent's Tongue | Spear | 50 / Warrior / STR 105 DEX 50 | 7 | WATK 69 (64–74) | mob · Mummydog (Lv 47), Tauromacis (Lv 70), Skeleton Soldier (Lv 57), #9910007 (Lv 0) |
| The Nine Dragons | Polearm | 50 / Warrior / STR 105 DEX 50 | 7 | WATK 75 (70–80) | mob · Officer Skeleton (Lv 63), Tauromacis (Lv 70) |
| Pan Lid | Shield | 10 / any / — | 7 | WDEF 44 (39–49) | mob · Green Mushroom (Lv 14), Star Pixie (Lv 35) |
| Moon Bunny Hat (Alt) (Moon Bunny PQ) | Hat | 15 / any / — | 7 | MDEF 22 (19–25); MP 15 (13–17) |  · — |
| Beige Umbrella | One-Handed Sword | 45 / any / — | 7 | WATK 59 (54–64); MATK 61 (56–66) | craft · — |

## Scroll strategy by slot (MSCW tiers)
Sources: [COMMUNITY] S:METACW-SCROLL (calc + game data), S:MSC-SCROLLTIERS, S:TEAM-PROG. Expected values: Intermediate 1.2 per slot > Lesser 1.0 > Chaos 0.4–0.5 > Greater 0.3–0.4; for HP/MP, Lesser +10 > Intermediate 9.
| Slot (slots) | Usual plan | Notes |
|---|---|---|
| Weapon / claw (7) | Claw/Weapon Attack **Intermediate** (avg +8.4 vs +7 Lesser; 71% chance to beat +7, 2.8% chance of +14) | Lesser at El Moth (30k/60k) is the safe floor. Chaos: a full 7-slot run survives 1.5%. "Scroll attack first": at Lv 50, 1 W.ATK ≈ 4 main stat. |
| Gloves (5) | Gloves Attack Inter or Lesser (Lesser at Guardian of the Village); mages Gloves M.ATK | Thief gloves: Attack > Crit Rate (S:MEOWDB-ASSASSIN). Blue Arten / Gold Arbion carry base crit 2 and INT/LUK. |
| Earrings (5) | Main stat (Earring LUK etc.: Lesser craft Arcforge 8; Inter from drops) or Crit Damage | Emerald Earrings: base crit dmg 2 (1–3), MDEF 27; popular low-level stat base. |
| Overall (10) | Overall stat Lesser ×10 = guaranteed +10 main stat (Distinguished Citizen grade) | Dark Avenger (F, LUK 6) + 10 LUK = 16; Sauna Robes are 0–2 in all stats, so godly = 2/2/2/2. |
| Hat (7) | HP Lesser (+70, never fails) or Accuracy | Dark Pilfer key stat is LUK 4 (3–5); Blue Pilfer has MP 40 and no LUK. |
| Top/Bottom (7) | DEF Lesser (Town Resident grade) or HP Lesser | — |
| Shoes (5) | Speed/Jump (Arcforge 6) or Evasion Lesser (Tulcus) | Squishy Shoes: 1 (0–2) in each of STR/DEX/INT/LUK, so godly = 2/2/2/2. |
| Cape (5) | Cape stat Inter/Lesser (drop/quest only) or Accuracy | Green Icarus/Napoleon carry DEX + ACC. |
| Shield (7) | DEF or Accuracy | — |
To verify: per-item "slot fest" (+N) premiums are market data (Historian/Flip Scout), not KB.
