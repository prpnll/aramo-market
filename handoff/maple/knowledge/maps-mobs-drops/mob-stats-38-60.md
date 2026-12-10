# Mob stats for Lv 38–60 training (HP / DEF / EXP / avoid / ACC gate) — added 2026-11-26 17:50 CET
Source: [COMMUNITY] MeowDB monster pages (meowdb.com/msclassic/monsters/<id>, launch+Nov 18/24 patch values, accessed 2026-11-26); FH spawn counts [COMMUNITY] gms-hub.com/en/forgotten-hollow (upd 2026-11-19) + MeowDB map pages. "ACC@38/40/45" = ACC to never miss, **derived** from MeowDB's same-level figure scaled by (255+10L)/255, L=max(0,mobLv-yourLv); matches MeowDB's own published Lv columns within ±1 (Wraith 145 @38, Lorang 79, Aqumander 106 @38). Aramo ACC ≈ 87 @38 / 88 @39-40 / 91 @45 / 93 @50 with current stats (formula below).
| Mob | Lv | HP | EXP | P.DEF | M.DEF | Avoid | ACC same-lv | @38 | @40 | @45 | EXP/1k HP | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Lupin | 37 | 1,336 | 75 | 5 | 20 | 27 | 89 | 89 | 89 | 89 | 56.1 | ranged shot 125% (300px, 5s); P.DEF 0→5 Nov 18 |
| Lorang | 38 | 1,714 | 78 | 10 | 10 | 24 | 79 | 79 | 79 | 79 | 45.5 | P.DEF 20→10 Nov 24 [OFFICIAL v2.1.0]; lightning weak |
| Glowshroom | 39 | 1,377 | 82 | 15 | 5 | 25 | 82 | 85 | 82 | 82 | 59.5 | no element; slow, stays on floor; P.DEF 10→15 Nov 18 |
| Raffle | 40 | 1,722 | 85 | 20 | 10 | 25 | 82 | 89 | 82 | 82 | 49.4 | fire weak/ice strong; jumps; P.DEF 10→20 Nov 18 |
| Cold Eye | 40 | 1,894 | 85 | 10 | 20 | 25 | 82 | 89 | 82 | 82 | 44.9 | fire weak |
| Zombie Lupin | 41 | 1,774 | 89 | 5 | 20 | 29 | 95 | 106 | 99 | 95 | 50.2 | M.DMG 242 ranged (200px, 3s); holy weak |
| Golden Stirge | 42 | 1,278 | 93 | 15 | 15 | 29 | 95 | 110 | 103 | 95 | 72.8 | flies; Forbidden Entrance only 3 |
| Aqumander | 43 | 2,069 | 98 | 20 | 10 | 27 | 89 | 106* | 100 | 89 | 47.4 | *MeowDB direct; lightning weak/ice strong |
| Echopus | 45 | 2,163 | 107 | 10 | 20 | 28 | 92 | 117 | 110 | 92 | 49.5 | |
| Rafflesia | 47 | 2,285 | 117 | 20 | 10 | 29 | 95 | 129 | 121 | 103 | 51.2 | poison/ice strong |
| Wraith | 48 | 2,350 | 122 | 30 | 0 | 32 | 104 | 145* | 137 | 116 | 51.9 | *MeowDB direct; regen 50 HP/tick; undead |
| Duskmander | 50 | 2,682 | 133 | 10 | 20 | 30 | 98 | 144 | 137 | 117 | 49.6 | ice weak |
| Myewood | 54 | 3,924 | 160 | 20 | 10 | 29 | 95 | 155 | 147 | 129 | 40.8 | ranged shot; knockback 825 |
| Rotten Mushroom | 56 | 3,520 | 183 | 20 | 5 | 34 | 111 | 190 | 181 | 159 | 52.0 | undead |
| Sporewood | 59 | 4,834 | 201 | 0 | 0 | ? | 104 | – | – | – | 41.6 | gms-hub DEF; avoid not fetched |
Curse Eye (Lv33, HP 1,001, EXP 63, FE III ×11) [COMMUNITY MeowDB map 010006060]: avoid/ACC not fetched → gaps.md. Wraith drops list = OSMLib reference only ("not seen in Classic yet").
Note: gms-hub's DEF values (Glowshroom 10, Raffle 10) are PRE-Nov-18-patch; MeowDB's post-patch values used above.

