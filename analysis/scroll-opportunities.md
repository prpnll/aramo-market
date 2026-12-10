# Scroll opportunities, v1 (Dec 10, 2026)

**Status: PRE-PATCH REFERENCE.** Every number comes from Windia sales Nov 25 to Dec 9 15:00 UTC (the 14 days before the v3.0.0 maintenance). As of Dec 10 no post-patch sales or listings exist anywhere (checked on the server's market.db and the mesos.watch feed). A play below becomes a real call only after post-patch sales confirm its prices. Until then, buy nothing on this list.

Script: `analysis/scroll_plays.py` (re-run any time; output in `analysis/out/`). Every number below can be traced to it.

## How plays are priced
- **Play** = buy a clean copy (all slots left, usual roll), use every slot on one scroll family and tier, sell the finished copy.
- **Cost** = median sale of clean copies at the usual roll + slots × median sale of the scroll.
- **Result value** = median sale of 0-slot copies with exactly that stat and nothing else scrolled, minus the 3% store fee. A finished state needs at least 3 sales, or it borrows the price of the next lower state and the play is labeled a gamble.
- **Odds** (from the scroll text): Lesser 100%, Intermediate 60%, Greater 10%. Failed L/I/G never destroy the item. Chaos is left out (45% chance to destroy per attempt).
- **Checks on every play:**
  - the low case (25th-percentile sale prices)
  - a 20% price drop
  - the chance of a loss
  - how many of the likely result sell per week
  - the same play on the last 7 days only
- **CALCULATED** means: every outcome is priced from its own sales, there's no loss chance at median prices, it stays profitable at the low price, and the result sells at least 2 a week. Anything else is a **GAMBLE**, with the reason given.

## The big finding: citizenship-shop scrolls, not market scrolls
At market scroll prices, scrolling gloves loses money. Gloves Attack Lesser sold for a median **650,000** each, so 5 of them on Work Gloves cost 3.25M, and the finished 5-ATT gloves sold for 3.05M. Glove plays using Intermediate and Greater lose more, with a 66–92% chance of a loss.

The same scroll costs **40,000** at the Henesys or Kerning citizenship shop at grade 9 (Guardian of the Village, Lv 52). Since Nov 17 those shop scrolls can move between characters on the same account. With shop scrolls:

| Play | Cost | Typical sale (after fee) | Profit each | Low case | Finished copies sold/week |
|---|---|---|---|---|---|
| Work Gloves + 5 Gloves Attack Lesser | 202,000 | ~2.96M | **~2.76M** | 2.60M | ~60 |
| Dark Cleave + 5 Gloves Attack Lesser | 248,000 | ~3.10M | **~2.86M** | 2.74M | ~37 |
| Blue Arten + 5 Gloves M.ATK Lesser | 220,000 | ~0.87M | ~0.65M | 0.56M | ~46 |
| Blue Sauna Robe + 10 Overall STR Lesser (grade 7, Lv 42) | 476,000 | ~1.65M | ~1.17M | 0.71M | ~3.5 (GAMBLE: thin) |

This is a different scale from everything else on the list, which tops out around 50–130k per item. It explains why the market scroll costs 650k: supply is gated by Lv 52 and grade 9.

**Ryan's account, checked in game Dec 10:** Aramo is **Lv 40**, a Kerning City citizen at **Helpful Stranger (grade 3), 58.75%** of the way to grade 4. No Henesys progress. Mesos on hand: 10,491,442.
- **To reach grade 9:** about 29,150 more contribution: 1,650 to finish grade 4, then 4,500 + 5,000 + 5,500 + 6,000 + 6,500. You also need Lv 52.
- **Estimated time:** one daily plus the weekly earns about 2,100/week now and about 3,900/week by grade 8, so roughly **9–11 weeks**. ESTIMATE: it assumes one daily a day and the reward rates from the notes, and how many dailies are allowed per day is UNKNOWN.

**Still UNKNOWN:**
- Whether the shop has a daily or weekly purchase limit (open since Nov 26; I found none in the notes).
- Whether the patch changed the shop.

Even before Lv 52 there are interim unlocks: grade 7 (Lv 42, Overall LUK/INT Lesser at 40k in Kerning) and grade 5 (Lv 32, Topwear and Bottomwear DEF Lesser at 20k). But the market already sells those two DEF scrolls cheaper (about 7.5k and 9k).

## Calculated plays (pre-patch, need post-patch confirmation)
All use Lesser scrolls, so nothing can fail. The only risk is the sale price.

| Play | Cost | Profit each (median) | Low case | 7-day check | Result sold/week | Note |
|---|---|---|---|---|---|---|
| Pan Lid (W.DEF 44) + 7 Shield DEF Lesser | ~300k | ~40k | ~16k | ~39k | ~25 | You own 2 Pan Lids. Best calculated fit, and it matches the Dec 9 table's P1. |
| Dark Pilfer + 7 Hat MP Lesser | ~83k | ~46k | ~14k | ~41k | ~3.5 | Small, cheap. |
| Black Green-Lined Shoes + 5 Shoes Jump Lesser | ~28k | ~23k | ~15k | ~23k | ~12 | Small, cheap, fast. |
| Black Red-Lined Shoes + 5 Shoes Jump Lesser | ~32k | ~13k | ~9k | ~13k | ~11.5 | |
| Brown Jangoon Shoes + 5 Shoes Jump Lesser | ~29k | ~25k | ~24k | ~25k | ~3 | Clean base is thin (62 sales). |
| Old Raggedy Cape + 5 Cape W.DEF Lesser | ~16k | ~22k | ~6k | ~22k | ~3.5 | |
| Blue Icarus Cape + 5 Cape INT Lesser | ~640k | ~133k | ~96k | **~73k** | ~28 | Loses money if prices fall 20%. The 7-day profit is about half, so prices were already falling. Borderline. |

## Labeled gambles (each with the reason)
| Play | Cost | Profit each (median) | Why it's a gamble |
|---|---|---|---|
| Mystic Shield + 7 Shield Accuracy Intermediate | ~670k | ~122k | 29% chance of a loss; negative at the low price. |
| Pan Lid + 7 Shield Accuracy Intermediate | ~510k | ~74k | 58% chance of a loss. |
| Dark Shadow + 7 Topwear DEF Lesser | ~103k | ~159k | The finished state has almost no sales of its own (about 1 a week); priced from a lower state. |
| White Napoleon + 5 Cape STR Lesser | ~370k | ~67k | Profit gone at the low price. |
| Black Napoleon + 5 Cape LUK Lesser | ~1.05M | ~17k | Needs 1M+ for a 17k margin; −196k if prices drop 20%. Skip. |
| Work Gloves / Dark Cleave with Greater or Intermediate Gloves Attack | 4–10M | negative | Market scrolls cost too much (see the big finding). |

## Recovery plan: when an attempt goes wrong
**Lesser plays can't fail, so "going wrong" means the finished item doesn't sell.**
1. List at the median from the table.
2. After 24 hours unsold, drop to halfway between the median and the low case.
3. After 48 hours, drop to the low case. Its profit is still positive for every calculated play except Blue Icarus.
4. If that doesn't sell within 72 hours, hold and log it as unsold stock. Don't sell below cost unless the reserve needs the cash.

**Intermediate and Greater gambles (shield accuracy):**
- Decide before each scroll, not after.
- If the first 3 Intermediate scrolls on a 7-slot shield give 0–1 passes, stop paying for Intermediates and finish the remaining slots with Lessers. The item is now a cheaper Lesser play with a known result, and you stop the bleeding instead of chasing.
- Never take a gamble when its worst case would cut into the reserve (2.5M provisional).

**After 2 losing plays in a row of the same type:** switch to the cheapest calculated play (Black Green-Lined Shoes: 28k cost, about 12 a week) until a post-patch price check shows the bigger play still works.

**Also:** your 37 unsold rows (4.6M at cost) are part of recovery. Before buying new bases, check whether any held item fits a play above. The Pan Lids already do.

## v2 additions (Dec 10): mixed routes and lucky clean rolls
Script: `analysis/scroll_routes.py`. For every base, scroll family and clean starting roll, it picks the best move before every slot: Lesser, Intermediate, Greater, or stop and sell now, using the prices of partly scrolled copies too. Each route is also re-run on the last 7 days only. The table keeps only routes that pass every check in both windows. 21 do, out of 262 profitable routes; all are still pre-patch reference.

### Routes that passed both windows (best first)
| Buy (clean roll) | Route | Cash needed | Profit (14d / 7d) | Low case | Result sells/wk | Note |
|---|---|---|---|---|---|---|
| **Pan Lid W.DEF 45–46** | 7 Shield DEF Lesser | ~320–350k | ~67k / ~77k | ~48–56k | 23–48 | A better start than the usual 44 roll (40k). **Your 2 Pan Lids (W.DEF 46) fit this: about 67k each.** |
| Pan Lid W.DEF 42–43 | 7 Shield DEF Lesser | ~235–255k | ~46–55k / ~60k | ~35–39k | 20–41 | Cheaper version. |
| Squishy Shoes (Speed 0) | **1 Greater Speed first, then 4 Lessers** | ~40k (up to 440k on the rare lucky path) | ~107k / ~104k | ~17k | 8 | The mixed route beats Lessers only (29k). The Greater costs 11k; if it fails, you just continue with Lessers. |
| Blue Moon Shoes Speed 3 | 5 Shoes Speed Lesser | ~99k | ~144k / ~144k | ~76k | 2 | Thin: the start is priced on 27 sales. |
| Black Blue-Lined Shoes Speed 3 | 5 Shoes Speed Lesser | ~162k | ~69k / ~69k | ~32k | 8.5 | |
| Wizard Wand M.ATK 66 | 7 Wand M.ATK Lesser | ~548k | ~142k / ~142k | ~34k | 4 | Mage item; the start is priced on 24 sales. |
| Cromi M.ATK 86 | 7 Wand M.ATK Lesser | ~3.33M | ~213k / ~254k | ~67k | 24.5 | Big cash for the margin; ties up a third of the bankroll. |
| Bazlud W.ATK 67 | 7 Lessers | ~729k | ~85k / ~96k | ~47k | 24.5 | |
| Steel Slain W.ATK 32 (a low roll) | 2 Claw Attack Lesser, then **sell with 5 slots left** | ~528k | ~239k / ~394k | ~11k | 12.5 | Odd but consistent: 34-ATT 5-slot copies sell well. The thin low case says check post-patch first. |
| Black Green-Lined Shoes, Brown Jangoon, Black Red-Lined, Old Raggedy Cape | 5 Lessers | 16–32k | 13–25k | 6–24k | 3–12 | The small, cheap, safe plays from v1, confirmed. |

Left out as a data artifact: "Work Gloves + 1 Greater ACC, then sell". It says a failed 4-slot glove sells above a clean one, which doesn't make sense; I'll recheck it on post-patch data.

The highest-profit routes overall (Lion's Fang, Steel Slain 36, Blue Calas, Olympus, all Intermediate chains) are **gambles**: 46–72% chance of a loss and worst cases of −1.5M to −4.6M. They're in `analysis/out/scroll_routes_14d.json` if you ever want one, but none fits a 10.5M bankroll with a 2.5M reserve.

### Lucky clean rolls: the biggest price gaps in the market
A clean copy one or a few points above the usual roll sells for far more than the usual one. Examples, median clean sale prices:

| Item | Usual roll → price | Lucky roll → price (sold/wk) |
|---|---|---|
| Black Napoleon (LUK) | 3 → 300k (1,882/wk) | 4 → **1.45M** (129/wk) |
| Steel Slain (W.ATK) | 34 → 1.36M | 36 → 3.2M (85/wk); 37 → 6.5M (42/wk) |
| Sai (W.ATK) | 67 → 179k | 70 → 1.98M (104/wk); 71 → 3.9M (43/wk) |
| Pink-Flowered Earrings (Crit Dmg) | 5 → 800k | 6 → 2.5M (48/wk) |
| Shinkita (W.ATK) | 68 → 400k | 71 → 1.7M (51/wk) |
| Olympus (W.ATK) | 70 → 70k | 74 → 1.45M (20/wk) |
| Adamantium Avarice (W.ATK) | 29 → 69k | 32 → 1.29M (3.5/wk, thin) |

**What this means for making money:** the gap itself isn't profit; these prices are fair. Profit comes when a seller lists a lucky roll near the usual-roll price, because they didn't check the stats. That's an **alert job**: a mesos.watch alert for "clean, roll ≥ X, price ≤ Y" on these items. Every hit is a resale at a known price, with no scrolling risk. Suggested limits once post-patch prices exist: buy at or below about 70% of the lucky roll's low-case (p25) price, so there's room for the 3% fee and a price dip.

## What happens next
1. When post-patch sales start, re-run on post-patch data only and replace every number here. That's when plays become real calls.
2. Answer the citizenship questions. If a Lv 52 route is realistic, it's the largest lever found so far, and it deserves its own plan: leveling time vs a 2.7M-per-glove margin.
3. Done in v2 (above).
4. **Lucky-roll alerts drafted (Dec 10):** 9 mesos.watch alerts, ids 11517–11525, created and **switched off** (`analysis/lucky-roll-alerts.json`). Each one matches only clean copies (all slots left) at or above the lucky roll, priced at or under 70% of that roll's pre-patch low-case sale price:
   - Black Napoleon LUK ≥4 at ≤933k
   - Steel Slain ATT ≥36 at ≤2.16M
   - Sai ATT ≥70 at ≤1.29M
   - Pink-Flowered Earrings Crit Dmg ≥6 at ≤1.40M
   - Shinkita ATT ≥71 at ≤1.05M
   - Olympus ATT ≥74 at ≤979k
   - Cromi M.ATK ≥86 at ≤1.95M
   - The Nine Dragons ATT ≥78 at ≤1.75M
   - Lion's Fang ATT ≥76 at ≤699k

   These caps are provisional. They get reset from post-patch prices before any of them is switched on.
