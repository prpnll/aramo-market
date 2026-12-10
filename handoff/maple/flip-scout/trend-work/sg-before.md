# Scroll-gamble lane — 2026-12-07 18:52 CET
Cash 12,114,027 (ledger_add summary: 12,114,027). Asks seen in the last 30 min. EXACT-COPY pricing (mesos.watch method, copied not scraped): every resale price comes only from sales of IDENTICAL copies (same slots left and the same value on every stat: STR/DEX/INT/LUK, ATT/MATK, WDEF/MDEF, HP/MP, ACC/AVOID, speed/jump, crit). Result PRICE uses a recent window only: 24h when exact n≥5, else 72h (n≥3 required; otherwise no price, unsellable). Older history (7d / 30d / back to Oct 30) is not the price: it firms up recent windows with n=3-6 (both medians shown; disagree by >15% → keep recent, flag DIVERGES, lower confidence) and estimates sell speed (SLOW = a recent price with <8 exact sales since Oct 30). Unknown slots = '? slots', unsellable. THIN = recent n<5 with no long-history support (older n≥5 and not DIVERGES). FALLING = SAME-ROLL: that exact copy's 24h median (n≥3) is more than 10% under that same copy's 7d median (n≥3). net(g)=g-floor(0.03g). Typo/bait asks (under 50% of the sold median, or of the next comparable ask when sales are thin) are excluded. Excluded items: 1472018 (Ryan 2026-12-05 17:45: take the steel slain off completely).
Scroll facts (knowledge/scrolls): Lesser 100%, Intermediate 60%, Greater 10% (item safe), Chaos 10% + 50% destroy on fail. MSCW has **no 30%/70% scrolls**; the 'Overall LUK 10%' is the Greater.

**Research rules (Ryan 2026-12-06 11:40):** result states with <3 recent exact sales are valued at 0.85x their same-roll median (n=1-2 since Oct 30) or, with no same-roll sale, 0.60x the scroll-math theory (clean copy + scroll spend per point), never full theory; plays with ≥25% of outcomes on states under 3 exact sales may spend over 250,000 (90% spend for 10% scrolls) only if still positive with those states at 0; then they are ranked on that stricter EV. Dirty asks (bait pairs ≥8x in one shop, rescan-low-then-high sellers, stack-price mismatches, lookalike names, manual/caution rows) are dropped. Ranked by expected profit per shop-slot-hour (slot time = asks ahead ÷ exact-copy sales/hour, min 15 min). Supply wall = live asks ≤ our list and the hours of sell-through they hold (THICK > 24 h). Break-even = smallest list whose store_net covers the spend. Last patch Tue 24 Nov 18:16 (Maint v2.1.0 (Black Sack ban lifted, Lorang/Clang changes)), 313 h ago: prices STABLE (>72 h). NEXT: 2026-12-09 Hearth and Hollow update (guilds, King Clang, Zelya PQ, Job  in ~1.2 d — trim stock before it; anything still listed then is re-priced 72 h later.

## Reference check: Blue Sauna Robe + Overall Armor LUK Scroll: Greater (10%, +3 LUK)
- Base (clean 10-slot LUK 1): ch 32 FM room 1 shop "sd", seller Sirangana, 99,999, last seen 18:26 CET (26 min ago)
- Scroll: ch 12 FM room 19 shop "gfa + other scrolls", seller xSlurpee, 50,000, last seen 18:41 CET (11 min ago)
- Pass → 9-slot LUK 4: 1,499,999 (24h n=8; 8.0/day recent, 3.87/day over 39d (n=150); 0 live asks)
- Fail → 9-slot LUK 1: 20,000 (24h n=53; 53.0/day recent, 27.46/day over 39d (n=1065); 7 live asks, cheapest 24,999)
- EV = 0.10×1,455,000 + 0.90×19,400 − (99,999 + 50,000) = 162,960 − 149,999 = **12,961 per attempt**
- At the 24h pass median (1,499,999, n=8): EV 12,961.
- Break-even pass sale ≈ 1,366,381 gross. Max buys: base 112,960, scroll 62,961.

## Positive-EV single attempts (25; 9 on solid comps, listed first, then by profit per slot-hour)
### 1. Blue Sauna Robe + Overall Armor LUK Scroll: Greater — EV **12,961** per attempt, **26,925/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 12.7/day; wall 0 ≤ list (0.0h); time to sell 1.9 h; break-even pass sale after 3% fee 1,366,381; stock cap 6
- Base (clean 10-slot, LUK 1): ch 32 FM room 1 shop "sd", seller Sirangana, 99,999, last seen 18:26 CET (26 min ago); clean comps median 100,000
- Scroll (10%): ch 12 FM room 19 shop "gfa + other scrolls", seller xSlurpee, 50,000, last seen 18:41 CET (11 min ago)
- Pass → 9-slot LUK 4: 1,499,999 (24h n=8; 8.0/day recent, 3.87/day over 39d (n=150); 0 live asks)
- Fail → 9-slot LUK 1: 20,000 (24h n=53; 53.0/day recent, 27.46/day over 39d (n=1065); 7 live asks, cheapest 24,999)
- Max buy: base 112,960 (live ≤ max: 1), scroll 62,961 (live ≤ max: 40). EV if priced 1 under the cheapest competing ask: 12,961
- p 10%, attempts per pass 10.0, expected bankroll 1,499,990, 90% bankroll 22×149,999 = 3,299,978
### 2. Blue Arten + Gloves Magic Attack Scroll: Greater — EV **21,877** per attempt, **14,752/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 2.0/day; wall 0 ≤ list (0.0h); time to sell 12.0 h; break-even pass sale after 3% fee 1,538,355; stock cap 1
- Base (clean 5-slot, MATK 0): ch 33 FM room 7 shop "ETC.", seller LoOkKruaD, 19,998, last seen 18:45 CET (6 min ago); clean comps median 20,399
- Scroll (10%): ch 12 FM room 6 shop "few things", seller Voldyy, 140,000, last seen 18:39 CET (13 min ago)
- Pass → 4-slot MATK 6: 1,763,888 (72h n=6; older 1,750,000 (7d n=13; agrees); 2.0/day recent, 1.31/day over 39d (n=51); 0 live asks)
- Fail → 4-slot MATK 0: 12,345 (24h n=82; 82.0/day recent, 88.05/day over 39d (n=3415); 3 live asks, cheapest 9,999)
- Max buy: base 41,875 (live ≤ max: 6), scroll 161,877 (live ≤ max: 14). EV if priced 1 under the cheapest competing ask: 21,877
- p 10%, attempts per pass 10.0, expected bankroll 1,599,980, 90% bankroll 22×159,998 = 3,519,956
### 3. Emerald Earrings + Earring STR Scroll: Greater — EV **15,330** per attempt, **9,315/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 2.3/day; wall 0 ≤ list (0.0h); time to sell 10.3 h; break-even pass sale after 3% fee 256,953; stock cap 1
- Base (clean 5-slot, STR 0): ch 18 FM room 5 shop "cheaper than last time", seller MrNobody, 6,800, last seen 18:41 CET (11 min ago); clean comps median 9,121
- Scroll (10%): ch 35 FM room 3 shop "Items", seller Brahma, 23,799, last seen 18:41 CET (11 min ago)
- Pass → 4-slot STR 3: 414,999 (72h n=7; 24h 350,000 n=3; 2.3/day recent, 0.46/day over 39d (n=18); 0 live asks)
- Fail → 4-slot STR 0: 6,500 (24h n=39; 39.0/day recent, 13.95/day over 39d (n=541); 4 live asks, cheapest 6,999)
- Max buy: base 22,130 (live ≤ max: 20), scroll 39,130 (live ≤ max: 14). EV if priced 1 under the cheapest competing ask: 15,330
- p 10%, attempts per pass 10.0, expected bankroll 305,990, 90% bankroll 22×30,599 = 673,178
### 4. Squishy Shoes + Shoes Speed Scroll: Greater — EV **9,675** per attempt, **3,527/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 2.0/day; wall 0 ≤ list (0.0h); time to sell 12.0 h; break-even pass sale after 3% fee 165,257; stock cap 1
- Base (clean 5-slot, SPEED 0): ch 23 FM room 13 shop "Overpriced", seller Pitufito, 19,999, last seen 18:24 CET (28 min ago); clean comps median 25,278
- Scroll (10%): ch 36 FM room 8 shop "stuffs and other stuffs", seller BenjiBai, 9,999, last seen 18:28 CET (24 min ago)
- Pass → 4-slot SPEED 3: 265,000 (72h n=6 SLOW conf=mid; older 265,000 (7d n=6; agrees); 2.0/day recent, 0.15/day over 39d (n=6); 0 live asks)
- Fail → 4-slot SPEED 0: 16,000 (24h n=19 FALLING; 24h 16,000 n=19 vs 7d 18,400 n=42; 19.0/day recent, 1.08/day over 39d (n=42); 0 live asks)
- Max buy: base 29,674 (live ≤ max: 3), scroll 19,674 (live ≤ max: 36). EV if priced 1 under the cheapest competing ask: 9,675
- p 10%, attempts per pass 10.0, expected bankroll 299,980, 90% bankroll 22×29,998 = 659,956
### 5. Emerald Earrings + Earring STR Scroll: Greater — EV **9,344** per attempt, **2,732/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 1.3/day; wall 0 ≤ list (0.0h); time to sell 18.0 h; break-even pass sale after 3% fee 268,670; stock cap 1
- Base (clean 5-slot, STR 0): ch 33 FM room 13 shop "Come", seller JohnnySinful, 7,500, last seen 18:26 CET (26 min ago); clean comps median 9,999
- Scroll (10%): ch 35 FM room 3 shop "Items", seller Brahma, 23,799, last seen 18:41 CET (11 min ago)
- Pass → 4-slot STR 3: 365,000 (72h n=4 SLOW conf=mid; older 360,000 (7d n=5; agrees); 1.3/day recent, 0.18/day over 39d (n=7); 0 live asks)
- Fail → 4-slot STR 0: 5,999 (24h n=15; 15.0/day recent, 5.16/day over 39d (n=200); 1 live asks, cheapest 7,000)
- Max buy: base 16,844 (live ≤ max: 5), scroll 33,143 (live ≤ max: 14). EV if priced 1 under the cheapest competing ask: 9,344
- p 10%, attempts per pass 10.0, expected bankroll 312,990, 90% bankroll 22×31,299 = 688,578
### 6. Work Gloves + Gloves Attack Scroll: Intermediate — EV **19,488** per attempt, **812/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 1.0/day; wall 0 ≤ list (0.0h); time to sell 24.0 h; break-even pass sale after 3% fee 3,266,515; stock cap 1
- Base (clean 5-slot, WATK 0): ch 36 FM room 2 shop "Scrolls, Pots", seller VectorSol, 1,500, last seen 18:28 CET (24 min ago); clean comps median 1,999
- Scroll (60%): ch 12 FM room 19 shop "gfa + other scrolls", seller xSlurpee, 1,900,000, last seen 18:41 CET (11 min ago)
- Pass → 4-slot WATK 2: 3,299,999 (72h n=3 conf=mid; older 3,055,556 (7d n=10; agrees); 1.0/day recent, 0.44/day over 39d (n=17); 0 live asks)
- Fail → 4-slot WATK 0: 999 (72h n=3 conf=mid; older 1,000 (7d n=15; agrees); 1.0/day recent, 1.08/day over 39d (n=42); 1 live asks, cheapest 3,999)
- Max buy: base 20,988 (live ≤ max: 34), scroll 1,919,488 (live ≤ max: 1). EV if priced 1 under the cheapest competing ask: 19,488
- p 60%, attempts per pass 1.7, expected bankroll 3,169,167, 90% bankroll 3×1,901,500 = 5,704,500
### 7. Stolen Fence + Shield Accuracy Scroll: Chaos — EV **2,210** per attempt, **767/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 3.3/day; wall 0 ≤ list (0.0h); time to sell 7.2 h; break-even pass sale after 3% fee 77,221; stock cap 1
- Base (clean 7-slot, ACC 0): ch 13 FM room 5 shop "bullshi", seller Shay2708, 3,800, last seen 18:35 CET (17 min ago); clean comps median 3,800
- Scroll (10%, 50% destroy on fail): ch 3 FM room 16 shop "Cheap Gloves", seller Bulgari, 5,000, last seen 18:24 CET (28 min ago)
- Pass → 6-slot ACC 4: 100,000 (72h n=10; 24h 100,000 n=3; 3.3/day recent, 0.28/day over 39d (n=11); 0 live asks)
- Fail → 6-slot ACC 0: 3,000 (72h n=15; 24h 3,000 n=3; 5.0/day recent, 0.41/day over 39d (n=16); 0 live asks)
- Max buy: base 6,010 (live ≤ max: 4), scroll 7,210 (live ≤ max: 6). EV if priced 1 under the cheapest competing ask: 2,210
- p 10%, attempts per pass 10.0, expected bankroll 88,000, 90% bankroll 22×8,800 = 193,600
### 8. Pan Lid + Shield DEF Scroll: Lesser — EV **6,401** per attempt, **622/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 2.3/day; wall 0 ≤ list (0.0h); time to sell 10.3 h; break-even pass sale after 3% fee 113,401; stock cap 1
- Base (clean 7-slot, WDEF 42): ch 6 FM room 1 shop "1", seller Sonday, 93,000, last seen 18:43 CET (9 min ago); clean comps median 90,000
- Scroll (100%): ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago)
- Pass → 6-slot WDEF 44: 119,999 (72h n=7; 24h 119,999 n=3; 2.3/day recent, 1.19/day over 39d (n=46); 0 live asks)
- Max buy: base 99,401 (live ≤ max: 3), scroll 23,400 (live ≤ max: 4). EV if priced 1 under the cheapest competing ask: 6,401
- p 100%, attempts per pass 1.0, expected bankroll 109,999, 90% bankroll 1×109,999 = 109,999
### 9. Work Gloves + Gloves Attack Scroll: Greater — EV **9,449** per attempt, **420/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 2.7/day; wall 0 ≤ list (0.0h); time to sell 9.0 h; break-even pass sale after 3% fee 8,377,587; stock cap 1
- Base (clean 5-slot, WATK 0): ch 36 FM room 2 shop "Scrolls, Pots", seller VectorSol, 1,500, last seen 18:28 CET (24 min ago); clean comps median 1,999
- Scroll (10%): ch 11 FM room 10 shop "priced to sell", seller Kimsie, 811,999, last seen 18:37 CET (15 min ago)
- Pass → 4-slot WATK 3: 8,475,000 (72h n=8; 24h 8,100,000 n=1; 2.7/day recent, 0.72/day over 39d (n=28); 1 live asks, cheapest 8,349,999)
- Fail → 4-slot WATK 0: 999 (72h n=3 conf=mid; older 1,000 (7d n=15; agrees); 1.0/day recent, 1.08/day over 39d (n=42); 1 live asks, cheapest 3,999)
- Max buy: base 10,949 (live ≤ max: 33), scroll 821,448 (live ≤ max: 1). EV if priced 1 under the cheapest competing ask: -2,676
- p 10%, attempts per pass 10.0, expected bankroll 8,134,990, 90% bankroll 22×813,499 = 17,896,978 **> cash**
### 10. Blue Jangoon Shoes + Shoes Speed Scroll: Greater — EV **12,682** per attempt, **3,750/slot-h** — THIN comps, verify by hand
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 1.0/day; wall 0 ≤ list (0.0h); time to sell 24.0 h; break-even pass sale after 3% fee 219,257; stock cap 1
- Base (clean 5-slot, SPEED 2): ch 6 FM room 6 shop "Shopee", seller alpacabling, 19,999, last seen 18:45 CET (6 min ago); clean comps median 19,500
- Scroll (10%): ch 36 FM room 8 shop "stuffs and other stuffs", seller BenjiBai, 9,999, last seen 18:28 CET (24 min ago)
- Pass → 4-slot SPEED 5: 349,999 (72h n=3 THIN SLOW conf=low; older 349,999 (7d n=3; agrees); 1.0/day recent, 0.08/day over 39d (n=3); 1 live asks, cheapest 333,333)
- Fail → 4-slot SPEED 2: 9,999 (24h n=12; 12.0/day recent, 1.78/day over 39d (n=69); 0 live asks)
- Max buy: base 32,681 (live ≤ max: 1), scroll 22,681 (live ≤ max: 38). EV if priced 1 under the cheapest competing ask: 11,065
- p 10%, attempts per pass 10.0, expected bankroll 299,980, 90% bankroll 22×29,998 = 659,956
### 11. Shinkita + Dagger Attack Scroll: Lesser — EV **129,718** per attempt, **1,533/slot-h** — THIN comps, verify by hand — MODEL-VALUED (100% of outcomes)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 0.3/day; wall 0 ≤ list (0.0h); time to sell 3.5 d; break-even pass sale after 3% fee 134,019; stock cap 1
- Base (clean 7-slot, WATK 67): ch 5 FM room 15 shop "88888", seller gentlemana, 99,999, last seen 18:35 CET (17 min ago); clean comps median 99,999
- Scroll (100%): ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago)
- Pass → 6-slot WATK 68: too few recent sales (72h n=2; 30d n=10, hist n=11) of this exact copy; valued 267,749 = same-roll n=11 x0.85
- Max buy: base 229,717 (live ≤ max: 1), scroll 159,718 (live ≤ max: 5). EV if priced 1 under the cheapest competing ask: 129,718
- p 100%, attempts per pass 1.0, expected bankroll 129,999, 90% bankroll 1×129,999 = 129,999
### 12. Bazlud + Dagger Attack Scroll: Lesser — EV **35,451** per attempt, **1,477/slot-h** — THIN comps, verify by hand — MODEL-VALUED (100% of outcomes)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 1.0/day; wall 0 ≤ list (0.0h); time to sell 24.0 h; break-even pass sale after 3% fee 48,452; stock cap 1
- Base (clean 7-slot, WATK 64): ch 32 FM room 17 shop "CHEAP", seller deepin, 16,999, last seen 18:49 CET (2 min ago); clean comps median 20,500
- Scroll (100%): ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago)
- Pass → 6-slot WATK 65: too few recent sales (72h n=1; 30d n=23, hist n=36) of this exact copy; valued 84,999 = same-roll n=36 x0.85
- Max buy: base 52,450 (live ≤ max: 5), scroll 65,451 (live ≤ max: 5). EV if priced 1 under the cheapest competing ask: 35,451
- p 100%, attempts per pass 1.0, expected bankroll 46,999, 90% bankroll 1×46,999 = 46,999
### 13. Bazlud + Dagger Attack Scroll: Lesser — EV **72,417** per attempt, **1,167/slot-h** — THIN comps, verify by hand — MODEL-VALUED (100% of outcomes)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 0.4/day; wall 0 ≤ list (0.0h); time to sell 2.6 d; break-even pass sale after 3% fee 67,010; stock cap 1
- Base (clean 7-slot, WATK 65): ch 6 FM room 6 shop "kummbi sale", seller WakoPT, 35,000, last seen 18:24 CET (28 min ago); clean comps median 40,000
- Scroll (100%): ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago)
- Pass → 6-slot WATK 66: too few recent sales (72h n=2; 30d n=12, hist n=15) of this exact copy; valued 141,666 = same-roll n=15 x0.85
- Max buy: base 107,417 (live ≤ max: 3), scroll 102,417 (live ≤ max: 5). EV if priced 1 under the cheapest competing ask: 72,417
- p 100%, attempts per pass 1.0, expected bankroll 65,000, 90% bankroll 1×65,000 = 65,000
### 14. Vaulter 2000 + Bow Attack Scroll: Greater — EV **26,061** per attempt, **1,055/slot-h** — THIN comps, verify by hand — MODEL-VALUED (10% of outcomes)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 0.8/day; wall 0 ≤ list (0.0h); time to sell 31.0 h; break-even pass sale after 3% fee 283,829; stock cap 1
- Base (clean 7-slot, WATK 60): ch 6 FM room 8 shop "shop", seller longtao, 15,555, last seen 18:45 CET (7 min ago); clean comps median 14,999
- Scroll (10%): ch 5 FM room 13 shop "hi", seller Kurumimi, 29,000, last seen 18:35 CET (17 min ago)
- Pass → 6-slot WATK 64: too few recent sales (72h n=1; 30d n=19, hist n=30) of this exact copy; valued 552,500 = same-roll n=30 x0.85
- Fail → 6-slot WATK 60: 19,500 (72h n=3 THIN DIVERGES conf=low; older 15,278 (7d n=6; DIVERGES, recent kept); 1.0/day recent, 14.93/day over 39d (n=579); 0 live asks)
- Max buy: base 41,616 (live ≤ max: 11), scroll 55,061 (live ≤ max: 12). EV if priced 1 under the cheapest competing ask: 26,061
- p 10%, attempts per pass 10.0, expected bankroll 445,550, 90% bankroll 22×44,555 = 980,210
### 15. Green Napoleon + Cape DEX Scroll: Greater — EV **16,432** per attempt, **833/slot-h** — THIN comps, verify by hand — MODEL-VALUED (10% of outcomes)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 0.1/day; wall 0 ≤ list (0.0h); time to sell 7.8 d; break-even pass sale after 3% fee 1,190,599; stock cap 1
- Base (clean 5-slot, DEX 3): ch 4 FM room 17 shop ">>>>SLOTT<<<", seller XXYUGONG31XX, 88,888, last seen 18:22 CET (30 min ago); clean comps median 90,000
- Scroll (10%): ch 22 FM room 4 shop "ZZZ", seller Peew, 55,555, last seen 18:51 CET (0 min ago)
- Pass → 4-slot DEX 6: too few recent sales (72h n=1; 30d n=5, hist n=5) of this exact copy; valued 1,359,999 = same-roll n=5 x0.85
- Fail → 4-slot DEX 3: 33,166 (24h n=26; 26.0/day recent, 6.55/day over 39d (n=254); 6 live asks, cheapest 18,888)
- Max buy: base 105,320 (live ≤ max: 4), scroll 71,987 (live ≤ max: 6). EV if priced 1 under the cheapest competing ask: 16,432
- p 10%, attempts per pass 10.0, expected bankroll 1,444,430, 90% bankroll 22×144,443 = 3,177,746