## Spawn layouts (count = spawn points; "up solo" = MeowDB model capacity)
| Map | Spawns | Mobs | Notes |
|---|---|---|---|
| Monkey Forest I (Hidden St, 10002021) | 23 (≈21 up solo, mob rate 0.9x) | Lupin ×14, Green Mushroom (Lv14, 26 EXP) ×9 | Route: Ellinia → Field South of Ellinia (far-left portal) → Forest of Wisdom → hidden portal upper-left (press Up) = 3 maps [COMMUNITY henesys.gg, mesoscout, dhkang.com, MeowDB; 2026-11-26]. EXP/clear 1,284 (henesys.gg). Pots: Ellinia Dept Store 4 portals (MeowDB grind guide) |
| Monkey Forest II (Victoria Rd) | 35 | Zombie Lupin ×25, Lupin ×10 | mob rate 0.8x |
| Tree Dungeon Monkey Forest I / II | 31 / 30 | Zombie Lupin ×26 + Curse Eye | |
| A Look-Out Shed Around the Beach | 63 | Lorang ×36, Lupin ×27 (Lupin point has 1m+ timer in MeowDB table) | 1 portal to pots (Florina Beach) |
| Lorang Lorang | 40 | Lorang ×35, Lupin ×5 | mob rate 0.7x; "slightly smaller, quieter when main spot packed" (MeowDB) |
| Forgotten Entrance III | 44 (≈26 up solo, 0.8x) | Glowshroom ×19, Raffle ×14, Curse Eye ×11 | EXP/clear 3,441 (gms-hub); 6 portals to pots (Ellinia); east portal → Tree Tunnel N of Ellinia |
| Forgotten Entrance II | 35 | Raffle ×14, Glowshroom ×13, Lupin ×8 | covers Lupin + Glowshroom + Raffle quest items in one map |
| Forgotten Dungeon Tunnel | 28 | Glowshroom 12, Raffle 12, Curse Eye 4 | bottom portal of Sleepy Dungeon V leads here |
| The Faded Canopy | 25–35 (sources differ) | Glowshroom, Raffle, Echopus ×7–12 | |
| Primeval Forest I | 20–23 | Aqumander 9, Echopus 6, Glowshroom 5–8 | next to FH town |
| Collision of Ice and Fire (hidden) | 33 | Aqumander 15, Glowshroom 11, Rafflesia 7 | from Lv 43 |
| Hanging Gardens of Rot | 69 | Aqumander 29, Glowshroom 21, Rafflesia 19 | MeowDB Aqumander/Glowshroom tables; EXP/hr 91K est (Lv46) |
| Forbidden Entrance | 32 | Rafflesia 13, Duskmander 12, Zombie Mushroom 4, Golden Stirge 3 | 3,576 EXP/clear |
| The End of Fleeting Light | 25–27 | Rafflesia 11–12, Aqumander 6–9, Duskmander 6–7 | |
| Perilous Descent II | 27–29 | Echopus 11, Duskmander 11, Zombie Mushroom 5 | |
| Line 2 <Area 2> | 107 | Wraith 57, Jr Wraith 32, Jr Necki 18 | needs 145 ACC @38 (≈104 @48+): not before ~Lv 47 |
| Another Path | 23 | Cold Eye ×23 (100%) | 89–111K logged Lv48; Cold Eye roots for Arwen |
| The Tunnel That Lost Light I / II | 52 / 47 | Cold Eye 32 / 25 | |
| Precipice of Darkness | 37 | Duskmander 9–14, Rotten Mushroom 6–15, Zombie Lupin 5–7 | 116–137K logged Lv59 |
| Dilapidated Tomb | 20–24 | Rotten Mushroom 13–14, Sporewood 3 | |
| Another Sanctuary (hidden) | 20–27 | Rotten Mushroom 10–15, Sporewood 7, Golden Stirge 2–3 | 116–158K logged Lv65 |
| Lingering Regret | 19–42 (sources differ) | Myewood 9–21, Echopus 7–16 | |
Crowding on Windia: **no per-map head-count source exists.** Reddit r/MSClassicWorld 2026-10-27 (u/No-Secretary-6871, 17 pts): Monkey Forest "great place… make sure you have a couple of minutes to cc, realize you don't have a place" = crowded [COMMUNITY]; Curse Eye tree map "solo map" (u/Cinoria); 2026-10-25: Florina Beach "super easy to find a party" (u/plastret); Fire Boar maps "so busy, IL mages have it on lock" (OP). Launch-week FH note: "every new map is busy; change channel" (MrShaco 2026-11-21).
