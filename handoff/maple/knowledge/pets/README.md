# Pets (MSCW) — 🟡 v0.3
Sources: [COMMUNITY] S:MEOWDB-PETS (https://meowdb.com/msclassic/pets), S:MEOWDB-PETFORMULA (https://meowdb.com/msclassic/formulas/pets), MeowDB Cash catalog API (accessed 2026-11-26). The catalog NX prices are the Cash Shop list prices shown by MeowDB (not market prices); verify in the Cash Shop.
## Availability
- **In the Cash Shop now** (per MeowDB): Brown Kitty, Brown Puppy, Pink Bunny, Black Kitty, White Bunny (30-day lifespan), Black Pig (30 days). The other ~27 species are "not sold right now" (Mini Kargo, Husky, Panda, Dino Boy/Girl, Maple Snail, Monkey, White Tiger, Elephant, Dasher, Robot, Mini Yeti, Turkey, Penguin, Black Bunny, Porcupine, Jr. Reaper, Snowman, Orange Tiger, Skunk, Kino, Gorilla Robo, Crys.Rudolph, Toucan, White Duck, Golden Pig).
- **Free Snail** (5 h lifespan, cannot be revived, built-in Auto HP + Auto MP): Day 1 reward of check-in events The Journey Begins (Oct 21–Nov 18) and **The New Journey Begins (Nov 18 → Dec 16, 2026)**. Accept it from Maple Administrator at Lv 10+ and hand in 30 Maple Leaves; once per world; **untradable**; expires 2026-12-16 15:59 PST = 2026-12-17 00:59 CET. [COMMUNITY] S:MEOWDB-PETS; event [OFFICIAL] S:NX-48552 (per MeowDB "event details from Nexon").
- Lifespans: mostly 30 or 90 days; Husky 7 d, Panda and Dino Boy 3 d. **Water of Life** adds 30 days to an expired pet (not the Snail).
## Cash items (MeowDB catalog)
| Item | Status | NX |
|---|---|---|
| Brown Kitty | on sale | 3500 |
| Pink Bunny | on sale | 3500 |
| Husky | not on sale | 100 |
| Snail | not on sale | ? |
| Pet Name Tag | on sale | 1800 |
| Water of Life | on sale | 2000 |
| Brown Puppy | on sale | 3500 |
| Mini Kargo | not on sale | ? |
| Black Kitty | on sale | 3500 |
| White Bunny | on sale | 3500 |
| Black Pig | on sale | 3500 |
| Panda | not on sale | ? |
| Dino Boy | not on sale | ? |
| Dino Girl | not on sale | ? |
| Maple Snail | not on sale | ? |
| Monkey | not on sale | ? |
| White Tiger | not on sale | ? |
| Elephant | not on sale | ? |
| Dasher | not on sale | ? |
| Robot | not on sale | ? |
| Mini Yeti | not on sale | ? |
| Turkey | not on sale | ? |
| Penguin | not on sale | ? |
| Black Bunny | not on sale | ? |
| Husky (Alt) | not on sale | ? |
| Porcupine | not on sale | ? |
| Jr. Reaper | not on sale | ? |
| Snowman | not on sale | ? |
| Orange Tiger | not on sale | ? |
| Skunk | not on sale | ? |
| Kino | not on sale | ? |
| Gorilla Robo | not on sale | ? |
| Crys.Rudolph | not on sale | ? |
| Toucan | not on sale | ? |
| White Duck | not on sale | ? |
| Golden Pig | not on sale | ? |
| Snail (Alt) | not on sale | ? |
| Snail | not on sale | ? |
| Auto HP Potion Skill / Auto MP Potion Skill | on sale | 2,500 each |
| Auto Move Skill / Expanded Auto Move Skill | on sale | 3,000 each |
## Looting (auto-loot rules)
- **Pets pick up mesos and items with no skill needed.** Pickup box ±25 px horizontal, 50 px up / 10 px down. They follow ownership rules: free drops, plus drops owned by you or your party. A failed grab retries the same drop after 3 s. [COMMUNITY] S:MEOWDB-PETFORMULA
- **Without Auto Move** a pet only grabs what it walks past. **Auto Move**: walks to the nearest drop within ±125 px (Expanded: ±275 px). [COMMUNITY] S:MEOWDB-PETFORMULA
- Oct 15 fix: pets looting stackable Etc items incorrectly [OFFICIAL] S:NX-46523 (via S:TEAM-NEWS). Debt-System accounts can't pick up other players' drops (since v1.1.0) [COMMUNITY] S:FULLBOOSTS-FM.
- Drop-trading risk: "a friend's pet loots both" [COMMUNITY] S:FULLBOOSTS-FM.
## Auto HP / MP
Drinks when HP after a hit < HP-warning × 5%; uses the potion set in the Equipment window (Deco tab); ≥0.2 s between potions; warns below 31 potions left. One summoned pet with the skill is enough. [COMMUNITY] S:MEOWDB-PETFORMULA
## Commands, closeness, food
- Type `<pet name> <command>`. Obey chance by pet level band (1–9 / 10–19 / 20–29 / 30): sit, bad/no, stupid/dummy 30/45/60/75% (+1 closeness); poop 30% flat; talk/chat/say –/50/65/80% (+2); cutie –/20/35/50% (+2); up/stand/rise –/–/30/40% (+3); iloveyou 30/40/50/60% (+1). The pet must stand still and ignores commands in combat stance. Pets learn slang at Lv 15. [COMMUNITY] S:MEOWDB-PETFORMULA
- Levels: max 30 at 30,000 closeness (Lv 10 = 287, Lv 20 = 5,542). These are original-GMS values, not checked in MSCW. MeowDB estimates ~12–33k commands to reach Lv 30, depending on species.
- **Pet Food**: +30 fullness (max 100). Feeding at ≤75 fullness gives +1 closeness; at 100 it gives −1. Each hunger tick removes HungerRate (1–5 by species). At ≤5 fullness the pet goes home. The tick interval in MSCW is unknown. NPC price **35 mesos** in most towns (30 at Henesys pet merchant Doofus, 40 at Florina). Citizenship discount applies to pet food. [COMMUNITY] S:MEOWDB-SHOPS, S:MEOWDB-CITIZEN
- Pet Equip scrolls (Speed, Jump) exist; Lesser drops from mobs only. See scrolls/scroll-list-full.md.