## Positive-EV full-slot chains (211; 49 solid, listed first, then by profit per slot-hour) — outcomes on 0-slot sales; outcomes with <3 recent sales valued at same-roll x0.85 or math x0.60; no value at all = 0
### C1. Blue Icarus Cape 5x Lesser — EV **119,212** per item, **54,639/slot-h** (cost 649,998, expected net sale 769,210, break-even after 3% fee 670,101, slot time 2.2 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 29 FM room 16 shop "33333333", seller ANIMENZ, 99,998, last seen 18:49 CET (2 min ago)
- 5× Cape INT Scroll: Lesser: cheapest ch 6 FM room 19 shop "123", seller bobo2332, 110,000, last seen 18:28 CET (24 min ago); 13 live asks
  - 100.0% → INT 7: 792,999 (24h n=12; 12.0/day recent, 0.88/day over 39d (n=34); 0 live asks)
### C2. Shinkita 7x Lesser — EV **151,000** per item, **35,653/slot-h** (cost 1,110,000, expected net sale 1,261,000, break-even after 3% fee 1,144,329, slot time 4.2 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 4 FM room 14 shop "shi/dag srcolls/etc", seller ChinaPlayer, 900,000, last seen 18:39 CET (13 min ago)
- 7× Dagger Attack Scroll: Lesser: cheapest ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); 5 live asks
- Short on live asks for: Dagger Attack Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WATK 77: 1,299,999 (72h n=17; 24h 1,235,000 n=2; 5.7/day recent, 3.48/day over 39d (n=135); 1 live asks, cheapest 1,800,000)
### C3. Pan Lid 7x Lesser — EV **116,007** per item, **25,779/slot-h** (cost 368,993, expected net sale 485,000, break-even after 3% fee 380,405, slot time 4.5 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 22 FM room 6 shop "store", seller TigerSushi, 250,000, last seen 18:51 CET (0 min ago)
- 7× Shield DEF Scroll: Lesser: cheapest ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago); 4 live asks
- Short on live asks for: Shield DEF Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WDEF 61: 499,999 (24h n=8; 8.0/day recent, 2.99/day over 39d (n=116); 1 live asks, cheapest 469,999)
### C4. Black Napoleon 5x Lesser — EV **144,750** per item, **24,125/slot-h** (cost 995,000, expected net sale 1,139,750, break-even after 3% fee 1,025,773, slot time 6.0 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 18 FM room 14 shop "pott", seller Hoverfly, 250,000, last seen 18:43 CET (9 min ago)
- 5× Cape LUK Scroll: Lesser: cheapest ch 9 FM room 7 shop "// Cape LUK 100%", seller IronGeck0, 149,000, last seen 18:47 CET (4 min ago); 17 live asks
  - 100.0% → LUK 8: 1,174,999 (72h n=12; 24h 1,299,999 n=1; 4.0/day recent, 1.13/day over 39d (n=44); 0 live asks)
