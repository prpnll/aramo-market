# Glove scrolling EV: 4-slot-left Steel Pow (Aramo / Ryan, Windia)
Written 2026-11-26 ~20:45 CET (Europe/Berlin). Model script: `/workspace/maple/scripts/glove_scroll_ev.py` (pure maths, prices are inputs).
**Price exception:** this KB normally holds no prices. The price figures below are PROVISIONAL snapshots from the Market Collector's local `market.db` (read-only file read, no API call, meso.watch not used), pulled ~2026-11-26 20:26 CET. Replace them with Flip Scout's live numbers before acting. I only provide information; this is not a buy/sell instruction.

## Verdict draft: NO, do not scroll with market-bought attack scrolls. Sell (or list) the two 4-slot Pows. [model result, provisional prices]
- Every market-bought strategy has negative EV versus selling. At cheapest asks (Lesser 550k, Intermediate 1.3M, Greater 420k): best fixed plan 4x Lesser = -260k vs selling at 40-50k; 4x Intermediate = -1.39M; 4x Greater = -1.10M. The optimal stop/continue policy is "stop" (sell now) at both ask and recent-sale prices.
- Why: the whole value of a scrolled Pow is priced into the scroll prices. A Pow worth ~45k clean-burned needs scrolls costing 1.3-1.7M each (60%) or 550-600k each (100%).
- The purchase prices (80k, 120k) are sunk. The decision is only: net sale now (~38.8k at 40k, 3% fee; exact-variant comps median 49k, so ~47.5k net) vs EV(scroll plan) minus scroll cost.
- Conditions that flip it to YES: (a) Gloves Attack Scrolls cost at or below the break-even prices in table 3 (Lesser <= ~474k, Intermediate <= ~942k for a 4-scroll run, Greater <= ~135k), or (b) Ryan has an account character that can buy **Gloves Attack Scroll: Lesser at 40,000 from the Citizenship shop** (Grade 9 "Guardian of the Village", Lv 52+, Henesys or Kerning). Those Lessers are tradable within the account only [OFFICIAL S:NX-48255]. 4x Lesser at 40k = 160k for a sure +4 W.ATK; +4 Pows (0 slots) sold at median 2.0M (n=17, 1.5M-2.5M), so net ~1.94M - 160k = ~+1.7M per Pow. Unknowns: does Ryan have a Lv 52 citizen, per-day purchase limits, whether the shop copies work on a trade-from-alt basis (see gaps). Aramo (Lv 38) cannot do this.
- Aramo cannot use the Pow himself: Lv 60, DEX 50, LUK 110, Thief [COMMUNITY: MeowDB item-db/2476, 2026-11-26]. Aramo is Lv 38 with base DEX 34 / LUK 168 (character/aramo.md).

