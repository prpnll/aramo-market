# Relist sheet, once-nightly 24h cadence — 2026-12-07 18:42 CET (re-priced 18:58 request)
**Cadence:** Ryan relists ONCE, before bed; the shop then stays up ~24 h (Ryan 16:03). No 09:00 / 15:00 / 21:00 pushes. Horizon for every line = **24 h**. Order the 24 lines below by price, highest first, when you reopen.
Read-only: ledger.csv flip rows, market.db (asks seen in the last 30 min; dirty/typo asks dropped), patch_dates.json, relist-overrides.json pins. Prices rebuilt with RELIST_HORIZON_H=24 (`relist_24h.py`).

**Rule per line:** list = highest price whose hours-to-clear ≤ 24 h ((clean live asks ≤ price + our qty) / exact-copy sales per day × 24), starting from the exact-copy p75 ceiling (3h n≥5, else 6h, else 24h) and walking down 1-under live asks only as far as needed; then floored at the clean 24 h exact-stat median (deduped, 3+ sellers, no single-seller majority) and at break-even after the floored 3% fee (store_net(g) = g − floor(g×0.03)). Never capped at the median, never undercut below those floors. If break-even > median, list at break-even and FLAG. No clean median = THIN, break-even only. Pins are kept; a pin below the clean median is flagged, not changed. Ring is reserved at 3,499,999 (Ryan's price). Kumbi / Mokbi and the personal 38 W.ATK 0-slot Steel Avarice never listed.
**Patch:** next patch 2026-12-09 (Hearth and Hollow): the 24 h shop ends before it; anything unsold after tonight's relist should be re-priced after the patch.

## Shop, highest price first (24 slots; empty ones noted at the end)
| # | Item (stats) | Qty | **List** | Clean 24h median (n, sellers) | Break-even | Hours to clear (24h) | Net each | Exp. 24h net/slot | Flags |
|---:|---|---:|---:|---|---:|---|---:|---:|---|
| 1 | Ink-and-Wash Thought Bubble Ring (1112227) | 1 | **3,499,999** | reserved, Ryan's price | — | — | 3,395,000 | — | reserved slot, not priced by this sheet |
| 2 | Fairy Wand (W.ATK 48, MATK 69, 7 slots) | 1 | **79,999** | 79,999 (n=127, 90 sellers) | 64,317 | 3.3 h | 77,600 | 77,600 | raised to clean 24h median 79,999; TREND CUT 77,999: signal momentum -6%, trend -11%/wk, 117.57/day, 90 sellers 24h; EV after fee now 75,660 / hold3 -37,284; backtest hit 52% (n=33) |
| 3 | Fairy Wand (W.ATK 50, MATK 68, 7 slots) | 1 | **64,317** | 44,999 (n=4, 4 sellers) | 64,317 | 2.2 d | 62,388 | 27,728 | THIN n=4; FALLING; BREAK-EVEN ABOVE MEDIAN (64,317 > 44,999): listed at break-even; SLOW: 2.2 d to clear (>24h); THICK WALL; PATCH: sells after next patch; TREND CUT 64,317: signal momentum -25%, trend -32%/wk, 1.57/day, 4 sellers 24h; EV after fee now 27,156 / hold3 -74,142; backtest hit 52% (n=33) |
| 4 | Overall Armor DEX Scroll: Greater | 1 | **29,999** | 28,999 (n=957, 916 sellers) | 25,773 | 4.1 h | 29,100 | 29,100 | TREND SELL 29,999: signal momentum +0%, trend +12%/wk, 929.71/day, 916 sellers 24h; EV after fee now 29,100 / hold3 -81,117; backtest hit 90% (n=90) |
| 5 | Steel Avarice (W.ATK 28, 7 slots) | 1 | **18,000** | 18,000 (n=69, 66 sellers) | 0 (no cost) | 2.9 h | 17,460 | 17,460 | FALLING; raised to clean 24h median 18,000; one-rule alt 19,000 (24h sales at/above it); TREND CUT 16,999: signal momentum -5%, trend -31%/wk, 71.29/day, 60 sellers 24h; EV after fee now 16,490 / hold3 -90,015; backtest hit 52% (n=33) |
| — | 19 slot(s) empty: no more holdings to list | | | | | | | | |

## Held back
- Nothing held back.


## Flags summary
- Fairy Wand (W.ATK 50, MATK 68, 7 slots): BREAK-EVEN ABOVE MEDIAN (64,317 > 44,999): listed at break-even
