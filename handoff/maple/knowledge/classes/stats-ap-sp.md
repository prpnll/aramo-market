# Character stats, AP and SP — what Nexon says and what the community adds
## [OFFICIAL] Nexon Maple Guide "Character Stats" (S:NX-GUIDE-46103, https://www.nexon.com/maplestory/game/mscw/maple-guides/all/46103/character-stats, accessed 2026-11-26)
The guide is qualitative: **it gives no numeric formulas.** Facts:
- **AP:** 5 per level, plus extra AP at certain job advancements. AP can go into HP, MP, STR, DEX, INT, LUK. Each AP in a main stat = +1; **HP/MP gained per AP depends on the job**. Left click adds 1, right click adds several.
- **STR**: main stat for Warriors; raises Warrior damage, slightly Bowman and Thief damage; also raises Weapon DEF.
- **DEX**: main stat for Bowmen; raises Bowman damage, slightly Warrior and Thief damage; raises **Accuracy for non-Magician classes**.
- **INT**: main stat for Magicians; slightly raises Magician damage and Accuracy; raises **Magic Attack**; slightly raises Magic DEF.
- **LUK**: main stat for Thieves; raises Thief damage; raises **Evasion**, slightly Accuracy, and **reduces EXP lost on death**.
- **AP Reset Scroll** resets all stats, **including AP spent on HP/MP**; sold in the Cash Shop or from events.
- **SP:** 1 per level for Lv 1–9 (Beginner skills only); **3 per level above Lv 10**; **+1 extra SP when you pick the 1st and 2nd job**. **SP Reset Scroll** resets all skills and refunds full SP except Beginner skills; Cash Shop or events. All Lv 10+ characters have enough SP to max the Beginner skills.
- Check against community counts: 40 levels × 3 + 1 = 121 SP for Lv 31–70 (S:MEOWDB-* "121 SP"), consistent with the official 3 + 1 rule. The exact level at which each job's +1 and the Lv 30 level-up SP land is unknown / to verify.
- Hotkeys: [S] stats, [K] skills, [E] equipment, [I] inventory.
- Official on "AP matters" (S:NX-GUIDE-46485): you will **not** get enough SP to max all 1st/2nd-job skills, and equipment stat requirements may force AP outside your main stat. This supports DEX-gated claws and weapon-DEF-gated Warrior builds in the class files.
## [COMMUNITY] formulas (numeric; MeowDB, accessed 2026-11-26)
- Thief base ACC = floor((1.2×DEX + 2×Lv + 0.6×LUK)×0.25 + 15). Warrior base ACC = floor((1.2×DEX + 2×Lv + 0.6×LUK)/2.5 + 10). Hit rate: L = max(0, mobLv − Lv); A = ACC×100/(10L+255); D = A − mob Avoidability. [COMMUNITY] S:MEOWDB-ASSASSIN, S:MEOWDB-WARRIOR. Consistent in direction with the official text (DEX main accuracy source, LUK slight).
- Old-GMS HP wash is impossible in MSCW (only an all-stat AP Reset) [COMMUNITY] S:METACW-HPWASH. This is consistent with the official AP Reset Scroll text above.
- Max HP Increase (Warrior) is %-based; MP/level is flat per class [COMMUNITY] S:METACW-HPWASH.