## 1. Steel Pow facts (MSCW)
- Thief gloves, item id 1082086. Req Lv 60, DEX 50, LUK 110. NPC sell 18,000. Source: quest reward (John's Present). 5 upgrade slots. [COMMUNITY: MeowDB item-db/2476; metacw; maplestory.quest; sixpath; mesos.guide; accessed 2026-11-26]
- Base stats (average): DEX +6, W.DEF +26, **Crit Rate +3%**. "CR 3" = Crit Rate 3%, the item's base crit stat, not a scroll result. [COMMUNITY, same sources]
- Roll ranges: DEX 5-7, W.DEF 23-29, Crit Rate 2-4 (classic 10% cap-5 formula, equip_roll_stats). **CONFLICT:** `items/thief-gloves.md` says Crit Rate is fixed; Windia sales show crit 2, 3 and 4 on unscrolled 5-slot copies (crit 4 / 5-slot sold at median 1.2M, n=43, so the rare +1 crit roll is valued), so crit rolls 2-4. [COMMUNITY: gear-thief.md range 2-4; market.db sales 2026-11-05..26]
- DEX 6 / W.DEF 26 / CR 3 = exactly the average roll (not good, not bad). Variants that sell for more: DEX 7 4-slot 89,999 (11-26 10:03); crit 4 4-slot median 165k (n=8).
- Your copies: "4 slots left" on a 5-slot item = 1 slot already burned by a failed scroll, no W.ATK added (thief-gloves.md). The 4-slot variant is a different (cheap) market from clean 5-slot (median 170k, n=780).

## 2. Glove scrolls in MSCW [COMMUNITY: MeowDB items API raw, 2026-11-26; Nexon guide for mechanics]
Gloves have only 4 scroll families: Attack, Magic Attack, Crit Rate, Accuracy. **No Glove DEX/LUK/STR/DEF scroll exists.** There are no White Scrolls, Clean Slates or 30%/70% dark scrolls in MSCW (community data; Nexon's guide lists none) [COMMUNITY S:MSC-SCROLLTIERS], so a burned slot cannot be recovered.
| Scroll (Gloves) | Rate | Gain | On fail | Source (MeowDB) |
|---|---|---|---|---|
| Attack Lesser | 100% | +1 W.ATK | n/a | NPC (Citizenship Grade 9, 40k, account-only), mob |
| Attack Intermediate ("60%") | 60% | +2 | scroll lost, slot used, item safe | mob, quest |
| Attack Greater ("10%") | 10% | +3 | same | mob, quest, box |
| Attack Chaos | 10% | +4 | 50% item destroyed | mob |
| Crit Rate Lesser / Inter / Greater / Chaos | 100 / 60 / 10 / 10% | +1 / +2 / +3 / +4 | Chaos 50% destroy | craft (Arcforge 9) / mob+quest |
| Magic Attack, Accuracy | irrelevant for a thief | | | |
- Every attempt, pass or fail, uses one upgrade slot. [OFFICIAL S:NX-GUIDE-46102, accessed 2026-11-26]. Scroll success rates and stat gains are [COMMUNITY] (printed on the scrolls). Nexon calls these "10% / 60% / 100%" scrolls.
- "Some Chaos scrolls" destroy the item on fail [OFFICIAL]; the 50% destroy flag is [COMMUNITY] (MeowDB, all 52 Chaos scrolls). So Chaos = 10% win, 45% item destroyed, 45% nothing but slot lost.
- Glove W.ATK is never present on an unscrolled glove, so any W.ATK on a Pow is scrolled (scroll-system.md).

## 3. Outcome tables (4 slots left, same scroll each time, no early stop)
P(k successes) over 4 attempts. W.ATK added in brackets. Slots always end at 0.
| Plan | Distribution of added W.ATK | Expected +ATT | Cost (n scrolls) |
|---|---|---|---|
| 4x Lesser (100%) | +4: 100% | 4.0 | 4 x P_L |
| 4x Intermediate (60%) | +0 2.56% · +2 15.36% · +4 34.56% · +6 34.56% · +8 12.96% | 4.8 | 4 x P_I |
| 4x Greater (10%) | +0 65.61% · +3 29.16% · +6 4.86% · +9 0.36% · +12 0.01% | 1.2 | 4 x P_G |
| 2x Inter | +0 16% · +2 48% · +4 36% | 2.4 | 2 x P_I |
| 3x Inter | +0 6.4% · +2 28.8% · +4 43.2% · +6 21.6% | 3.6 | 3 x P_I |
| 1x Inter / 1x Greater | +0 40% · +2 60% / +0 90% · +3 10% | 1.2 / 0.3 | P_I / P_G |
| 60% then 10% mixes (IIGG) | calculable with the script (`fixed(prices,V,'IIGG')`) | | 2 P_I + 2 P_G |
| Stop early | dynamic program (script `solve`) | | |
Break-even scroll price per scroll (price at which EV equals selling now at 46k gross / 44.6k net), using the sale-value curve in table 4:
| Plan | E[net sale] | Max price per scroll to break even | Current ask / recent sale (provisional) |
|---|---|---|---|
| 4x Lesser | 1.94M | **~474k** | ask 550k · sales ~600k (Citizenship route: 40k, far below) |
| 4x Intermediate | 3.81M | **~942k** | ask 1.3M (next 1.5M) · sales ~1.7M |
| 3x Intermediate | 1.94M | ~631k | same |
| 2x Intermediate | 0.97M | ~461k | same |
| 1x Intermediate | 0.34M | ~299k | same |
| 4x Greater | 0.58M | **~135k** | ask 420k · sales ~550-600k |
| 1x Greater | 0.14M | ~98k | same |
All current market prices sit 1.2x to 4x above break-even, so no market-bought plan wins.

## 4. Sale value of the finished Pow (slots 0, crit 3, DEX/W.DEF ~average): Windia sales medians [provisional, `market.db` sales 2026-11-05..26]
| Added W.ATK | Median sale | Range | n | Notes |
|---|---|---|---|---|
| +0, 4-slot burned (your Pows now) | 50k (exact variant DEX6/WDEF26/CR3: 49k, n=47) | 20k-475k | 122 | recent days ~40k; 4 sales at 39,999 on 11-26; ask floor ~19-36k |
| +0, 0 slots | ~46k | n=2 | 2 | thin |
| +2, 0 slots | 559k | 489k-800k | 5 | |
| +2, 3 slots left | 884k | 600k-1.0M | 12 | slots-left premium exists (a buyer can keep scrolling) |
| +4, 0 slots | **2.0M** | 1.5M-2.5M | 17 | |
| +5, 0 slots | 2.9M | 2.8M-3.15M | 4 | |
| +6, 0 slots | **4.49M** | 4.0M-6.9M | 25 | |
| +7, 0 slots | 5.56M | 5.3M-6.0M | 3 | |
| +8, 0 slots | **12.4M** | 11.0M-13.6M | 6 | only 6 sales |
| +9 and above | no sales | | 0 | single asks only: +10 50M, +11 88M (not sales) |
No comps for +1 and +3 sales: interpolated geometrically (+1 ~156k, +3 ~1.03M net). Model treats unsold tails (+9 and above) as equal to the +8 median by default (conservative); optimistic case uses 25M / 50M / 88M and still leaves every fixed plan negative at asks. Only the optimistic-tail dynamic program (start with Greater at the 420k ask, stop on a hit) edges ahead, by about +82k, and that rests on unsold +9 to +12 asks of 25-88M and is a 10% lottery per 420k scroll; at recent-sale prices it is also a stop.
Crit scrolling, for completeness: crit-scrolled Pows (0 slots, no W.ATK) sold at crit 6: ~199k, crit 7: 261k (n=6), crit 8: 375k, crit 9: 567k (n=10), crit 11: 2.47M (n=2), crit 13: 3.7M (n=4). 4x Crit Lesser (+4, crit 7) costs ~4 x 47-57k = ~190-230k for a sale of ~261k gross (~253k net): a wash at +10k to +50k over selling; thin comps (n=6, range 180k-389k). Crit Greater 10% and Chaos (45% destroyed) are negative against the 40k floor.

## 5. EV formula (plug in Flip Scout numbers)
Inputs: P_L, P_I, P_G (cheapest listing, or median sale if buying in bulk), sale values V(w) for w = 0..8+ (tier medians from table 4, refreshed), store fee f = 0.03.
- Fixed plan with n scrolls of type k (success p_k, gain a_k, price P_k): EV = sum over j=0..n of C(n,j) p_k^j (1-p_k)^(n-j) x (1-f) x V(j x a_k) - n x P_k.
- Compare with: EV_sell = (1-f) x V_burned4slot (~40-50k gross).
- SCROLL if EV - EV_sell > 0 by a margin (suggest at least 30% of EV_sell and a median comp with n >= 5 for the top tiers, because the +8 tier has only 6 sales and carries ~30% of the 4x-Inter EV).
- Stopping rule (dynamic program, `solve()`): at each state (w, slots left) compare V(w) net vs the best EV of one more scroll. Example result at current prices: stop immediately.
- Variance note: 4x Intermediate: 12.96% chance of +8 (12.4M), but 2.56% to land +0 and lose 5.2-6.8M of scrolls on a 45k item.
Provisional price inputs (market.db, ~2026-11-26 17:55 to 20:26 CET): Gloves Attack Lesser ask 550k (sales 590-620k, last sale ~11:38 CET so stale), Intermediate ask 1.3M (next 1.5M; 7-day typical 1.47M; recent sales 1.60-1.80M ~17:52 CET), Greater ask 420k (7-day typical 450k; sales 500-600k ~17:55 CET), Chaos ask 8.2M (no sales). Crit Lesser ask 47k (typical 57k), Crit Inter ask 170k, Crit Greater ask 25k, Crit Chaos ask 42k (typical 58k).
Prices needed live from Flip Scout: cheapest ask + 5 latest sales for Gloves Attack Lesser / Intermediate / Greater; latest sales of scrolled Pows at +2 / +4 / +6 / +8 (slots 0) and +2 (3 slots); current ask floor and last 5 sales for 4-slot DEX6/WDEF26/CR3 Pows.

## Open questions (also in gaps.md)
- Does Ryan have an account character at Lv 52+ with Citizenship Grade 9 (or one that can reach it)? That is the only route that makes 4x Lesser at 40k each work. Also: per-day purchase limit, and whether the account-tradable shop scroll can be traded between characters at all in practice (S:NX-48255 says "tradable within account").
- Does the +8 tier (12.4M median) hold? n=6 only; asks for +8 are 11.5M-16.5M.
- Why Lesser Attack sells at ~600k when the Citizenship shop sells it at 40k: supply must be bound by the Lv 52 / Grade 9 gate and account-only trade, not by drops. (Not verified.)
- Whether slots-left premium (+2 with 3 slots 884k vs +2 with 0 slots 559k) applies at higher tiers (only one +4 / 2-slot sale at 2.79M).
- Crit Rate range conflict (fixed vs 2-4); the data supports 2-4.
