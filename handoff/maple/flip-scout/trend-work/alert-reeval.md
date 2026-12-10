# Alert list re-evaluation against the new rules (analysis only)
Written 2026-12-07 ~20:20 CET. Market data to 19:53 CET. **Nothing in alerts/ or any alert config was touched. No alert was turned on.** Proposals only; Ryan decides.

## What the alert list is today
- 100 alerts on the account, all OFF (`changes.log`: active 0/100, global_hold set 2026-12-05 11:15 CET). 70 `one-rule-deal` profit alerts, 23 `bankroll-24h-2026-12-06` plan alerts (created OFF 2026-12-07 05:58 after Ryan's 'delete the 23 weakest and add the 23 plan alerts, all off'), 6 `[personal]` buys, 1 `[profit] play`.
- Roster rebuilt from `alerts/labels.json` + the 05:53 live snapshot + the am32 swap files (no API call, no token). Caps are the live caps at 05:53 for older alerts and the created caps for the 23 new ones; `shop_guard.py` has not re-capped them since because the guard is not running (global_hold).
- Rules in force (read from the code): cap = store_net(resale) - 500 where resale = `list_price` on same-roll sales (shop_guard (b)); HOLD when sales pull older than 60 min (a) or < 3 same-roll sales in 24h (c); max qty = same-roll units sold in 6h (e); 85% / trend caps retired 2026-12-06; windows Mon-Thu 17:00-03:00 etc.; credit guard 170 credits/day; stale-price rule in `alert_freshness.py` (80 min per item, 3+ stale items = episode) plus the collector's 3h `stale_sales` flag when alerts are off.

## The yardstick (same code as plan_build's buy calls)
An alert is a buy trigger, so I ask: at the alert's cap, would `trend_calls.buy_call` call it a DIP_BUY or BUY_TO_HOLD with EV > 0 on the exact-roll sales? Rules: thin (<20 same-roll sales/day) out; falling out; dip = ask 12% under the 24h median with rate >= 0; hold = rising and EV > 0; EV after the 3% floored fee; flat 40k/day slot cost in the gate (the rule the 41-dip / 29-hold backtests used). KEEP = cap is already in a buy zone. CHANGE = cap is a plain-flip price; lower to the highest cap that is a dip or hold entry. DROP = thin, falling, or no cap within 60% gives a buy call.

## Result
**100 alerts: KEEP 13, CHANGE 29, DROP 58.** (6 of the KEEPs are Ryan's personal buys, not judged.)
Sensitivity, real slot cost 0 (shop not full) in the gate instead of 40k/day: KEEP 41, CHANGE 15, DROP 44. The extra keeps are cheap scrolls and low-priced items whose edge is a few thousand mesos; I do not recommend admitting them (tonight's run with a 0 gate produced 14 dip picks with EV 700-20,000 and one untested hold, none of which the backtests cover).

| Group | n | KEEP | CHANGE | DROP |
|---|---:|---:|---:|---:|
| one-rule-deal [profit] | 70 | 7 | 27 | 36 |
| bankroll-24h plan (Dec 7 05:58) | 23 | 0 | 2 | 21 |
| personal | 6 | 6 | 0 | 0 |
| [profit] play | 1 | 0 | 0 | 1 |

DROP reasons: thin / under 20 same-roll sales per day 53; falling 5; no dip or hold entry exists 22 (flat or 'bottoming' books where the edge is smaller than the 80k two-night slot charge, or the book is just not a dip).

## Plain-words findings
1. **The Dec 7 plan alerts are the weakest part.** 21 of the 23 'bankroll-24h plan' alerts fail: they are pinned-roll equips (Shinkita, Dark Shadow, Dark Clench, Aqua Brace, Squishy Shoes, Nine Dragons...) selling 0-14 times a day. Under the rules (thin items are not forecastable, thin out of the buy lists) these cannot be called dips or holds. Only 2 can become buys at a lower cap.
2. **Most one-rule caps are flat-flip prices.** store_net(resale) - 500 is about break-even at the median. The new rules only want asks 12% under the 24h median (dips) or rising books with EV. 27 of the 70 should have their caps lowered to dip level; that is why they show CHANGE.
3. **Falling books stay off.** 5 alerts sit on falling books (Fairy Wand, matk 69, watk 48, 7 slots; Work Gloves, crit 2, 4 slots, wdef 6; Steel Avarice, watk 35, 0 slots; Overall Armor DEX Scroll: Intermediate; Shinkita, slots 7, watk 68). Momentum direction is right ~66% for 1-3 days, so the old rule 'never raise a cap on a falling book' stays, and falling books should not carry a live alert.
4. **Mean reversion is not a reason to keep or raise anything.** It called direction right only 34-43% of the time; no alert should be justified by 'it will come back to the 7d median'.
5. **Cheap fast scrolls (cap under ~100k)** fail the gate only because 2 nights x 40k slot cost swamps a 1-3% edge. If the shop really has free slots (it has never been 24/24; mean 28% used) they are close to zero-EV, not losers. I would still not alert on them.
6. **Dec 4 list (21 rows):** it is mostly superseded. The 6 scroll rows with no live alert (Overall Armor LUK/INT/STR/DEX Greater, Dagger Greater, Claw Greater): all SKIP or falling at their Dec 4 caps (EV -72k to -84k with the slot charge), so do not re-add. Equip rows (Shinkita 68/77, Dark Shadow, Green Napoleon) are thin: drop. Fairy Wing 4003005 is Ryan's own craft buy: keep.

## Rules-level verdicts
| Rule / mechanism | Verdict | Why |
|---|---|---|
| Cap = store_net(resale) - 500 (shop_guard b) | CHANGE | Break-even flip price. New cap = min(current, dip entry: 12% under the exact-roll 24h median); on rising liquid books use trend_calls entry_max (hold). Same code, so alerts and plan buy lists agree. |
| HOLD if < 3 same-roll sales in 24h (c) | CHANGE | Replace with the thin filter: HOLD/drop if < 20 same-roll sales per day (7d). 3 sales in 24h is far below what a forecast needs. |
| HOLD if sales pull older than 60 min (a) | KEEP | The +1 day edge is small (4.7% vs 5.0% error); stale data erases it. |
| Max qty = same-roll units sold in 6h (e) | KEEP + add | Add the new sizing: all holds together <= 25% of cash, dips + holds together <= 50%, thin 1 unit. |
| 85% / 6h trend cap (retired Dec 6) | KEEP retired | Replace by the call-type test: SKIP_FALLING means the alert is held; do not raise a cap on a falling book. |
| Never alert on below-average equips; pinned slots; net floor >= 5% after fee | KEEP | Still sound; they are subsets of the new test. |
| Equip roll-pinned alerts as a class | DROP (class) | 53 of 100 alerts are thin; equips pooled or pinned do not forecast (thin +1d direction hit 47%). Keep only an equip alert that is a personal buy. |
| Stale-price rule (alert_freshness.py, 80 min, 3+ items) | CHANGE | Count only liquid (>= 20/day) alert items; skip thin ones. While alerts are off, do not send the webhook at all: the collector's 3h flag tripped at 13:01 and 19:25 Dec 7 (8 items each, 'alerts off') and both sent a stale webhook (HTTP 200). All 70 alert items' sales pulls are ~231 min old right now, so the 3h flag will keep re-tripping every ~6h. Fix the cause (pull cadence) or mute it while off. |
| Schedule windows and 170 credits/day guard | KEEP | Unchanged. A smaller liquid-only list uses fewer credits. |
| Daily cap refresh as a diff for Ryan's approval (cap_refresh diff_only) | KEEP | Keep Ryan's approval; make the diff show the dip entry, call type, EV and sales/day. |
| Alert on a rising / momentum book to chase | DROP (not adding) | Flip-on-trend, accumulate and pre-patch calls are still OFF; only dip and hold feed alerts. |

## Per-alert verdicts (100)
`spd` = same-roll sales/day (7d); `wk` = half-momentum per week; slot-0 column = verdict if slot cost were 0.
| id | Alert | cap | spd | wk | verdict | new cap | slot-0 | one-line reason |
|---:|---|---:|---:|---:|---|---:|---|---|
| 9509 | Dark Pilfer | 180,000 |  |  | **KEEP** |  | KEEP | Ryan's personal buy; not a profit alert, not in the buy-call rules |
| 7577 | Fairy Wing | 45,000 |  |  | **KEEP** |  | KEEP | Ryan's personal buy; not a profit alert, not in the buy-call rules |
| 9511 | Pan Lid | 140,000 |  |  | **KEEP** |  | KEEP | Ryan's personal buy; not a profit alert, not in the buy-call rules |
| 9512 | Shield Accuracy Scroll: Lesser | 13,500 |  |  | **KEEP** |  | KEEP | Ryan's personal buy; not a profit alert, not in the buy-call rules |
| 9515 | Shoes Speed Scroll: Lesser | 15,000 |  |  | **KEEP** |  | KEEP | Ryan's personal buy; not a profit alert, not in the buy-call rules |
| 7231 | Blue Arten, crit_rate 2, int 4, matk 12, mdef  | 1,181,499 | 25.7 | 0.0 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +95,530 after fee, 26/day, +0%/wk) |
| 6436 | Claw Attack Scroll: Intermediate | 643,685 | 256.9 | 0.0 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +3,815 after fee, 257/day, +0%/wk) |
| 7639 | Dark Cleave, crit_rate 7, luk 4, slots 0, wdef | 250,750 | 23.1 | 0.013 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +8,749 after fee, 23/day, +1%/wk) |
| 5967 | Gloves Attack Scroll: Greater | 722,499 | 402.9 | 0.0 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +11,331 after fee, 403/day, +0%/wk) |
| 7637 | Hat Accuracy Scroll: Intermediate | 44,999 |  |  | **KEEP** |  | KEEP | Ryan's personal buy; not a profit alert, not in the buy-call rules |
| 7672 | Kumbi Throwing Stars | 764,999 | 289.9 | 0.0 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +16,361 after fee, 290/day, +0%/wk) |
| 7669 | Wand Magic Attack Scroll: Intermediate | 603,499 | 117.9 | 0.0 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +5,201 after fee, 118/day, +0%/wk) |
| 7238 | Work Gloves, crit_rate 2, wdef 6, 5 slots | 637,499 | 126.0 | 0.19 | **KEEP** |  | KEEP | cap sits inside a DIP_BUY zone (EV +252,501 after fee, 126/day, +19%/wk) |
| 10557 | Blue Arten | 208,549 | 20.3 | 0.0 | **CHANGE** | 141,813 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 141,813 (a DIP_BUY entry, EV +1,286); 20/day, +0%/wk |
| 10558 | Steel Pow | 144,529 | 29.4 | 0.018 | **CHANGE** | 69,373 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 69,373 (a DIP_BUY entry, EV +976); 29/day, +2%/wk |
| 7661 | Black Napoleon, acc 4, luk 3, slots 5, wdef 20 | 237,999 | 20.4 | 0.0 | **CHANGE** | 199,919 | KEEP | cap is a plain flip price (SKIP at cap); lower to 199,919 (a DIP_BUY entry, EV +1,380); 20/day, +0%/wk |
| 5963 | Bow Attack Scroll: Intermediate | 318,749 | 175.0 | 0.0 | **CHANGE** | 258,186 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 258,186 (a DIP_BUY entry, EV +1,314); 175/day, +0%/wk |
| 7241 | Cape INT Scroll: Intermediate | 414,610 | 80.7 | 0.0 | **CHANGE** | 360,710 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 360,710 (a DIP_BUY entry, EV +640); 81/day, +0%/wk |
| 7232 | Cape LUK Scroll: Intermediate | 424,999 | 363.6 | 0.0 | **CHANGE** | 399,499 | KEEP | cap is a plain flip price (SKIP at cap); lower to 399,499 (a DIP_BUY entry, EV +2,591); 364/day, +0%/wk |
| 7662 | Cape LUK Scroll: Lesser | 142,800 | 255.0 | 0.0 | **CHANGE** | 72,828 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 72,828 (a DIP_BUY entry, EV +432); 255/day, +0%/wk |
| 7234 | Dagger Attack Scroll: Intermediate | 595,000 | 166.6 | 0.0 | **CHANGE** | 589,050 | KEEP | cap is a plain flip price (SKIP at cap); lower to 589,050 (a DIP_BUY entry, EV +250); 167/day, +0%/wk |
| 7708 | Earring INT Scroll: Intermediate | 127,499 | 479.4 | 0.014 | **CHANGE** | 65,024 | KEEP | cap is a plain flip price (SKIP at cap); lower to 65,024 (a DIP_BUY entry, EV +476); 479/day, +1%/wk |
| 7245 | Earring LUK Scroll: Intermediate | 127,500 | 1006.6 | 0.0 | **CHANGE** | 65,025 | KEEP | cap is a plain flip price (SKIP at cap); lower to 65,025 (a DIP_BUY entry, EV +475); 1007/day, +0%/wk |
| 7589 | Emerald Earrings, crit_damage 3, mdef 27, 5 sl | 121,360 | 39.6 | 0.0 | **CHANGE** | 54,611 | KEEP | cap is a plain flip price (SKIP at cap); lower to 54,611 (a DIP_BUY entry, EV +1,189); 40/day, +0%/wk |
| 7686 | Gloves Magic Attack Scroll: Greater | 126,649 | 401.6 | 0.0 | **CHANGE** | 62,058 | KEEP | cap is a plain flip price (SKIP at cap); lower to 62,058 (a DIP_BUY entry, EV +532); 402/day, +0%/wk |
| 7676 | Gloves Magic Attack Scroll: Intermediate | 339,999 | 630.1 | 0.0 | **CHANGE** | 302,599 | KEEP | cap is a plain flip price (SKIP at cap); lower to 302,599 (a DIP_BUY entry, EV +551); 630/day, +0%/wk |
| 7671 | Icicle | 1,062,500 | 168.0 | 0.0 | **CHANGE** | 1,030,625 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 1,030,625 (a DIP_BUY entry, EV +33,975); 168/day, +0%/wk |
| 7684 | Mokbi Throwing Stars | 246,500 | 260.7 | 0.0 | **CHANGE** | 192,270 | KEEP | cap is a plain flip price (SKIP at cap); lower to 192,270 (a DIP_BUY entry, EV +300); 261/day, +0%/wk |
| 7670 | Overall Armor INT Scroll: Intermediate | 510,000 | 162.3 | 0.0 | **CHANGE** | 489,600 | KEEP | cap is a plain flip price (SKIP at cap); lower to 489,600 (a DIP_BUY entry, EV +760); 162/day, +0%/wk |
| 7690 | Overall Armor STR Scroll: Lesser | 161,499 | 48.4 | 0.0 | **CHANGE** | 101,744 | KEEP | cap is a plain flip price (SKIP at cap); lower to 101,744 (a DIP_BUY entry, EV +616); 48/day, +0%/wk |
| 7673 | Pan Lid, slots 7, wdef 44 | 131,749 | 76.7 | 0.0 | **CHANGE** | 69,826 | KEEP | cap is a plain flip price (SKIP at cap); lower to 69,826 (a DIP_BUY entry, EV +524); 77/day, +0%/wk |
| 7714 | Pan Lid, slots 7, wdef 45 | 153,000 | 42.1 | 0.0 | **CHANGE** | 93,330 | KEEP | cap is a plain flip price (SKIP at cap); lower to 93,330 (a DIP_BUY entry, EV +1,173); 42/day, +0%/wk |
| 7704 | Pan Lid, slots 7, wdef 46 | 170,000 | 41.3 | 0.0 | **CHANGE** | 115,599 | KEEP | cap is a plain flip price (SKIP at cap); lower to 115,599 (a DIP_BUY entry, EV +341); 41/day, +0%/wk |
| 7692 | Pan Lid, slots 7, wdef 47 | 216,513 | 28.0 | 0.0 | **CHANGE** | 175,375 | KEEP | cap is a plain flip price (SKIP at cap); lower to 175,375 (a DIP_BUY entry, EV +1,675); 28/day, +0%/wk |
| 7658 | Pet Equip Speed Scroll: Intermediate | 238,000 | 254.7 | 0.054 | **CHANGE** | 199,920 | KEEP | cap is a plain flip price (SKIP at cap); lower to 199,920 (a DIP_BUY entry, EV +1,380); 255/day, +5%/wk |
| 7679 | Polearm Attack Scroll: Intermediate | 340,000 | 115.0 | 0.0 | **CHANGE** | 306,000 | KEEP | cap is a plain flip price (SKIP at cap); lower to 306,000 (a DIP_BUY entry, EV +2,000); 115/day, +0%/wk |
| 7711 | Selective 5-slot Coupon | 131,749 | 467.1 | 0.062 | **CHANGE** | 75,096 | KEEP | cap is a plain flip price (SKIP at cap); lower to 75,096 (a DIP_BUY entry, EV +104); 467/day, +6%/wk |
| 7678 | Shoes Speed Scroll: Intermediate | 170,000 | 298.1 | 0.0 | **CHANGE** | 108,800 | KEEP | cap is a plain flip price (SKIP at cap); lower to 108,800 (a DIP_BUY entry, EV +350); 298/day, +0%/wk |
| 7688 | Spear Attack Scroll: Intermediate | 266,899 | 136.3 | 0.0 | **CHANGE** | 210,850 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 210,850 (a DIP_BUY entry, EV +150); 136/day, +0%/wk |
| 7703 | Two-handed Axe Attack Scroll: Intermediate | 127,500 | 142.0 | 0.088 | **CHANGE** | 80,325 | KEEP | cap is a plain flip price (SKIP at cap); lower to 80,325 (a BUY_TO_HOLD entry, EV +3,605); 142/day, +9%/wk |
| 7219 | Two-handed Sword Attack Scroll: Intermediate | 234,221 | 149.1 | 0.0 | **CHANGE** | 170,981 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 170,981 (a DIP_BUY entry, EV +1,219); 149/day, +0%/wk |
| 7677 | Wooden Top | 267,750 | 194.1 | 0.0 | **CHANGE** | 208,845 | CHANGE | cap is a plain flip price (SKIP at cap); lower to 208,845 (a DIP_BUY entry, EV +2,155); 194/day, +0%/wk |
| 9661 | Adamantium Avarice | 55,250 | 48.0 | -0.049 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 10572 | Aqua Brace | 161,989 | 6.7 | 0.188 | **DROP** |  | DROP | thin: 7 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10573 | Black Justice Cape | 167,055 | 2.6 | 0.0 | **DROP** |  | DROP | thin: 3 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10563 | Bronze Crusader Helm | 324,410 | 1.0 |  | **DROP** |  | DROP | thin: 1 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10559 | Crescent Polearm | 266,749 | 3.3 | 0.162 | **DROP** |  | DROP | thin: 3 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10571 | Dark Avenger | 87,299 | 14.1 | -0.02 | **DROP** |  | DROP | thin: 14 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10570 | Dark Clench | 129,009 | 1.7 | -0.172 | **DROP** |  | DROP | thin: 2 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10575 | Dark Shadow | 67,899 | 9.1 | 0.0 | **DROP** |  | DROP | thin: 9 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10574 | Dark Shadow Pants | 116,399 | 1.1 | -0.35 | **DROP** |  | DROP | thin: 1 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10553 | Evil Skull | 2,909,999 | 11.4 | 0.35 | **DROP** |  | DROP | thin: 11 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10561 | Hat Accuracy Scroll: Greater | 3,879 | 1240.9 | 0.0 | **DROP** |  | CHANGE | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 10567 | Mystic Shield | 315,249 | 13.3 | -0.09 | **DROP** |  | DROP | thin: 13 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10566 | Overall Armor DEF Scroll: Intermediate | 16,489 | 107.1 | 0.059 | **DROP** |  | CHANGE | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 10564 | Pet Equip Speed Scroll: Greater | 16,489 | 108.9 | 0.156 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 10555 | Ragged Top | 862,221 | 15.7 | 0.35 | **DROP** |  | DROP | thin: 16 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10562 | Shinkita | 760,469 | 7.7 | -0.103 | **DROP** |  | DROP | thin: 8 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10568 | Squishy Shoes | 261,899 | 0 |  | **DROP** |  | DROP | only 0 same-roll sales in 30d; thin, not forecastable |
| 10569 | Squishy Shoes | 280,760 | 0 |  | **DROP** |  | DROP | only 4 same-roll sales in 30d; thin, not forecastable |
| 10565 | The Nine Dragons | 465,599 | 8.0 | 0.0 | **DROP** |  | DROP | thin: 8 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10556 | Torn-Up Jeans | 1,163,999 | 8.4 | 0.295 | **DROP** |  | DROP | thin: 8 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10554 | Work Gloves | 2,338,776 | 2.3 | 0.0 | **DROP** |  | DROP | thin: 2 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 10560 | Work Gloves | 614,332 | 4.3 | 0.162 | **DROP** |  | DROP | thin: 4 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7665 | Black Napoleon, acc 4, luk 3, slots 4, wdef 22 | 116,399 | 22.6 | 0.0 | **DROP** |  | CHANGE | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7659 | Black Napoleon, acc 4, luk 3, slots 5, wdef 21 | 237,999 | 37.3 | 0.0 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (WATCH_BOTTOM at cap); nothing to catch |
| 7660 | Black Napoleon, acc 4, luk 3, slots 5, wdef 23 | 246,499 | 34.0 | 0.0 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (WATCH_BOTTOM at cap); nothing to catch |
| 7664 | Black Napoleon, acc 4, luk 3, slots 5, wdef 24 | 250,749 | 18.9 | 0.0 | **DROP** |  | DROP | thin: 19 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7583 | Black Napoleon, acc 4, luk 3, wdef 22, 5 slots | 254,574 | 111.6 | 0.0 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (WATCH_BOTTOM at cap); nothing to catch |
| 7693 | Blue Arten, crit_rate 2, int 4, matk 8, mdef 1 | 552,500 | 11.1 | 0.0 | **DROP** |  | DROP | thin: 11 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7694 | Cape DEX Scroll: Lesser | 110,499 | 216.4 | 0.0 | **DROP** |  | CHANGE | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7707 | Cape INT Scroll: Lesser | 102,000 | 258.4 | 0.0 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7643 | Cape STR Scroll: Lesser | 59,500 | 347.0 | -0.025 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (WATCH_BOTTOM at cap); nothing to catch |
| 7713 | Dark Shadow, luk 4, slots 7, wdef 49 | 42,500 | 33.1 | -0.03 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7683 | Earring DEX Scroll: Intermediate | 102,000 | 417.3 | 0.0 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7663 | Earring STR Scroll: Intermediate | 104,956 | 477.9 | 0.01 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7680 | Emerald Earrings, crit_damage 3, mdef 26, slot | 113,050 | 15.1 | -0.029 | **DROP** |  | DROP | thin: 15 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7699 | Emerald Earrings, crit_damage 3, mdef 28, slot | 127,498 | 10.3 | 0.0 | **DROP** |  | DROP | thin: 10 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7213 | Fairy Wand, matk 69, watk 48, 7 slots | 68,000 | 116.9 | -0.057 | **DROP** |  | DROP | falling (-6%/wk); falling books are skipped; momentum direction is right ~66% for 1-3 days |
| 7211 | Fairy Wand, matk 83, watk 48, 0 slots | 424,999 | 73.9 | -0.015 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7689 | Gloves Crit. Rate Scroll: Chaos | 84,149 | 418.6 | 0.0 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7638 | Green Napoleon, acc 4, dex 3, slots 5, wdef 22 | 80,750 | 114.3 | 0.0 | **DROP** |  | CHANGE | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7240 | Overall Armor DEX Scroll: Intermediate | 450,500 | 152.9 | -0.075 | **DROP** |  | DROP | falling (-7%/wk); falling books are skipped; momentum direction is right ~66% for 1-3 days |
| 7641 | Overall Armor LUK Scroll: Greater | 50,999 | 912.7 | 0.099 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7233 | Overall Armor STR Scroll: Intermediate | 416,499 | 203.1 | -0.043 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7712 | Pan Lid, slots 7, wdef 42 | 84,999 | 44.1 | 0.0 | **DROP** |  | CHANGE | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7691 | Pan Lid, slots 7, wdef 43 | 93,500 | 34.9 | 0.0 | **DROP** |  | KEEP | no cap within 60% of current gives a dip or hold buy (SKIP at cap); nothing to catch |
| 7635 | Pet Equip Speed Scroll: Lesser | 116,157 | 340.7 | 0.0 | **DROP** |  | DROP | no cap within 60% of current gives a dip or hold buy (WATCH_BOTTOM at cap); nothing to catch |
| 7681 | Pink-Flowered Earrings, crit_damage 5, mdef 42 | 679,999 | 8.6 | 0.058 | **DROP** |  | DROP | thin: 9 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7697 | Pink-Flowered Earrings, crit_damage 5, mdef 43 | 696,265 | 9.1 | 0.065 | **DROP** |  | DROP | thin: 9 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7682 | Shinkita, slots 7, watk 68 | 272,000 | 28.7 | -0.161 | **DROP** |  | DROP | falling (-16%/wk); falling books are skipped; momentum direction is right ~66% for 1-3 days |
| 7666 | Steel Avarice, slots 7, watk 30 | 53,975 | 17.1 | -0.178 | **DROP** |  | DROP | thin: 17 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7236 | Steel Avarice, watk 35, 0 slots | 229,499 | 100.0 | -0.084 | **DROP** |  | DROP | falling (-8%/wk); falling books are skipped; momentum direction is right ~66% for 1-3 days |
| 7675 | The Nine Dragons, slots 7, watk 73 | 263,500 | 7.7 | 0.0 | **DROP** |  | DROP | thin: 8 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7685 | The Nine Dragons, slots 7, watk 75 | 755,554 | 11.4 | 0.0 | **DROP** |  | DROP | thin: 11 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7220 | Work Gloves, crit 2, 4 slots, wdef 6 | 48,499 | 32.3 | -0.123 | **DROP** |  | DROP | falling (-12%/wk); falling books are skipped; momentum direction is right ~66% for 1-3 days |
| 7710 | Work Gloves, crit_rate 2, slots 2, watk 2, wde | 630,499 | 8.0 | 0.0 | **DROP** |  | DROP | thin: 8 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7709 | Work Gloves, crit_rate 2, slots 3, watk 2, wde | 807,499 | 10.3 | 0.034 | **DROP** |  | DROP | thin: 10 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7674 | Work Gloves, crit_rate 2, slots 5, wdef 5 | 616,249 | 12.0 | 0.21 | **DROP** |  | DROP | thin: 12 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |
| 7705 | Work Gloves, crit_rate 2, slots 5, wdef 7 | 679,999 | 10.3 | 0.199 | **DROP** |  | DROP | thin: 10 same-roll sales/day (<20); not forecastable and thin items are excluded from buy lists |

## Dec 4 list extra check (scroll rows with no live alert)
- Overall Armor INT Scroll: Greater cap 43,089: SKIP at cap, EV -74,589, 871/day, +5.9%/wk -> no entry that passes
- Overall Armor STR Scroll: Greater cap 28,049: SKIP at cap, EV -78,949, 991/day, +4.5%/wk -> no entry that passes
- Overall Armor DEX Scroll: Greater cap 25,499: SKIP at cap, EV -77,369, 927/day, +6.1%/wk -> no entry that passes
- Dagger Attack Scroll: Greater cap 58,650: SKIP at cap, EV -80,450, 358/day, +0.0%/wk -> no entry that passes
- Claw Attack Scroll: Greater cap 89,250: SKIP_FALLING at cap, EV -83,890, 514/day, -7.6%/wk -> no entry that passes
- Overall Armor LUK Scroll: Greater cap 50,999: SKIP at cap, EV -72,799, 911/day, +9.9%/wk -> no entry that passes

## Files
`trend-work/alert-reeval.json` (verdicts, flat 40k rule), `alert-reeval-slot0.json` (slot cost 0), `alert-reeval-dec4-extra.json`, `alert-roster-current.json` (rebuilt roster), `alert_reeval.py` (read-only script).