### C5. Shinkita 7x Lesser — EV **73,001** per item, **22,306/slot-h** (cost 659,888, expected net sale 732,889, break-even after 3% fee 680,296, slot time 3.3 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 27 FM room 2 shop "Shop", seller SuaBo, 449,888, last seen 18:41 CET (11 min ago)
- 7× Dagger Attack Scroll: Lesser: cheapest ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); 5 live asks
- Short on live asks for: Dagger Attack Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WATK 76: 755,555 (24h n=7 FALLING; 24h 755,555 n=7 vs 7d 839,999 n=54; 7.0/day recent, 4.33/day over 39d (n=168); 0 live asks)
### C6. Shinkita 7x Lesser — EV **67,223** per item, **21,474/slot-h** (cost 309,999, expected net sale 377,222, break-even after 3% fee 319,586, slot time 3.1 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 5 FM room 15 shop "88888", seller gentlemana, 99,999, last seen 18:35 CET (17 min ago)
- 7× Dagger Attack Scroll: Lesser: cheapest ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); 5 live asks
- Short on live asks for: Dagger Attack Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WATK 74: 388,888 (24h n=7; 7.0/day recent, 5.75/day over 39d (n=223); 1 live asks, cheapest 398,888)
### C7. Dark Cleave 5x Lesser — EV **19,506** per item, **21,402/slot-h** (cost 319,994, expected net sale 339,500, break-even after 3% fee 329,890, slot time 55 min)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 23 FM room 13 shop "Overpriced", seller Pitufito, 44,999, last seen 18:24 CET (28 min ago)
- 5× Gloves Crit. Rate Scroll: Lesser: cheapest ch 1 FM room 19 shop "jjk", seller SinSational, 54,999, last seen 18:31 CET (21 min ago); 4 live asks
- Short on live asks for: Gloves Crit. Rate Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → CRIT_RATE 7: 349,999 (24h n=26; 26.0/day recent, 9.18/day over 39d (n=356); 1 live asks, cheapest 374,999)
### C8. Pan Lid 7x Lesser — EV **100,330** per item, **18,115/slot-h** (cost 208,992, expected net sale 309,322, break-even after 3% fee 215,455, slot time 5.5 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 4 FM room 20 shop "+2 att wg, squishy nx", seller HolyOrderKai, 89,999, last seen 18:24 CET (28 min ago)
- 7× Shield DEF Scroll: Lesser: cheapest ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago); 4 live asks
- Short on live asks for: Shield DEF Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WDEF 57: 318,888 (72h n=13; 24h 300,000 n=4; 4.3/day recent, 2.09/day over 39d (n=81); 1 live asks, cheapest 309,999)
### C9. Black Napoleon 5x Lesser — EV **72,000** per item, **18,000/slot-h** (cost 995,000, expected net sale 1,067,000, break-even after 3% fee 1,025,773, slot time 4.0 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 18 FM room 14 shop "pott", seller Hoverfly, 250,000, last seen 18:43 CET (9 min ago)
- 5× Cape LUK Scroll: Lesser: cheapest ch 9 FM room 7 shop "// Cape LUK 100%", seller IronGeck0, 149,000, last seen 18:47 CET (4 min ago); 17 live asks
  - 100.0% → LUK 8: 1,100,000 (24h n=8; 8.0/day recent, 3.40/day over 39d (n=132); 0 live asks)
### C10. Sai 7x Lesser — EV **65,961** per item, **14,658/slot-h** (cost 1,049,000, expected net sale 1,114,961, break-even after 3% fee 1,081,443, slot time 4.5 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 37 FM room 3 shop "Cheap Weapons+Scrolls", seller Sorroww, 839,000, last seen 18:37 CET (15 min ago)
- 7× Dagger Attack Scroll: Lesser: cheapest ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); 5 live asks
- Short on live asks for: Dagger Attack Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WATK 76: 1,149,444 (72h n=16; 24h 1,197,444 n=2; 5.3/day recent, 2.32/day over 39d (n=90); 0 live asks)
### C11. Sai 7x Lesser — EV **42,000** per item, **13,417/slot-h** (cost 540,000, expected net sale 582,000, break-even after 3% fee 556,701, slot time 3.1 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 19 FM room 5 shop "Hungry Hungry", seller nucleic, 330,000, last seen 18:24 CET (28 min ago)
- 7× Dagger Attack Scroll: Lesser: cheapest ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); 5 live asks
- Short on live asks for: Dagger Attack Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WATK 75: 599,999 (72h n=23; 24h 567,500 n=2; 7.7/day recent, 2.63/day over 39d (n=102); 1 live asks, cheapest 566,666)
### C12. Green Napoleon 5x Lesser — EV **83,057** per item, **12,689/slot-h** (cost 644,443, expected net sale 727,500, break-even after 3% fee 664,374, slot time 6.5 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 4 FM room 17 shop ">>>>SLOTT<<<", seller XXYUGONG31XX, 88,888, last seen 18:22 CET (30 min ago)
- 5× Cape DEX Scroll: Lesser: cheapest ch 22 FM room 4 shop "ZZZ", seller Peew, 111,111, last seen 18:51 CET (0 min ago); 9 live asks
  - 100.0% → DEX 8: 750,000 (72h n=11; 24h 825,000 n=4; 3.7/day recent, 1.13/day over 39d (n=44); 0 live asks)
### C13. Pan Lid 7x Lesser — EV **162,037** per item, **11,253/slot-h** (cost 418,993, expected net sale 581,030, break-even after 3% fee 431,951, slot time 14.4 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 27 FM room 4 shop "STuff", seller ShadowEcho, 300,000, last seen 18:41 CET (11 min ago)
- 7× Shield DEF Scroll: Lesser: cheapest ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago); 4 live asks
- Short on live asks for: Shield DEF Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WDEF 62: 599,000 (72h n=5; older 595,000 (7d n=9; agrees); 1.7/day recent, 1.06/day over 39d (n=41); 1 live asks, cheapest 555,000)
### C14. Pan Lid 7x Lesser — EV **57,813** per item, **11,241/slot-h** (cost 278,993, expected net sale 336,806, break-even after 3% fee 287,621, slot time 5.1 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 9 FM room 20 shop "panlid", seller O5cccccc, 160,000, last seen 18:28 CET (24 min ago)
- 7× Shield DEF Scroll: Lesser: cheapest ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago); 4 live asks
- Short on live asks for: Shield DEF Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WDEF 58: 347,222 (24h n=6; older 349,999 (7d n=29; agrees); 6.0/day recent, 2.04/day over 39d (n=79); 0 live asks)
### C15. Pan Lid 7x Lesser — EV **43,169** per item, **10,792/slot-h** (cost 353,992, expected net sale 397,161, break-even after 3% fee 364,940, slot time 4.0 h)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base: ch 7 FM room 13 shop "glevil", seller Smeag, 234,999, last seen 18:28 CET (24 min ago)
- 7× Shield DEF Scroll: Lesser: cheapest ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago); 4 live asks
- Short on live asks for: Shield DEF Scroll: Lesser (cost uses the cheapest ask × n)
  - 100.0% → WDEF 60: 409,444 (24h n=10; 10.0/day recent, 4.85/day over 39d (n=188); 1 live asks, cheapest 2,333,333)

