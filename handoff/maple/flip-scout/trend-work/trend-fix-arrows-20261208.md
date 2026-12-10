# Trend fix: RMT arrows + low-price EV rounding (dr eggbot, 2026-12-08)

Backups: `trend.py.bak-20261208-arrows`, `research_rules.py.bak-20261208-arrows`.
market.db opened read-only. No alerts, switches, or posts touched. Evaluation time fixed at 2026-12-08 11:16 CET.

## Bug 1: RMT sales taken as the real level (Arrows for Bows)
- Where: `research_rules.py:400` (old) `t, p = int(t), int(p)` in `parse_sale`, used by `collapse_wash_sales`. It cut every
  fractional unit price down to an int, so the genuine ~0.38 arrow sales became 0. Then `trend.py:54` (old) `_clean`
  dropped them with `r[1] > 0`. On top of that, the typo filter `research_rules.py:446` (old) only drops sales
  *below* 50% of the set median, so once the RMT sales (5,000-100,000) were the majority, they set the median.
  Result: median 10,000, CUT to 8,599.
- Fix:
  - `collapse_wash_sales(..., keep_fractional=True)`: new optional flag, off by default. Only trend.py turns it on.
    It keeps fractional prices under 10 mesos (`FRACTIONAL_PRICE_MAX`). At 10+ the old int truncation stays.
  - `trend.py:75` `drop_high_transfer_cluster`: splits the sorted prices into clusters wherever neighbouring prices
    jump more than 10x. It drops the clusters above the one with the most distinct sellers, but only if that lower
    cluster has >= 3 sellers and >= 2x the sellers of the clusters above, AND the sales above have captured the median.
    Otherwise nothing changes. Sales-only, so no asks or db lookup are needed. Across all 1,715 items with sales in
    the last 7 days, it fires only on Arrows for Bows (low cluster: 208 sales, 124 sellers; high: 407 sales, 15 sellers).
  - `trend.py:214`: when the guard fired and the 24h window has < 5 clean sales, the "24h" level uses the 3-day clean
    sales. The genuine recent arrow sales are stored as unit_price 0 in market.db (a collector issue, not fixed here).

## Bug 2: Bronze Arrows EV 0
- Where: `trend.py:269` (old) `now=int(ev_now)`. ev_now was 0.9999999, and int() cut it to 0.
  Also `trend.py:61` (old) `_median` = `int(median)`, `research_rules.parse_sale` int(p), `lucky_list` floor, and
  `store_net` rounds the gross to an int. Together these turned 1.3125 into 1.
- Fix: `_ev_num` keeps 4 decimals when |EV| < 1 and is not 0. `_num` keeps fractions under 10 and uses int() at 10+.
  `_lucky` and `_net` keep fractions under 10 (`LOW_PRICE = 10`).

## Before -> after (fixed time 2026-12-08 11:16 CET)
| item | median 24h | median 7d | slope7/day | list / action | EV now |
|---|---|---|---|---|---|
| Arrows for Bows | 10000 -> 0.399 | 10000 -> 0.376 | -20.8% -> none (too few daily buckets) | 8599 CUT -> 0.4093 SELL | 8342 -> 0.4093 |
| Bronze Arrows for Bows | 1 -> 1 | 1 -> 1.3125 | 0 -> -10.75% | 1 SELL -> 0.8639 CUT | 0 -> 0.8639 |
| Iron Arrows for Bows | 4 -> 4.5 | 4 -> 4 | +2.4% -> +1.7% | 5 SELL -> 5.1742 SELL | 4 -> 5 |

Bronze now shows the real fall from ~1.59 (Dec 3-4) to ~1 (Dec 6-7). Its 24h median is still 1 because its 2 sales in the last 24h were at 1.

## Normal items
- Sample of 20 liquid items, including Kumbi, Mokbi, Blue Arten and Work Gloves: all identical before and after.
- Whole market (1,715 items): only the 6 ammo items changed.
  - Crossbow arrows, same causes: 7d median 16999 -> 0.3 and list 14999 -> 2.3.
  - Bronze crossbow arrows: EV 0 -> 0.9642.
  - Iron crossbow arrows: list 5 -> 3.7873 CUT.
- Known gap: Arrows for Crossbows still has median_24h 16,999. Its 24h clean sales are 2 at ~2 and 3 RMT, and
  momentum reads +5,666,233%. A 3-day fallback for that case would also change Khaki Shadow, whose high 24h sales
  are real 7-slot copies, so it was not added.

## Tests
test_trend 12 OK, test_trend_calls 12 OK, test_thin_held 8 OK, test_invfix 10 OK, test_scangap 8 OK, test_shadow 18 OK.
test_washfix: 1 failure (relist-overrides extras count 0 vs 9). It fails the same way on the backup copies, so it was already failing.
Scripts and snapshots: trend-work/arrowfix/.