## Optimal policy (backward induction)
Per clean base and scroll family, states = (slots left, stat gain, destroyed=0). Each state: sell now at net(sold median of identical copies in that exact state; PRICE is 24h if n≥5 else 72h, n≥3 required; older history only firms n=3-6 or flags DIVERGES/SLOW; THIN/FALLING flagged) or apply one more scroll of any live tier (Lesser/Int/Greater/Chaos) at its cheapest live ask, so mixed policies and early stops are allowed. No sales for a state = unsellable there (scroll on, or worth 0 if no slots/held). The clean root cannot be sold (plain flip), so one scroll is forced. EV includes the base ask. 'n≥5-only EV' re-solves letting only n≥5 states be sold, as a noise check. Policies whose 90% spend exceeds cash are flagged and excluded from rankings.
### Policies using Intermediate (60%) that beat board best AND all-slots by >10%: 18 (6 still qualify on n≥5-only prices and are not THIN; listed first)
### 1. Blue Arten + Magic Attack scrolls — optimal EV **200,897**, **165,124/slot-h** (slot time 1.2 h; board best 21,877 [single Gloves Magic Attack Scroll: Greater]; all-slots chain -22,760 [5x Int]; n≥5-only EV 200,897; break-even after 3% fee on expected spend 1,306,753)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot MATK 0): ch 33 FM room 7 shop "ETC.", seller LoOkKruaD, 19,998, last seen 18:45 CET (6 min ago)
- Intermediate (60%) Gloves Magic Attack Scroll: Intermediate: ch 3 FM room 3 shop "1", seller Nicanor, 388,888, last seen 18:45 CET (6 min ago); expected uses 3.21
- Policy: opens Intermediate; 5L clean→Intermediate; 4L MATK+4→Intermediate (60%); 4L clean→SELL (40%); 3L MATK+8→Intermediate (36%); 3L MATK+4→Intermediate (24%); 2L MATK+8→Intermediate (29%); 2L MATK+12→Intermediate (22%); 2L MATK+4→SELL (10%); 1L MATK+12→Intermediate (26%); 1L MATK+16→Intermediate (13%); 1L MATK+8→Intermediate (12%); 0L MATK+16→SELL (21%); 0L MATK+12→SELL (17%); 0L MATK+20→SELL (8%)
- Expected scrolls 3.21; sold early (slots left) in 50% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 220,895, Intermediate scroll 451,512 [49 live asks ≤ that; ~4 needed per item] (now 388,888)
- Main sale states: clean @4L 12,345 (24h n=82) 40%, MATK+16 @0L 2,900,000 (24h n=17) 21%, MATK+12 @0L 1,399,444 (24h n=18) 17%, MATK+4 @2L 177,777 (24h n=10) 10%
- Supply wall on the main sale state (clean @4L): 0 ≤ list (0.0h) at 76.3 sales/day; stock cap 38 (50% of a day's sell-through)
- Expected spend 1,267,551; 90% spend 1,964,438
### 2. Black Napoleon + LUK scrolls — optimal EV **415,141**, **101,741/slot-h** (slot time 4.1 h; board best 78,631 [5x Int (fixed)]; all-slots chain 78,631 [5x Int]; n≥5-only EV 181,751; break-even after 3% fee on expected spend 1,751,775) — RISK-CAP: spend > 250,000 with ≥25% of outcomes under 3 exact sales, so those are valued 0
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot LUK 3): ch 18 FM room 14 shop "pott", seller Hoverfly, 250,000, last seen 18:43 CET (9 min ago)
- Lesser (100%) Cape LUK Scroll: Lesser: ch 9 FM room 7 shop "// Cape LUK 100%", seller IronGeck0, 149,000, last seen 18:47 CET (4 min ago); expected uses 0.81
- Intermediate (60%) Cape LUK Scroll: Intermediate: ch 24 FM room 7 shop "capel= luk", seller DwonODwan, 480,000, last seen 18:39 CET (13 min ago); expected uses 2.71
- Greater (10%) Cape LUK Scroll: Greater: ch 12 FM room 10 shop "My Stuff", seller Animate, 68,999, last seen 18:41 CET (11 min ago); expected uses 0.40
- Policy: opens Intermediate; 5L clean→Intermediate; 4L LUK+2→Intermediate (60%); 4L clean→Greater (40%); 3L clean→SELL (36%); 3L LUK+4→Intermediate (36%); 3L LUK+2→Lesser (24%); 3L LUK+3→Intermediate (4%); 2L LUK+3→Lesser (26%); 2L LUK+6→Intermediate (22%); 2L LUK+4→Intermediate (14%); 2L LUK+5→Intermediate (2%); 1L LUK+4→Lesser (31%); 1L LUK+6→Intermediate (17%); 1L LUK+8→Intermediate (13%)
- Expected scrolls 3.92; sold early (slots left) in 36% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 665,141, Lesser scroll 661,772 [17 live asks ≤ that; ~1 needed per item] (now 149,000), Intermediate scroll 633,166 [25 live asks ≤ that; ~3 needed per item] (now 480,000), Greater scroll 1,106,850 [5 live asks ≤ that; ~1 needed per item] (now 68,999)
- Main sale states: clean @3L 91,000 (24h n=16) 36%, LUK+5 @0L 1,100,000 (24h n=8) 32%, LUK+8 @0L 4,494,444 (24h n=14) 16%, LUK+10 @0L 11,500,000 (72h n=4 THIN DIVERGES vs older 9,999,999 7d n=10) 8%
- Supply wall on the main sale state (clean @3L): 0 ≤ list (0.0h) at 22.3 sales/day; stock cap 11 (50% of a day's sell-through)
- Expected spend 1,699,222; 90% spend 2,650,000
### 3. Work Gloves + Attack scrolls — optimal EV **37,133**, **15,415/slot-h** (slot time 2.4 h; board best -666,562 [single Gloves Attack Scroll: Greater]; all-slots chain -1,601,039 [5x Int]; n≥5-only EV 37,133; break-even after 3% fee on expected spend 6,259,224)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot WATK 0): ch 31 FM room 15 shop "2 CRIT WG, CHEAP!", seller Scalar, 1,088,888, last seen 18:22 CET (30 min ago)
- Intermediate (60%) Gloves Attack Scroll: Intermediate: ch 12 FM room 19 shop "gfa + other scrolls", seller xSlurpee, 1,900,000, last seen 18:41 CET (11 min ago); expected uses 2.62
- Policy: opens Intermediate; 5L clean→Intermediate; 4L WATK+2→Intermediate (60%); 4L clean→SELL (40%); 3L WATK+4→Intermediate (36%); 3L WATK+2→SELL (24%); 2L WATK+6→Intermediate (22%); 2L WATK+4→Intermediate (14%); 1L WATK+6→Intermediate (17%); 1L WATK+8→Intermediate (13%); 1L WATK+4→SELL (6%); 0L WATK+8→SELL (16%); 0L WATK+10→SELL (8%); 0L WATK+6→SELL (7%)
- Expected scrolls 2.62; sold early (slots left) in 70% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 1,126,021, Intermediate scroll 1,914,160 [1 live asks ≤ that; ~3 needed per item] (now 1,900,000)
- Main sale states: clean @4L 44,444 (24h n=50) 40%, WATK+2 @3L 1,025,777 (24h n=8) 24%, WATK+8 @0L 14,850,000 (24h n=8) 16%, WATK+10 @0L 42,000,000 (72h n=7) 8%
- Supply wall on the main sale state (clean @4L): 0 ≤ list (0.0h) at 39.0 sales/day; stock cap 19 (50% of a day's sell-through)
- Expected spend 6,071,448; 90% spend 10,588,888
### 4. Emerald Earrings + DEX scrolls — optimal EV **62,204**, **14,534/slot-h** (slot time 4.3 h; board best -3,916 [single Earring DEX Scroll: Greater]; all-slots chain -22,578 [5x Lesser]; n≥5-only EV 62,204; break-even after 3% fee on expected spend 339,305)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot DEX 0): ch 18 FM room 5 shop "cheaper than last time", seller MrNobody, 6,800, last seen 18:41 CET (11 min ago)
- Lesser (100%) Earring DEX Scroll: Lesser: ch 1 FM room 15 shop "CHEAPEST 100%", seller Kozzacks, 39,800, last seen 18:49 CET (2 min ago); expected uses 0.78
- Intermediate (60%) Earring DEX Scroll: Intermediate: ch 32 FM room 1 shop "sd", seller Sirangana, 111,111, last seen 18:26 CET (26 min ago); expected uses 2.62
- Policy: opens Intermediate; 5L clean→Intermediate; 4L DEX+2→Intermediate (60%); 4L clean→SELL (40%); 3L DEX+4→Intermediate (36%); 3L DEX+2→Lesser (24%); 2L DEX+3→Lesser (24%); 2L DEX+6→Intermediate (22%); 2L DEX+4→Intermediate (14%); 1L DEX+4→Lesser (30%); 1L DEX+6→Intermediate (17%); 1L DEX+8→Intermediate (13%); 0L DEX+5→SELL (30%); 0L DEX+8→SELL (16%); 0L DEX+10→SELL (8%)
- Expected scrolls 3.40; sold early (slots left) in 40% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 69,004, Lesser scroll 119,795 [1 live asks ≤ that; ~1 needed per item] (now 39,800), Intermediate scroll 134,831 [5 live asks ≤ that; ~3 needed per item] (now 111,111)
- Main sale states: clean @4L 6,500 (24h n=39) 40%, DEX+5 @0L 188,888 (24h n=9) 30%, DEX+8 @0L 765,000 (72h n=8) 16%, DEX+10 @0L 2,649,000 (72h n=5 vs older 2,575,000 7d n=10) 8%
- Supply wall on the main sale state (clean @4L): 0 ≤ list (0.0h) at 35.0 sales/day; stock cap 17 (50% of a day's sell-through)
- Expected spend 329,126; 90% spend 562,355
### 5. Green Napoleon + DEX scrolls — optimal EV **111,368**, **7,531/slot-h** (slot time 14.8 h; board best 83,057 [5x Lesser (fixed)]; all-slots chain 83,057 [5x Lesser]; n≥5-only EV 104,682; break-even after 3% fee on expected spend 487,043) — MODEL-VALUED (0% math x0.60, 2% same-roll n<3 x0.85)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot DEX 3): ch 4 FM room 17 shop ">>>>SLOTT<<<", seller XXYUGONG31XX, 88,888, last seen 18:22 CET (30 min ago)
- Lesser (100%) Cape DEX Scroll: Lesser: ch 22 FM room 4 shop "ZZZ", seller Peew, 111,111, last seen 18:51 CET (0 min ago); expected uses 0.13
- Intermediate (60%) Cape DEX Scroll: Intermediate: ch 9 FM room 13 shop "stuff", seller Inoo, 484,999, last seen 18:49 CET (2 min ago); expected uses 0.54
- Greater (10%) Cape DEX Scroll: Greater: ch 22 FM room 4 shop "ZZZ", seller Peew, 55,555, last seen 18:51 CET (0 min ago); expected uses 1.90
- Policy: opens Greater; 5L clean→Greater; 4L clean→Greater (90%); 4L DEX+3→Intermediate (10%); 3L clean→SELL (81%); 3L DEX+3→Intermediate (13%); 3L DEX+5→Intermediate (6%); 2L DEX+5→Intermediate (10%); 2L DEX+3→Lesser (5%); 2L DEX+7→Intermediate (4%); 1L DEX+7→Intermediate (8%); 1L DEX+4→Lesser (5%); 1L DEX+5→Intermediate (4%); 1L DEX+9→Lesser (2%); 0L DEX+5→SELL (7%)
- Expected scrolls 2.57; sold early (slots left) in 81% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 200,256, Intermediate scroll 689,569 [13 live asks ≤ that; ~1 needed per item] (now 484,999), Greater scroll 114,170 [6 live asks ≤ that; ~2 needed per item] (now 55,555)
- Main sale states: clean @3L 23,999 (72h n=7) 81%, DEX+5 @0L 750,000 (72h n=11) 7%, DEX+7 @0L 2,300,000 (72h n=9) 5%, DEX+9 @0L 5,393,939 (72h n=6 vs older 5,422,222 7d n=8) 5%
- Supply wall on the main sale state (clean @3L): 0 ≤ list (0.0h) at 2.3 sales/day; stock cap 1 (50% of a day's sell-through)
- Expected spend 472,431; 90% spend 1,654,995

### Non-Intermediate policies beating their board EV by >25% (EV ≥ 5,000): 48 (9 hold on n≥5-only prices, listed first)
- Sai + Attack: optimal 185,515 vs board 52,250 [single Dagger Attack Scroll: Lesser]; tiers Lesser, Greater; n≥5-only EV 185,515; base ch 19 FM room 5 shop "Hungry Hungry", seller nucleic, 330,000, last seen 18:24 CET (28 min ago)
- Sai + Attack: optimal 165,380 vs board 65,961 [7x Lesser (fixed)]; tiers Lesser, Intermediate, Greater; n≥5-only EV 148,165; base ch 37 FM room 3 shop "Cheap Weapons+Scrolls", seller Sorroww, 839,000, last seen 18:37 CET (15 min ago)
- Sai + Attack: optimal 108,171 vs board 21,933 [single Dagger Attack Scroll: Lesser]; tiers Lesser, Greater; n≥5-only EV 107,161; base ch 21 FM room 7 shop "clean sai/scroll/etc.", seller Shur1ken, 121,212, last seen 18:51 CET (0 min ago)
- Sai + Attack: optimal 9,436 vs board -42,170 [single Dagger Attack Scroll: Lesser]; tiers Lesser, Greater; n≥5-only EV 7,897; base ch 19 FM room 5 shop "Hungry Hungry", seller nucleic, 50,000, last seen 18:24 CET (28 min ago)
- Shinkita + Attack: optimal 110,284 vs board 73,001 [7x Lesser (fixed)]; tiers Lesser, Greater; n≥5-only EV 105,932; base ch 27 FM room 2 shop "Shop", seller SuaBo, 449,888, last seen 18:41 CET (11 min ago)
- Blue Jangoon Shoes + Speed: optimal 29,194 vs board 12,682 [single Shoes Speed Scroll: Greater]; tiers Lesser, Greater, Chaos; n≥5-only EV 20,570; base ch 6 FM room 6 shop "Shopee", seller alpacabling, 19,999, last seen 18:45 CET (6 min ago)
- Emerald Earrings + STR: optimal 30,801 vs board 15,330 [single Earring STR Scroll: Greater]; tiers Intermediate, Greater; n≥5-only EV 23,320; base ch 18 FM room 5 shop "cheaper than last time", seller MrNobody, 6,800, last seen 18:41 CET (11 min ago)
- Black Green-Lined Shoes + Speed: optimal 15,654 vs board 2,038 [5x Lesser (fixed)]; tiers Lesser, Greater; n≥5-only EV 15,654; base ch 11 FM room 15 shop "equip,kumbi", seller 1stNhaTrang, 14,444, last seen 18:39 CET (13 min ago)
- Stolen Fence + Accuracy: optimal 8,995 vs board 2,210 [single Shield Accuracy Scroll: Chaos]; tiers Lesser, Intermediate, Chaos; n≥5-only EV 8,329; base ch 13 FM room 5 shop "bullshi", seller Shay2708, 3,800, last seen 18:35 CET (17 min ago)
- Blue Avenger + LUK: optimal 26,461 vs board -9,337,999 [10x Int (fixed)]; tiers Greater; n≥5-only EV -87,999; base ch 31 FM room 17 shop "[=", seller Skylita, 37,999, last seen 18:22 CET (30 min ago) THIN
- Blue Avenger + INT: optimal 28,551 vs board -5,787,999 [10x Int (fixed)]; tiers Greater; n≥5-only EV -82,999; base ch 31 FM room 17 shop "[=", seller Skylita, 37,999, last seen 18:22 CET (30 min ago) THIN
- Silver Guardian + Attack: optimal 17,754 vs board -4,944,534 [7x Int (fixed)]; tiers Intermediate, Greater; n≥5-only EV -108,999; base ch 28 FM room 13 shop "ill syd if you buy something", seller iEatBabies, 22,000, last seen 18:39 CET (13 min ago) THIN
- Blue Avenger + STR: optimal 36,911 vs board -1,737,989 [10x Lesser (fixed)]; tiers Greater; n≥5-only EV -62,999; base ch 31 FM room 17 shop "[=", seller Skylita, 37,999, last seen 18:22 CET (30 min ago) THIN
- Titan + Attack: optimal 7,317 vs board -462,882 [7x Int (fixed)]; tiers Greater; n≥5-only EV -15,100; base ch 27 FM room 4 shop "STuff", seller ShadowEcho, 12,000, last seen 18:41 CET (11 min ago) THIN
- Dark Shadow Pants + DEF: optimal 10,912 vs board -314,555 [7x Int (fixed)]; tiers Greater; n≥5-only EV -4,175; base ch 13 FM room 4 shop "look", seller MJKK, 55,555, last seen 18:33 CET (19 min ago) THIN

### Top 10 optimal policies by profit per shop-slot-hour, solid first (3619 feasible; 1 over cash, 216 dropped: main result states under 3 exact sales)
### 1. Blue Arten + Magic Attack scrolls — optimal EV **200,897**, **165,124/slot-h** (slot time 1.2 h; board best 21,877 [single Gloves Magic Attack Scroll: Greater]; all-slots chain -22,760 [5x Int]; n≥5-only EV 200,897; break-even after 3% fee on expected spend 1,306,753)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot MATK 0): ch 33 FM room 7 shop "ETC.", seller LoOkKruaD, 19,998, last seen 18:45 CET (6 min ago)
- Intermediate (60%) Gloves Magic Attack Scroll: Intermediate: ch 3 FM room 3 shop "1", seller Nicanor, 388,888, last seen 18:45 CET (6 min ago); expected uses 3.21
- Policy: opens Intermediate; 5L clean→Intermediate; 4L MATK+4→Intermediate (60%); 4L clean→SELL (40%); 3L MATK+8→Intermediate (36%); 3L MATK+4→Intermediate (24%); 2L MATK+8→Intermediate (29%); 2L MATK+12→Intermediate (22%); 2L MATK+4→SELL (10%); 1L MATK+12→Intermediate (26%); 1L MATK+16→Intermediate (13%); 1L MATK+8→Intermediate (12%); 0L MATK+16→SELL (21%); 0L MATK+12→SELL (17%); 0L MATK+20→SELL (8%)
- Expected scrolls 3.21; sold early (slots left) in 50% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 220,895, Intermediate scroll 451,512 [49 live asks ≤ that; ~4 needed per item] (now 388,888)
- Main sale states: clean @4L 12,345 (24h n=82) 40%, MATK+16 @0L 2,900,000 (24h n=17) 21%, MATK+12 @0L 1,399,444 (24h n=18) 17%, MATK+4 @2L 177,777 (24h n=10) 10%
- Supply wall on the main sale state (clean @4L): 0 ≤ list (0.0h) at 76.3 sales/day; stock cap 38 (50% of a day's sell-through)
- Expected spend 1,267,551; 90% spend 1,964,438
### 2. Black Napoleon + LUK scrolls — optimal EV **415,141**, **101,741/slot-h** (slot time 4.1 h; board best 78,631 [5x Int (fixed)]; all-slots chain 78,631 [5x Int]; n≥5-only EV 181,751; break-even after 3% fee on expected spend 1,751,775) — RISK-CAP: spend > 250,000 with ≥25% of outcomes under 3 exact sales, so those are valued 0
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot LUK 3): ch 18 FM room 14 shop "pott", seller Hoverfly, 250,000, last seen 18:43 CET (9 min ago)
- Lesser (100%) Cape LUK Scroll: Lesser: ch 9 FM room 7 shop "// Cape LUK 100%", seller IronGeck0, 149,000, last seen 18:47 CET (4 min ago); expected uses 0.81
- Intermediate (60%) Cape LUK Scroll: Intermediate: ch 24 FM room 7 shop "capel= luk", seller DwonODwan, 480,000, last seen 18:39 CET (13 min ago); expected uses 2.71
- Greater (10%) Cape LUK Scroll: Greater: ch 12 FM room 10 shop "My Stuff", seller Animate, 68,999, last seen 18:41 CET (11 min ago); expected uses 0.40
- Policy: opens Intermediate; 5L clean→Intermediate; 4L LUK+2→Intermediate (60%); 4L clean→Greater (40%); 3L clean→SELL (36%); 3L LUK+4→Intermediate (36%); 3L LUK+2→Lesser (24%); 3L LUK+3→Intermediate (4%); 2L LUK+3→Lesser (26%); 2L LUK+6→Intermediate (22%); 2L LUK+4→Intermediate (14%); 2L LUK+5→Intermediate (2%); 1L LUK+4→Lesser (31%); 1L LUK+6→Intermediate (17%); 1L LUK+8→Intermediate (13%)
- Expected scrolls 3.92; sold early (slots left) in 36% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 665,141, Lesser scroll 661,772 [17 live asks ≤ that; ~1 needed per item] (now 149,000), Intermediate scroll 633,166 [25 live asks ≤ that; ~3 needed per item] (now 480,000), Greater scroll 1,106,850 [5 live asks ≤ that; ~1 needed per item] (now 68,999)
- Main sale states: clean @3L 91,000 (24h n=16) 36%, LUK+5 @0L 1,100,000 (24h n=8) 32%, LUK+8 @0L 4,494,444 (24h n=14) 16%, LUK+10 @0L 11,500,000 (72h n=4 THIN DIVERGES vs older 9,999,999 7d n=10) 8%
- Supply wall on the main sale state (clean @3L): 0 ≤ list (0.0h) at 22.3 sales/day; stock cap 11 (50% of a day's sell-through)
- Expected spend 1,699,222; 90% spend 2,650,000
### 3. Blue Icarus Cape + INT scrolls — optimal EV **119,212**, **54,639/slot-h** (slot time 2.2 h; board best 119,212 [5x Lesser (fixed)]; all-slots chain 119,212 [5x Lesser]; n≥5-only EV 119,212; break-even after 3% fee on expected spend 670,101)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot INT 2): ch 29 FM room 16 shop "33333333", seller ANIMENZ, 99,998, last seen 18:49 CET (2 min ago)
- Lesser (100%) Cape INT Scroll: Lesser: ch 6 FM room 19 shop "123", seller bobo2332, 110,000, last seen 18:28 CET (24 min ago); expected uses 5.00
- Policy: opens Lesser; 5L clean→Lesser; 4L INT+1→Lesser; 3L INT+2→Lesser; 2L INT+3→Lesser; 1L INT+4→Lesser; 0L INT+5→SELL
- Expected scrolls 5.00; sold early (slots left) in 0% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 219,210, Lesser scroll 133,842 [13 live asks ≤ that; ~5 needed per item] (now 110,000)
- Main sale states: INT+5 @0L 792,999 (24h n=12) 100%
- Supply wall on the main sale state (INT+5 @0L): 0 ≤ list (0.0h) at 11.0 sales/day; stock cap 5 (50% of a day's sell-through)
- Expected spend 649,998; 90% spend 649,998
### 4. Shinkita + Attack scrolls — optimal EV **151,000**, **35,653/slot-h** (slot time 4.2 h; board best 151,000 [7x Lesser (fixed)]; all-slots chain 151,000 [7x Lesser]; n≥5-only EV 151,000; break-even after 3% fee on expected spend 1,144,329) — RISK-CAP: spend > 250,000 with ≥25% of outcomes under 3 exact sales, so those are valued 0
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 7-slot WATK 70): ch 4 FM room 14 shop "shi/dag srcolls/etc", seller ChinaPlayer, 900,000, last seen 18:39 CET (13 min ago)
- Lesser (100%) Dagger Attack Scroll: Lesser: ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); expected uses 7.00
- Policy: opens Lesser; 7L clean→Lesser; 6L WATK+1→Lesser; 5L WATK+2→Lesser; 4L WATK+3→Lesser; 3L WATK+4→Lesser; 2L WATK+5→Lesser; 1L WATK+6→Lesser; 0L WATK+7→SELL
- Expected scrolls 7.00; sold early (slots left) in 0% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 1,051,000, Lesser scroll 51,571 [4 live asks ≤ that; ~7 needed per item] (now 30,000)
- Main sale states: WATK+7 @0L 1,299,999 (72h n=17) 100%
- Supply wall on the main sale state (WATK+7 @0L): 0 ≤ list (0.0h) at 5.7 sales/day; stock cap 2 (50% of a day's sell-through)
- Expected spend 1,110,000; 90% spend 1,110,000
### 5. Red Justice Cape + STR scrolls — optimal EV **73,736**, **27,797/slot-h** (slot time 2.7 h; board best 10,272 [5x Lesser (fixed)]; all-slots chain 10,272 [5x Lesser]; n≥5-only EV 10,272; break-even after 3% fee on expected spend 111,683)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot STR 1): ch 40 FM room 1 shop "cape scroll moonrock", seller Sidus, 33,333, last seen 18:28 CET (24 min ago)
- Lesser (100%) Cape STR Scroll: Lesser: ch 35 FM room 3 shop "Stuff", seller Chaewoniee, 64,999, last seen 18:41 CET (11 min ago); expected uses 0.40
- Greater (10%) Cape STR Scroll: Greater: ch 19 FM room 2 shop "sts scroll", seller SilverStar1, 49,000, last seen 18:22 CET (30 min ago); expected uses 1.00
- Policy: opens Greater; 5L clean→Greater; 4L clean→SELL (90%); 4L STR+3→Lesser (10%); 3L STR+4→Lesser (10%); 2L STR+5→Lesser (10%); 1L STR+6→Lesser (10%); 0L STR+7→SELL (10%)
- Expected scrolls 1.40; sold early (slots left) in 90% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 107,069, Lesser scroll 249,340 [5 live asks ≤ that; ~1 needed per item] (now 64,999), Greater scroll 122,736 [4 live asks ≤ that; ~1 needed per item] (now 49,000)
- Main sale states: clean @4L 27,999 (24h n=17) 90%, STR+7 @0L 1,625,000 (72h n=4 SLOW vs older 1,600,000 7d n=5) 10%
- Supply wall on the main sale state (clean @4L): 0 ≤ list (0.0h) at 25.3 sales/day; stock cap 12 (50% of a day's sell-through)
- Expected spend 108,333; 90% spend 82,333
### 6. Blue Sauna Robe + LUK scrolls — optimal EV **12,961**, **26,925/slot-h** (slot time 29 min; board best 12,961 [single Overall Armor LUK Scroll: Greater]; all-slots chain -7,931,972 [10x Int]; n≥5-only EV 12,961; break-even after 3% fee on expected spend 154,638)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 10-slot LUK 1): ch 32 FM room 1 shop "sd", seller Sirangana, 99,999, last seen 18:26 CET (26 min ago)
- Greater (10%) Overall Armor LUK Scroll: Greater: ch 12 FM room 19 shop "gfa + other scrolls", seller xSlurpee, 50,000, last seen 18:41 CET (11 min ago); expected uses 1.00
- Policy: opens Greater; 10L clean→Greater; 9L clean→SELL (90%); 9L LUK+3→SELL (10%)
- Expected scrolls 1.00; sold early (slots left) in 100% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 112,960, Greater scroll 62,961 [40 live asks ≤ that; ~1 needed per item] (now 50,000)
- Main sale states: clean @9L 20,000 (24h n=53) 90%, LUK+3 @9L 1,499,999 (24h n=8) 10%
- Supply wall on the main sale state (clean @9L): 0 ≤ list (0.0h) at 74.0 sales/day; stock cap 37 (50% of a day's sell-through)
- Expected spend 149,999; 90% spend 149,999
### 7. Pan Lid + DEF scrolls — optimal EV **116,007**, **25,779/slot-h** (slot time 4.5 h; board best 116,007 [7x Lesser (fixed)]; all-slots chain 116,007 [7x Lesser]; n≥5-only EV 116,007; break-even after 3% fee on expected spend 380,405)
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 7-slot MDEF 0, WDEF 47): ch 22 FM room 6 shop "store", seller TigerSushi, 250,000, last seen 18:51 CET (0 min ago)
- Lesser (100%) Shield DEF Scroll: Lesser: ch 27 FM room 10 shop "Scroll/Equip", seller qkqhdi, 16,999, last seen 18:43 CET (9 min ago); expected uses 7.00
- Policy: opens Lesser; 7L clean→Lesser; 6L MDEF+0/WDEF+2→Lesser; 5L MDEF+0/WDEF+4→Lesser; 4L MDEF+0/WDEF+6→Lesser; 3L MDEF+0/WDEF+8→Lesser; 2L MDEF+0/WDEF+10→Lesser; 1L MDEF+0/WDEF+12→Lesser; 0L MDEF+0/WDEF+14→SELL
- Expected scrolls 7.00; sold early (slots left) in 0% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 366,007, Lesser scroll 33,571 [4 live asks ≤ that; ~7 needed per item] (now 16,999)
- Main sale states: MDEF+0/WDEF+14 @0L 499,999 (24h n=8) 100%
- Supply wall on the main sale state (MDEF+0/WDEF+14 @0L): 0 ≤ list (0.0h) at 5.3 sales/day; stock cap 2 (50% of a day's sell-through)
- Expected spend 368,993; 90% spend 368,993
### 8. Shinkita + Attack scrolls — optimal EV **110,284**, **24,923/slot-h** (slot time 4.4 h; board best 73,001 [7x Lesser (fixed)]; all-slots chain 73,001 [7x Lesser]; n≥5-only EV 105,932; break-even after 3% fee on expected spend 710,194) — FALLING (90% of sales); RISK-CAP: spend > 250,000 with ≥25% of outcomes under 3 exact sales, so those are valued 0
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 7-slot WATK 69): ch 27 FM room 2 shop "Shop", seller SuaBo, 449,888, last seen 18:41 CET (11 min ago)
- Lesser (100%) Dagger Attack Scroll: Lesser: ch 4 FM room 12 shop "1", seller WMJKO, 30,000, last seen 18:39 CET (13 min ago); expected uses 6.00
- Greater (10%) Dagger Attack Scroll: Greater: ch 4 FM room 4 shop "Scrolls", seller TopQuality, 59,000, last seen 18:37 CET (15 min ago); expected uses 1.00
- Policy: opens Lesser; 7L clean→Lesser; 6L WATK+1→Lesser; 5L WATK+2→Lesser; 4L WATK+3→Lesser; 3L WATK+4→Lesser; 2L WATK+5→Lesser; 1L WATK+6→Greater; 0L WATK+6→SELL (90%); 0L WATK+10→SELL (10%)
- Expected scrolls 7.00; sold early (slots left) in 0% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 560,172, Lesser scroll 48,381 [4 live asks ≤ that; ~6 needed per item] (now 30,000), Greater scroll 169,284 [16 live asks ≤ that; ~1 needed per item] (now 59,000)
- Main sale states: WATK+6 @0L 550,000 (24h n=14 FALLING) 90%, WATK+10 @0L 3,288,888 (72h n=3 vs older 3,350,000 7d n=8) 10%
- Supply wall on the main sale state (WATK+6 @0L): 0 ≤ list (0.0h) at 10.7 sales/day; stock cap 5 (50% of a day's sell-through)
- Expected spend 688,888; 90% spend 688,888
### 9. Dark Cleave + Crit scrolls — optimal EV **19,506**, **21,402/slot-h** (slot time 55 min; board best 19,506 [5x Lesser (fixed)]; all-slots chain 19,506 [5x Lesser]; n≥5-only EV 19,506; break-even after 3% fee on expected spend 329,890) — RISK-CAP: spend > 250,000 with ≥25% of outcomes under 3 exact sales, so those are valued 0
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot CRIT_RATE 2): ch 23 FM room 13 shop "Overpriced", seller Pitufito, 44,999, last seen 18:24 CET (28 min ago)
- Lesser (100%) Gloves Crit. Rate Scroll: Lesser: ch 1 FM room 19 shop "jjk", seller SinSational, 54,999, last seen 18:31 CET (21 min ago); expected uses 5.00
- Policy: opens Lesser; 5L clean→Lesser; 4L CRIT_RATE+1→Lesser; 3L CRIT_RATE+2→Lesser; 2L CRIT_RATE+3→Lesser; 1L CRIT_RATE+4→Lesser; 0L CRIT_RATE+5→SELL
- Expected scrolls 5.00; sold early (slots left) in 0% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 64,505, Lesser scroll 58,900 [3 live asks ≤ that; ~5 needed per item] (now 54,999)
- Main sale states: CRIT_RATE+5 @0L 349,999 (24h n=26) 100%
- Supply wall on the main sale state (CRIT_RATE+5 @0L): 0 ≤ list (0.0h) at 26.3 sales/day; stock cap 13 (50% of a day's sell-through)
- Expected spend 319,994; 90% spend 319,994
### 10. Black Napoleon + LUK scrolls — optimal EV **209,813**, **21,008/slot-h** (slot time 10.0 h; board best 144,750 [5x Lesser (fixed)]; all-slots chain 144,750 [5x Lesser]; n≥5-only EV 144,750; break-even after 3% fee on expected spend 1,698,570) — RISK-CAP: spend > 250,000 with ≥25% of outcomes under 3 exact sales, so those are valued 0
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Base (clean 5-slot LUK 3): ch 18 FM room 14 shop "pott", seller Hoverfly, 250,000, last seen 18:43 CET (9 min ago)
- Lesser (100%) Cape LUK Scroll: Lesser: ch 9 FM room 7 shop "// Cape LUK 100%", seller IronGeck0, 149,000, last seen 18:47 CET (4 min ago); expected uses 0.95
- Intermediate (60%) Cape LUK Scroll: Intermediate: ch 24 FM room 7 shop "capel= luk", seller DwonODwan, 480,000, last seen 18:39 CET (13 min ago); expected uses 2.56
- Greater (10%) Cape LUK Scroll: Greater: ch 12 FM room 10 shop "My Stuff", seller Animate, 68,999, last seen 18:41 CET (11 min ago); expected uses 0.41
- Policy: opens Intermediate; 5L clean→Intermediate; 4L LUK+2→Intermediate (60%); 4L clean→Greater (40%); 3L clean→SELL (36%); 3L LUK+4→Intermediate (36%); 3L LUK+2→Lesser (24%); 3L LUK+3→Intermediate (4%); 2L LUK+3→Lesser (26%); 2L LUK+6→Intermediate (22%); 2L LUK+4→Intermediate (14%); 2L LUK+5→Intermediate (2%); 1L LUK+4→Lesser (31%); 1L LUK+6→Intermediate (17%); 1L LUK+8→Lesser (13%)
- Expected scrolls 3.92; sold early (slots left) in 36% of runs; destroyed 0%; unsellable-end 0%
- Max buy (break-even, policy and other prices held fixed): base 459,813, Lesser scroll 369,022 [17 live asks ≤ that; ~1 needed per item] (now 149,000), Intermediate scroll 562,061 [25 live asks ≤ that; ~3 needed per item] (now 480,000), Greater scroll 581,239 [5 live asks ≤ that; ~1 needed per item] (now 68,999)
- Main sale states: clean @3L 80,000 (72h n=16) 36%, LUK+5 @0L 1,174,999 (72h n=12) 32%, LUK+9 @0L 6,750,000 (72h n=4 vs older 6,699,999 7d n=5) 13%, LUK+8 @0L 4,399,999 (72h n=3 vs older 4,365,000 7d n=8) 12%
- Supply wall on the main sale state (clean @3L): 0 ≤ list (0.0h) at 5.3 sales/day; stock cap 2 (50% of a day's sell-through)
- Expected spend 1,647,612; 90% spend 2,650,000

## Earrings
Coverage: every clean earring + every Earring scroll family in knowledge/ (STR, DEX, INT, LUK, Crit. Damage, Evasion; Lesser / Intermediate / Greater / Chaos). MSCW has no Earring HP or MATK scrolls. Base main stats and crit/avoid are matched exactly. Earrings have 5 slots.
Positive: 2 singles, 2 chains (solid listed first, top 5 overall).
### 1. Emerald Earrings + Earring STR Scroll: Greater — EV **15,330** per attempt, **9,315/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 2.3/day; wall 0 ≤ list (0.0h); time to sell 10.3 h; break-even pass sale after 3% fee 256,953; stock cap 1
- Base (clean 5-slot, STR 0): ch 18 FM room 5 shop "cheaper than last time", seller MrNobody, 6,800, last seen 18:41 CET (11 min ago); clean comps median 9,121
- Scroll (10%): ch 35 FM room 3 shop "Items", seller Brahma, 23,799, last seen 18:41 CET (11 min ago)
- Pass → 4-slot STR 3: 414,999 (72h n=7; 24h 350,000 n=3; 2.3/day recent, 0.46/day over 39d (n=18); 0 live asks)
- Fail → 4-slot STR 0: 6,500 (24h n=39; 39.0/day recent, 13.95/day over 39d (n=541); 4 live asks, cheapest 6,999)
- Max buy: base 22,130 (live ≤ max: 20), scroll 39,130 (live ≤ max: 14). EV if priced 1 under the cheapest competing ask: 15,330
- p 10%, attempts per pass 10.0, expected bankroll 305,990, 90% bankroll 22×30,599 = 673,178
### 2. Emerald Earrings + Earring STR Scroll: Greater — EV **9,344** per attempt, **2,732/slot-h**
- Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min).
- Pass sells 1.3/day; wall 0 ≤ list (0.0h); time to sell 18.0 h; break-even pass sale after 3% fee 268,670; stock cap 1
- Base (clean 5-slot, STR 0): ch 33 FM room 13 shop "Come", seller JohnnySinful, 7,500, last seen 18:26 CET (26 min ago); clean comps median 9,999
- Scroll (10%): ch 35 FM room 3 shop "Items", seller Brahma, 23,799, last seen 18:41 CET (11 min ago)
- Pass → 4-slot STR 3: 365,000 (72h n=4 SLOW conf=mid; older 360,000 (7d n=5; agrees); 1.3/day recent, 0.18/day over 39d (n=7); 0 live asks)
- Fail → 4-slot STR 0: 5,999 (24h n=15; 15.0/day recent, 5.16/day over 39d (n=200); 1 live asks, cheapest 7,000)
- Max buy: base 16,844 (live ≤ max: 5), scroll 33,143 (live ≤ max: 14). EV if priced 1 under the cheapest competing ask: 9,344
- p 10%, attempts per pass 10.0, expected bankroll 312,990, 90% bankroll 22×31,299 = 688,578
### 3. Pansy Earrings 5x Lesser — EV **8,562** per item (cost 262,499, expected net sale 271,061)
- Base: ch 26 FM room 3 shop "cheap!", seller IceMerlin, 74,999, last seen 18:41 CET (11 min ago)
- 5× Earring LUK Scroll: Lesser: cheapest ch 26 FM room 13 shop "cheap shop", seller siroring, 37,500, last seen 18:24 CET (28 min ago); 3 live asks
- Max buy base 83,561 (holding scroll at ask), max buy per scroll 39,212
  - 100.0% → LUK 5: 279,444 (72h n=4 conf=mid; older 269,999 (7d n=7; agrees); 1.3/day recent, 0.34/day over 39d (n=13); 0 live asks)
### 4. Pansy Earrings 5x Lesser — EV **8,430** per item (cost 252,500, expected net sale 260,930)
- Base: ch 38 FM room 19 shop "11", seller bigtime11, 65,000, last seen 18:37 CET (15 min ago)
- 5× Earring LUK Scroll: Lesser: cheapest ch 26 FM room 13 shop "cheap shop", seller siroring, 37,500, last seen 18:24 CET (28 min ago); 3 live asks
- Max buy base 73,430 (holding scroll at ask), max buy per scroll 39,186
  - 100.0% → LUK 5: 269,000 (72h n=3 conf=mid; older 269,000 (7d n=7; agrees); 1.0/day recent, 0.31/day over 39d (n=12); 0 live asks)
## Shoes
Coverage: every clean shoe + every Shoes scroll family in knowledge/ (Speed, Jump, Evasion; Lesser / Intermediate / Greater / Chaos). MSCW has no Shoes DEX or ATT scrolls. Speed, jump and avoid are matched exactly. Shoes have 5 slots.
Positive: 2 singles, 12 chains (solid listed first, top 5 overall).
### 1. Black Green-Lined Shoes 5x Lesser — EV **51,216** per item (cost 26,384, expected net sale 77,600)
- Base: ch 11 FM room 15 shop "equip,kumbi", seller 1stNhaTrang, 14,444, last seen 18:39 CET (13 min ago)
- 5× Shoes Jump Scroll: Lesser: cheapest ch 10 FM room 3 shop "Cheap stuff~", seller FightToSleep, 2,388, last seen 18:31 CET (21 min ago); 16 live asks
- Max buy base 65,660 (holding scroll at ask), max buy per scroll 12,631
  - 100.0% → JUMP 5: 80,000 (24h n=5 DIVERGES conf=low; older 65,555 (7d n=13; DIVERGES, recent kept); 5.0/day recent, 0.34/day over 39d (n=13); 2 live asks, cheapest 69,999)
### 2. Black Blue-Lined Shoes 5x Lesser — EV **22,222** per item (cost 89,328, expected net sale 111,550)
- Base: ch 35 FM room 7 shop "BKK", seller THANOO, 9,888, last seen 18:24 CET (28 min ago)
- 5× Shoes Speed Scroll: Lesser: cheapest ch 3 FM room 3 shop "~~~ Silkmoon ~~~ ~~~ Pavillion ~~~", seller Silkmoon, 15,888, last seen 18:22 CET (30 min ago); 26 live asks
- Max buy base 32,110 (holding scroll at ask), max buy per scroll 20,332
  - 100.0% → SPEED 7: 114,999 (24h n=11; 11.0/day recent, 0.85/day over 39d (n=33); 1 live asks, cheapest 133,333)
### 3. Dark Moon Shoes 5x Lesser — EV **16,766** per item (cost 99,440, expected net sale 116,206)
- Base: ch 35 FM room 15 shop "shop", seller milds, 20,000, last seen 18:43 CET (9 min ago)
- 5× Shoes Speed Scroll: Lesser: cheapest ch 3 FM room 3 shop "~~~ Silkmoon ~~~ ~~~ Pavillion ~~~", seller Silkmoon, 15,888, last seen 18:22 CET (30 min ago); 26 live asks
- Max buy base 36,766 (holding scroll at ask), max buy per scroll 19,241
  - 100.0% → SPEED 5: 119,800 (24h n=5; older 119,800 (7d n=18; agrees); 5.0/day recent, 0.46/day over 39d (n=18); 0 live asks)
### 4. Black Red-Lined Shoes 5x Lesser — EV **13,467** per item (cost 29,940, expected net sale 43,407)
- Base: ch 27 FM room 4 shop "STuff", seller ShadowEcho, 18,000, last seen 18:41 CET (11 min ago)
- 5× Shoes Jump Scroll: Lesser: cheapest ch 10 FM room 3 shop "Cheap stuff~", seller FightToSleep, 2,388, last seen 18:31 CET (21 min ago); 16 live asks
- Max buy base 31,467 (holding scroll at ask), max buy per scroll 5,081
  - 100.0% → JUMP 7: 44,749 (72h n=8; 24h 44,499 n=3; 2.7/day recent, 0.46/day over 39d (n=18); 0 live asks)
### 5. Squishy Shoes 5x Lesser — EV **10,741** per item (cost 31,939, expected net sale 42,680)
- Base: ch 23 FM room 13 shop "Overpriced", seller Pitufito, 19,999, last seen 18:24 CET (28 min ago)
- 5× Shoes Jump Scroll: Lesser: cheapest ch 10 FM room 3 shop "Cheap stuff~", seller FightToSleep, 2,388, last seen 18:31 CET (21 min ago); 16 live asks
- Max buy base 30,740 (holding scroll at ask), max buy per scroll 4,536
  - 100.0% → JUMP 5: 44,000 (72h n=5 SLOW conf=mid; older 44,000 (7d n=5; agrees); 1.7/day recent, 0.13/day over 39d (n=5); 1 live asks, cheapest 89,999)

## Risk-capped plays (4): positive only on states with <3 exact sales (no typical), ≥25% of outcomes, spend > 250,000. Plays over the cap that stay positive with those states at 0 are kept and ranked on that stricter EV (flagged RISK-CAP: n=0 at 0).
- Sai Dagger Attack Scroll: Lesser: EV 52,250, spend 360,000 — skipped (no sale data; Hikouki rule)
- Shinkita Dagger Attack Scroll: Lesser: EV 21,026, spend 349,999 — skipped (no sale data; Hikouki rule)
- Blue Avenger Overall Armor DEX Scroll: Greater: EV 16,512, spend 870,188 — skipped (no sale data; Hikouki rule)
- Blue Avenger Overall Armor DEX Scroll: Greater: EV 9,699, spend 835,978 — skipped (no sale data; Hikouki rule)

## Suspect asks dropped (198)
Excluded from costs and buy lines: ask under 50% of that variant's recent sold median, or under 50% of the next-cheapest comparable live ask / live market when sales are thin.
- Adamantium Ore (4010003) 47: under 50% of live comparable market 95 (sales thin n=0); ch 30 FM room 10 shop "^", seller smellm3f4rt, 47, last seen 18:28 CET (24 min ago)
- Animal Fur Bundle (4000062) 14,999: DIRTY: single priced like a stack (375x the sold median); ch 1 FM room 15 shop "S>spot 15k", seller CursedChild, 14,999, last seen 18:31 CET (21 min ago)
- Arrows for Bows (2060000) 0: under 50% of live comparable market 2,500 (sales thin n=0); ch 40 FM room 6 shop "Donate to a good cause", seller Shadowwings, 0, last seen 18:49 CET (2 min ago)
- Arrows for Bows (2060000) 0: under 50% of live comparable market 2,500 (sales thin n=0); ch 25 FM room 7 shop "monday funday", seller YumChanted, 0, last seen 18:45 CET (7 min ago)
- Arrows for Bows (2060000) 0: under 50% of live comparable market 2,500 (sales thin n=0); ch 4 FM room 17 shop "cheap store", seller Benzeman, 0, last seen 18:22 CET (30 min ago)
- Arrows for Bows (2060000) 0: under 50% of live comparable market 2,500 (sales thin n=0); ch 7 FM room 9 shop "CC", seller Calenna, 0, last seen 18:28 CET (24 min ago)
- Arrows for Bows (2060000) 0: under 50% of live comparable market 2,500 (sales thin n=0); ch 4 FM room 12 shop "1", seller WMJKO, 0, last seen 18:39 CET (13 min ago)
- Arrows for Bows (2060000) 1: under 50% of live comparable market 2,500 (sales thin n=0); ch 19 FM room 19 shop "19191919191919", seller SoulKirito, 1, last seen 18:26 CET (26 min ago)
- Arrows for Bows (2060000) 2: under 50% of live comparable market 2,500 (sales thin n=0); ch 12 FM room 3 shop "Scrolls n Things <3", seller Turk, 2, last seen 18:39 CET (13 min ago)
- Arrows for Bows (2060000) 4,999: under 50% of next-cheapest comparable ask 20,000 (sales thin n=0); ch 23 FM room 1 shop "S> Spot 4,999 mesos", seller WhiteBear, 4,999, last seen 18:39 CET (13 min ago)
- Arrows for Bows (2060000) 20,000: DIRTY: single priced like a stack (13333x the sold median); ch 23 FM room 16 shop "+8 wg", seller korea1, 20,000, last seen 18:24 CET (28 min ago)
- Arrows for Bows (2060000) 20,000: DIRTY: single priced like a stack (13333x the sold median); ch 23 FM room 10 shop "cheap", seller Fermin, 20,000, last seen 18:24 CET (28 min ago)
- Arrows for Bows (2060000) 30,000: DIRTY: single priced like a stack (20000x the sold median); ch 1 FM room 19 shop "overall str", seller YewTora, 30,000, last seen 18:31 CET (21 min ago)
- Arrows for Crossbows (2061000) 0: under 50% of live comparable market 27,500 (sales thin n=0); ch 40 FM room 6 shop "Donate to a good cause", seller Shadowwings, 0, last seen 18:49 CET (2 min ago)
- Arrows for Crossbows (2061000) 0: under 50% of live comparable market 27,500 (sales thin n=0); ch 25 FM room 7 shop "monday funday", seller YumChanted, 0, last seen 18:45 CET (7 min ago)
- Arrows for Crossbows (2061000) 1: under 50% of live comparable market 27,500 (sales thin n=0); ch 27 FM room 4 shop "items", seller karooolaajnn, 1, last seen 18:22 CET (30 min ago)
- Arrows for Crossbows (2061000) 22: under 50% of live comparable market 27,500 (sales thin n=0); ch 12 FM room 3 shop "Scrolls n Things <3", seller Turk, 22, last seen 18:39 CET (13 min ago)
- Arrows for Crossbows (2061000) 4,999: under 50% of live comparable market 27,500 (sales thin n=0); ch 9 FM room 1 shop "S> CHEAP SPOT <5K", seller Hyack, 4,999, last seen 18:45 CET (7 min ago)
- Arrows for Crossbows (2061000) 7,000: under 50% of live comparable market 27,500 (sales thin n=0); ch 39 FM room 1 shop "S>Spot 7k", seller ProBow, 7,000, last seen 18:33 CET (19 min ago)
- Arrows for Crossbows (2061000) 15,999: DIRTY: single priced like a stack (28827x the sold median); ch 1 FM room 16 shop "SELL SPOT CHEAP 15K", seller Hugusly, 15,999, last seen 18:49 CET (2 min ago)
- Arrows for Crossbows (2061000) 19,999: DIRTY: single priced like a stack (36034x the sold median); ch 13 FM room 1 shop "S spot", seller HoldMyPocket, 19,999, last seen 18:33 CET (19 min ago)
- Arrows for Crossbows (2061000) 25,000: DIRTY: single priced like a stack (45045x the sold median); rescan pattern: seller showed 20,000 briefly then relisted at 50,000 (48h); ch 1 FM room 12 shop "S> Spot", seller Millefiori, 25,000, last seen 18:49 CET (2 min ago)
- Arrows for Crossbows (2061000) 29,999: DIRTY: single priced like a stack (54052x the sold median); ch 1 FM room 9 shop "S>SPOT CHEAP", seller itsMiuMiu, 29,999, last seen 18:28 CET (24 min ago)
- Arrows for Crossbows (2061000) 29,999: DIRTY: single priced like a stack (54052x the sold median); ch 1 FM room 5 shop "scrolls & spot", seller Known, 29,999, last seen 18:47 CET (4 min ago)
- Arrows for Crossbows (2061000) 85,555: DIRTY: single priced like a stack (154153x the sold median); ch 1 FM room 2 shop "SPOT", seller IdleNPC, 85,555, last seen 18:45 CET (7 min ago)
- Beaded Cross Earrings (1037007) 111,111: DIRTY: rescan pattern: seller showed 111,111 briefly then relisted at 1,111,111 (48h); ch 7 FM room 3 shop "Hii", seller IanX, 111,111, last seen 18:45 CET (7 min ago)
- Black Friday Mystery Fashion Crate (5222003) 181,818: under 50% of live comparable market 1,499,999 (sales thin n=0); ch 30 FM room 3 shop "BF box toy rifle", seller imZelda, 181,818, last seen 18:26 CET (26 min ago)
- Black Knucklevest (1040058) 5,199: under 50% of live comparable market 30,000 (sales thin n=3); ch 15 FM room 9 shop "Equips & Scrolls", seller False9, 5,199, last seen 18:23 CET (29 min ago)
- Black Knucklevest (1040058) 7,000: under 50% of live comparable market 19,999 (sales thin n=2); ch 20 FM room 13 shop "equips scrolls HASCONE", seller Hascone, 7,000, last seen 18:38 CET (14 min ago)
- Black Knucklevest (1040058) 22,222: under 50% of live comparable market 44,999 (sales thin n=2); ch 4 FM room 10 shop "str cape", seller thebandit666, 22,222, last seen 18:38 CET (14 min ago)
- Black Sneak Pants (1060028) 3,000: under 50% of live comparable market 7,777 (sales thin n=3); ch 3 FM room 2 shop "low level thief", seller chairhater, 3,000, last seen 18:22 CET (30 min ago)
- Black Sneak Pants (1060028) 3,000: under 50% of live comparable market 8,900 (sales thin n=3); ch 10 FM room 3 shop "gear", seller demomo, 3,000, last seen 18:31 CET (21 min ago)
- Black Snowboard Helmet (1007328) 99,999: DIRTY: rescan pattern: seller showed 99,999 briefly then relisted at 999,999 (48h); ch 3 FM room 11 shop "nx and all", seller DarKiIIeR, 99,999, last seen 18:24 CET (28 min ago)
- Blackbull's Deed to the Land (4001006) 1,500: under 50% of live comparable market 8,999 (sales thin n=0); ch 32 FM room 4 shop "cheap scroll", seller ELjonson, 1,500, last seen 18:47 CET (4 min ago)
- Blue Potion (2000003) 200,000: DIRTY: single priced like a stack (952x the sold median); ch 4 FM room 9 shop "shoessssss", seller Anpanman77, 200,000, last seen 18:37 CET (15 min ago)
- Blue Sauna Robe (1050010) 39,999: under 50% of 24h sold median 100,000 (n=297); ch 17 FM room 5 shop "Robe etc", seller UlyssesBr, 39,999, last seen 18:33 CET (19 min ago)
- Blue Snail Shell (4000002) 97: under 50% of live comparable market 369 (sales thin n=0); ch 39 FM room 3 shop "Cheap", seller Citigroup, 97, last seen 18:35 CET (17 min ago)
- Blue Snail Shell (4000002) 110: under 50% of live comparable market 369 (sales thin n=0); ch 26 FM room 7 shop "equip and more!!", seller Silverlaki, 110, last seen 18:43 CET (9 min ago)
- Brown Cotton Shorts (1060002) 10: under 50% of 24h sold median 59 (n=5); ch 2 FM room 4 shop "Cheap Tania Sword", seller DURlAN, 10, last seen 18:35 CET (17 min ago)
- Cape Weapon Def. Scroll: Lesser (2041000) 2,444: under 50% of live comparable market 4,999 (sales thin n=0); ch 23 FM room 4 shop "Scrolls, Mano Sack, Low lv Mage EQ", seller Eckson, 2,444, last seen 18:22 CET (30 min ago)
- … 158 more omitted

## Tracked plays
### Dark Pilfer route (1× Hat ACC Int + 6× Hat ACC Lesser per hat)
- Held (ledger.csv, read-only): 0 Hat ACC Int (lines 355-363, avg —), 0 Hat ACC Lessers (lines 365/373/375, avg —), 0 clean Pilfers (line(s) [195] is Aramo's own scrolled-and-failed Pilfer, not a base). Problems: ['line 355: status SOLD, not HOLD', 'line 357: status SOLD, not HOLD', 'line 359: status SOLD, not HOLD', 'line 361: status SOLD, not HOLD', 'line 363: status SOLD, not HOLD', 'line 365: status SOLD, not HOLD', 'line 373: status SOLD, not HOLD', 'line 375: status SOLD, not HOLD']
- To use all held Ints: 0 Pilfers and 0 more Lessers.
- Hat ACC Int: ch 29 FM room 5 shop "scrolls", seller FlashyflashR, 45,000, last seen 18:31 CET (21 min ago); held Int valued at sell-now 50,440 (one-rule list 52,000 (3h n=28)).
- Hat ACC Lesser: ch 18 FM room 5 shop "ch18 fm 5", seller Diablo007, 12,000, last seen 18:41 CET (11 min ago) (15 live asks).
- **LUK 5 Pilfer** (clean 7-slot sells 233,333 (24h n=21; 21.0/day recent, 10.98/day over 39d (n=426); 0 live asks)):
  - Base ask: none live (0 live)
  - 40% → 0-slot ACC 6: too few recent sales (72h n=2; 30d n=8, hist n=9) of this exact copy; valued 219,300 = same-roll n=9 x0.85
  - 60% → 0-slot ACC 8: 369,444 (72h n=4 conf=mid; older 350,000 (7d n=7; agrees); 1.3/day recent, 0.52/day over 39d (n=20); 0 live asks)
  - Expected net sale 300,105
  - Max buy Pilfer (held Int at sell-now value, Lessers at ask): **177,665**
- **LUK 4 Pilfer** (clean 7-slot sells 14,750 (24h n=18 FALLING; 24h 14,750 n=18 vs 7d 16,777 n=132; 18.0/day recent, 19.65/day over 39d (n=762); 4 live asks, cheapest 5,000)):
  - Base ask: ch 20 FM room 7 shop "hi", seller Begae, 11,000, last seen 18:41 CET (11 min ago) (20 live)
  - 40% → 0-slot ACC 6: too few recent sales (72h n=1; 30d n=5, hist n=5) of this exact copy; valued 67,999 = same-roll n=5 x0.85
  - 60% → 0-slot ACC 8: too few recent sales (72h n=2; 30d n=8, hist n=8) of this exact copy; valued 165,277 = same-roll n=8 x0.85
  - Expected net sale 122,575
  - Max buy Pilfer (held Int at sell-now value, Lessers at ask): **135**
  - EV per hat at live asks using a held Int: **-10,865**; max Lesser 10,189; all bought at market: -5,425
### Pan Lid route (7× Shield ACC Lesser → ACC 7)
- Held: 0 lid (line 369, —), 0 Shield ACC Lessers (lines 371/386, avg —). Problems: ['line 369: status SOLD, not HOLD', 'line 371: status SOLD, not HOLD', 'line 386: status SOLD, not HOLD']
- Outcome distribution with 7 Lessers (100% each): ACC 7 with probability 100%; ACC 0-6 0%.
- 0-slot ACC ladder (sales, DEF in clean range):
  - ACC 0: too few recent sales (72h n=0; 30d n=6, hist n=8) of this exact copy (unsellable)
  - ACC 1: too few recent sales (72h n=0; 30d n=0, hist n=0) of this exact copy (unsellable)
  - ACC 2: too few recent sales (72h n=0; 30d n=1, hist n=1) of this exact copy (unsellable)
  - ACC 3: too few recent sales (72h n=0; 30d n=0, hist n=0) of this exact copy (unsellable)
  - ACC 4: too few recent sales (72h n=0; 30d n=1, hist n=1) of this exact copy (unsellable)
  - ACC 5: too few recent sales (72h n=0; 30d n=2, hist n=2) of this exact copy (unsellable)
  - ACC 6: too few recent sales (72h n=0; 30d n=10, hist n=11) of this exact copy (unsellable)
  - ACC 7: 300,000 (24h n=7; 7.0/day recent, 4.15/day over 39d (n=161); 0 live asks)
- Clean 7-slot lid sells 155,555 (24h n=95; 95.0/day recent, 81.47/day over 39d (n=3160); 3 live asks, cheapest 160,000); cheapest live clean lid: ch 6 FM room 1 shop "1", seller Sonday, 93,000, last seen 18:43 CET (9 min ago) (32 live)
- Shield ACC Lesser: ch 6 FM room 6 shop "Cheap", seller xYoong, 13,487, last seen 18:45 CET (6 min ago)
- **Held lid:** scroll it = expected net 291,000; sell lid + 7 Lessers as-is = 160,050 (one-rule list 164,999 (6h n=6)) + 7×14,550 (one-rule list 14,999 (6h n=5)) = 261,900. Scrolling beats selling by **29,100**.
- **Second lid:** max buy 196,591 (7 Lessers at the live ask as opportunity cost; 6 are held). At the cheapest live lid: EV 52,935; 25 live lids ≤ max.
  - Cheapest lid not under half the clean median: ch 6 FM room 1 shop "1", seller Sonday, 93,000, last seen 18:43 CET (9 min ago) → EV 52,935
- Alternative 7× Shield ACC Int (60%, +2): expected net sale 428,010 (0% of outcomes NO DATA valued 0); Int ask 48,888; on the held lid that is 85,794 after buying 7 Ints, vs 189,150 for the Lesser route after counting the held Lessers' sell value.
  - 0.2% → ACC 0: too few recent sales (72h n=0; 30d n=6, hist n=8) of this exact copy; valued 84,527 = same-roll n=8 x0.85
  - 1.7% → ACC 2: too few recent sales (72h n=0; 30d n=1, hist n=1) of this exact copy; valued 142,221 = math only x0.60 of theory 237,035
  - 7.7% → ACC 4: too few recent sales (72h n=0; 30d n=1, hist n=1) of this exact copy; valued 191,109 = math only x0.60 of theory 318,515
  - 19.4% → ACC 6: too few recent sales (72h n=0; 30d n=10, hist n=11) of this exact copy; valued 169,999 = same-roll n=11 x0.85
  - 29.0% → ACC 8: too few recent sales (72h n=2; 30d n=5, hist n=6) of this exact copy; valued 272,000 = same-roll n=6 x0.85
  - 26.1% → ACC 10: too few recent sales (72h n=1; 30d n=5, hist n=5) of this exact copy; valued 680,000 = same-roll n=5 x0.85
  - 13.1% → ACC 12: too few recent sales (72h n=1; 30d n=4, hist n=4) of this exact copy; valued 935,000 = same-roll n=4 x0.85
  - 2.8% → ACC 14: too few recent sales (72h n=0; 30d n=0, hist n=0) of this exact copy; valued 435,549 = math only x0.60 of theory 725,915

## NO DATA (pass result never sold in 30d) — 8212 combos; top by base liquidity
- Blue Arten (1082056) 4-slot CRIT_RATE 6 via Gloves Crit. Rate Scroll: Chaos (base 19,998, scroll 93,999)
- Blue Arten (1082056) 4-slot CRIT_RATE 4 via Gloves Crit. Rate Scroll: Intermediate (base 19,998, scroll 239,999)
- Blue Arten (1082056) 4-slot MATK 2 via Gloves Magic Attack Scroll: Lesser (base 19,998, scroll 310,000)
- Blue Arten (1082056) 4-slot WATK 3 via Gloves Attack Scroll: Greater (base 19,998, scroll 811,999)
- Blue Arten (1082056) 4-slot WATK 2 via Gloves Attack Scroll: Intermediate (base 19,998, scroll 1,900,000)
- Dark Pilfer (1002156) 6-slot ACC 2 via Hat Accuracy Scroll: Intermediate (base 6,000, scroll 45,000)
- Dark Pilfer (1002156) 6-slot ACC 3 via Hat Accuracy Scroll: Greater (base 11,000, scroll 2,888)
- Dark Pilfer (1002156) 6-slot HP 20 via Hat HP Scroll: Greater (base 6,000, scroll 1,799)
- Dark Pilfer (1002156) 6-slot HP 15 via Hat HP Scroll: Intermediate (base 6,000, scroll 19,000)
- Dark Pilfer (1002156) 6-slot HP 10 via Hat HP Scroll: Lesser (base 6,000, scroll 7,000)
- Emerald Earrings (1032007) 4-slot AVOID 3 via Earring Evasion Scroll: Greater (base 5,555, scroll 4,999)
- Emerald Earrings (1032007) 4-slot  via Earring Crit. Damage Scroll: Greater (base 5,555, scroll 66,666)
- Emerald Earrings (1032007) 4-slot CRIT_DAMAGE 5 via Earring Crit. Damage Scroll: Greater (base 5,888, scroll 66,666)
- Emerald Earrings (1032007) 4-slot CRIT_DAMAGE 4 via Earring Crit. Damage Scroll: Intermediate (base 5,888, scroll 830,000)
- Emerald Earrings (1032007) 4-slot CRIT_DAMAGE 6 via Earring Crit. Damage Scroll: Greater (base 168,888, scroll 66,666)

## Sales-history notes (40 items still thin on exact-copy states)
The 2026-12-06 backfill brought sales for the 5 watched ids and the prior 40 gap ids back to Oct 30 (about 300k new rows; market.db read-only, nothing was pulled here). Result prices still use only the 24h/72h window; long history firms n=3-6 and flags SLOW. Items below still have many exact states with <3 sales even in the backfill. Only ids whose oldest sale is after 2026-10-31 are candidates for another `mwctl.py pull sales <id> --days 90`.
- 1102008 Black Napoleon [watch]: 2001 probed exact states with <3 sales, 10 policies dropped; 15304 sales in 30d, 17911 since Oct 30 / 17969 total, oldest 2026-10-30 CET
- 1092002 Pan Lid [watch]: 1838 probed exact states with <3 sales, 2 policies dropped; 13127 sales in 30d, 17430 since Oct 30 / 17436 total, oldest 2026-10-30 CET
- 1002156 Dark Pilfer [watch]: 1151 probed exact states with <3 sales, 1 policies dropped; 18151 sales in 30d, 22431 since Oct 30 / 22431 total, oldest 2026-10-30 CET
- 1452006 Vaulter 2000 [watch]: 142 probed exact states with <3 sales, 1 policies dropped; 5258 sales in 30d, 6913 since Oct 30 / 7036 total, oldest 2026-10-30 CET
- 1082058 Aqua Brace [watch]: 324 probed exact states with <3 sales, 1 policies dropped; 5106 sales in 30d, 6858 since Oct 30 / 6981 total, oldest 2026-10-30 CET
- 1082056 Blue Arten [watch]: 145 probed exact states with <3 sales, 0 policies dropped; 19264 sales in 30d, 24800 since Oct 30 / 27917 total, oldest 2026-10-30 CET
- 1332014 Bazlud [watch]: 152 probed exact states with <3 sales, 0 policies dropped; 6935 sales in 30d, 9271 since Oct 30 / 9271 total, oldest 2026-10-30 CET
- 1332015 Shinkita [watch]: 150 probed exact states with <3 sales, 0 policies dropped; 4954 sales in 30d, 5628 since Oct 30 / 5629 total, oldest 2026-10-30 CET
- 1332016 Sai [watch] [still short: pull candidate]: 145 probed exact states with <3 sales, 0 policies dropped; 4182 sales in 30d, 4182 since Oct 30 / 4192 total, oldest 2026-11-19 CET
- 1472016 Adamantium Avarice [watch] [still short: pull candidate]: 68 probed exact states with <3 sales, 0 policies dropped; 3840 sales in 30d, 3840 since Oct 30 / 3895 total, oldest 2026-11-19 CET
- 1050029 Blue Calas [still short: pull candidate]: 11050 probed exact states with <3 sales, 22 policies dropped; 5032 sales in 30d, 5032 since Oct 30 / 5032 total, oldest 2026-11-19 CET
- 1082086 Steel Pow [still short: pull candidate]: 1486 probed exact states with <3 sales, 21 policies dropped; 2028 sales in 30d, 2081 since Oct 30 / 2081 total, oldest 2026-11-05 CET
- 1092005 Mystic Shield [still short: pull candidate]: 2364 probed exact states with <3 sales, 20 policies dropped; 1948 sales in 30d, 1948 since Oct 30 / 1948 total, oldest 2026-11-20 CET
- 1032018 Pink-Flowered Earrings: 1111 probed exact states with <3 sales, 18 policies dropped; 3831 sales in 30d, 4778 since Oct 30 / 4778 total, oldest 2026-10-30 CET
- 1372007 Cromi [still short: pull candidate]: 638 probed exact states with <3 sales, 12 policies dropped; 2445 sales in 30d, 2445 since Oct 30 / 2445 total, oldest 2026-11-23 CET
- 1372006 Fairy Wand: 1793 probed exact states with <3 sales, 11 policies dropped; 10547 sales in 30d, 13485 since Oct 30 / 13485 total, oldest 2026-10-30 CET
- 1051023 Blue Calaf: 11054 probed exact states with <3 sales, 10 policies dropped; 5318 sales in 30d, 5858 since Oct 30 / 5858 total, oldest 2026-10-30 CET
- 1060065 Brown China Pants [still short: pull candidate]: 745 probed exact states with <3 sales, 9 policies dropped; 939 sales in 30d, 939 since Oct 30 / 939 total, oldest 2026-11-20 CET
- 1082053 Adamantium Knuckle [still short: pull candidate]: 927 probed exact states with <3 sales, 7 policies dropped; 442 sales in 30d, 442 since Oct 30 / 442 total, oldest 2026-12-04 CET
- 1072128 Squishy Shoes [still short: pull candidate]: 1271 probed exact states with <3 sales, 6 policies dropped; 1350 sales in 30d, 1350 since Oct 30 / 1350 total, oldest 2026-12-05 CET
- 1050034 Blue-Lined Kismet [still short: pull candidate]: 914 probed exact states with <3 sales, 5 policies dropped; 319 sales in 30d, 319 since Oct 30 / 319 total, oldest 2026-12-03 CET
- 1082000 Work Gloves [still short: pull candidate]: 342 probed exact states with <3 sales, 4 policies dropped; 7957 sales in 30d, 7957 since Oct 30 / 8039 total, oldest 2026-11-25 CET
- 1442007 The Nine Dragons: 139 probed exact states with <3 sales, 4 policies dropped; 2197 sales in 30d, 2460 since Oct 30 / 2460 total, oldest 2026-10-30 CET
- 1402008 Lion's Fang [still short: pull candidate]: 148 probed exact states with <3 sales, 4 policies dropped; 331 sales in 30d, 331 since Oct 30 / 331 total, oldest 2026-12-03 CET
- 1082043 Red Noel [still short: pull candidate]: 601 probed exact states with <3 sales, 4 policies dropped; 233 sales in 30d, 233 since Oct 30 / 233 total, oldest 2026-12-01 CET
- 1040067 Dark Shadow: 1536 probed exact states with <3 sales, 3 policies dropped; 10399 sales in 30d, 12669 since Oct 30 / 12669 total, oldest 2026-10-30 CET
- 1102004 Green Napoleon [still short: pull candidate]: 2598 probed exact states with <3 sales, 3 policies dropped; 5432 sales in 30d, 5432 since Oct 30 / 5437 total, oldest 2026-11-25 CET
- 1382005 Arc Staff: 317 probed exact states with <3 sales, 3 policies dropped; 4385 sales in 30d, 5363 since Oct 30 / 5363 total, oldest 2026-10-30 CET
- 1082002 Steel Fingerless Gloves: 496 probed exact states with <3 sales, 3 policies dropped; 1701 sales in 30d, 3750 since Oct 30 / 3751 total, oldest 2026-10-30 CET
- 1072110 Black Green-Lined Shoes [still short: pull candidate]: 1108 probed exact states with <3 sales, 3 policies dropped; 1183 sales in 30d, 1183 since Oct 30 / 1204 total, oldest 2026-12-05 CET
- 1040075 Brown China [still short: pull candidate]: 350 probed exact states with <3 sales, 3 policies dropped; 306 sales in 30d, 306 since Oct 30 / 306 total, oldest 2026-12-02 CET
- 1061075 Brown Moon Pants [still short: pull candidate]: 646 probed exact states with <3 sales, 3 policies dropped; 263 sales in 30d, 263 since Oct 30 / 263 total, oldest 2026-12-01 CET
- 1462007 Rower [still short: pull candidate]: 118 probed exact states with <3 sales, 2 policies dropped; 440 sales in 30d, 440 since Oct 30 / 440 total, oldest 2026-12-04 CET
- 1002084 Red Starry Bandana [still short: pull candidate]: 389 probed exact states with <3 sales, 2 policies dropped; 337 sales in 30d, 337 since Oct 30 / 337 total, oldest 2026-12-03 CET
- 1002178 Green Sonata [still short: pull candidate]: 393 probed exact states with <3 sales, 2 policies dropped; 205 sales in 30d, 205 since Oct 30 / 205 total, oldest 2026-11-29 CET
- 1032005 Red Cross Earrings: 2427 probed exact states with <3 sales, 1 policies dropped; 7176 sales in 30d, 13778 since Oct 30 / 13778 total, oldest 2026-10-30 CET
- 1002146 Brown Guiltian: 1568 probed exact states with <3 sales, 1 policies dropped; 6411 sales in 30d, 7411 since Oct 30 / 7411 total, oldest 2026-10-30 CET
- 1472014 Steel Avarice [still short: pull candidate]: 145 probed exact states with <3 sales, 1 policies dropped; 4016 sales in 30d, 4016 since Oct 30 / 4016 total, oldest 2026-11-25 CET
- 1302011 Red Whip [still short: pull candidate]: 453 probed exact states with <3 sales, 1 policies dropped; 2155 sales in 30d, 2155 since Oct 30 / 2155 total, oldest 2026-11-25 CET
- 1432006 Serpent's Tongue [still short: pull candidate]: 77 probed exact states with <3 sales, 1 policies dropped; 779 sales in 30d, 779 since Oct 30 / 779 total, oldest 2026-11-25 CET

## Assumptions
- Clean slot count is empirical: the highest slot value with ≥3 sales in 30d (MeowDB base slots only cached for 9 items).
- Result prices use IDENTICAL copies only: same slots left, same value on every stat field; no clean-range mixing. The PRICE is 24h if n≥5, else 72h; under 3 exact sales in 72h = no price (7d/30d/hist are not used as the price).
- A recent window of n=3-6 is shown next to the older median (7d / 30d / since Oct 30). Disagree by >15% → DIVERGES, recent kept, confidence lowered. THIN = recent n<5 with no long-history support. SLOW = recent price but <8 exact sales since Oct 30. FALLING is same-roll only (24h vs 7d of that copy).
- Plays are dropped when a main result state (≥10% of outcomes for chains, ≥25% unsellable-end mass for optimal policies, the pass state or a ≥50% fail state for singles) has no recent (24h/72h n≥3) exact-copy price.
- Bankroll is gross spend (failed items resold are not netted out). Chains assume all slots are used; no stop rule.
- Market depth: '/day' = sales of that exact result per day in the window; 'live asks' = competing listings now (typo/bait asks already dropped).
- Steel Slain (1472018) is hard-excluded and never scored.
