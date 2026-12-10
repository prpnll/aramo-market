# Alert re-audit against the settled plan (2026-12-08)

dr eggbot, analysis only. Ryan (10:30): "Let's make sure alerts are once again audited against this plan. I will be ready to shop soon. Leave them off but I will turn them on shortly when I am ready."

**Alerts stay OFF. Nothing was changed**: no alert, alert file, switch, routine or webhook. This file is the list the Market Operator would apply once Ryan says go.

## Result

Applied Dec 8 (09:38): 42 live (13 keep + 29 change), 58 dropped, all off. Re-scored against the settled plan (plain flips at real fill = main earner, dips on and small, hold buys off, trend buys off, thin cutoff 20/day, 24 slots):

- **Keep 17** (includes Ryan's 6 personal alerts, not judged)
- **Change 25** (all are cap raises; the Dec 8 list had lowered these caps to dip/hold entry prices)
- **Drop 0** from the live 42
- **Add 11** (all were dropped on Dec 8 as 'no dip or hold entry' or 'falling', but make money as plain flips at real fill)
- Dropped on Dec 8 and still dropped: 47
- Resulting list if applied: **53 alerts** (42 today), still OFF.

Why the caps go up: the Dec 7 re-evaluation (`alert-reeval.md`) priced alert caps as **dip or hold entries**, 12%+ under the median. The settled plan's main earner is the **plain flip**, which buys anything under the sell list net of the 3% fee. So most re-priced caps were too low to catch the flips, and one (7703, Two-handed Axe Attack Scroll: Intermediate) was a hold-buy entry, which is now OFF.

## Method

- **settled_plan**: plain flips at real fill = main earner; dips ON and small; hold buys OFF; trend buys OFF; thin cutoff 20/day; 24 slots
- **harness**: Same audited real-fill method as trend-work/backtest_audited.py: listings era (from Nov 25 23:51) decision ask = 2nd-lowest live ask of the exact roll at the moment a new listing appears (events at least 1h apart); buy pays min(alert cap, 2nd ask); sell = 2-day hold listed at the cheap-flip ceiling, sold at target only if a sale >= target at least 1h later, else marked to market (p25 of last day's sales) or dumped at 90% of 24h median; 3% floored fee; one open position per alert.
- **plan_gate**: At decision time the buy is taken only if the sell target net of the 3% fee beats the buy price and the roll has >= 20 sales/day (uses only data before the decision).
- **cap_choice**: Candidate caps = observed 2nd-ask levels at or below today's plain-flip max buy (list price net of fee - 1). Chosen cap = the one with the best real-fill net that has n>=3 trades and is positive in both halves of the listings window (split Dec 2 00:00).
- **verdicts**: KEEP = applied cap stays. CHANGE = applied cap re-priced to the chosen cap (only if the chosen cap is >2% different and gains >= 10k). ADD = alert dropped on Dec 8 that passes the test (n>=3, both halves positive, >= 20/day, not falling, net >= 15k), recreated at the chosen cap. STAYS DROPPED = dropped and fails. Ryan's 6 personal alerts are KEEP, not judged.

Caveats:
- Listings era only, about 12 days; per-alert n is 3 to 6.
- The chosen cap is picked on the same window it is scored on (in-sample); the two-half check and the max-buy ceiling limit but do not remove that.
- Slot cap of 24 is not applied across alerts (one open position per alert only).
- UNFINISHED: items that were never in the 100-alert roster but earned in the audited plain-flip test (24 candidates, e.g. Gloves Attack Scroll: Intermediate, Claw Attack Scroll: Greater, Staff Magic Attack Scroll: Intermediate). Their simulation was started but had not finished when this was written, so no ADD from outside the roster is proposed.

## Change (new trigger price) (25)

| id | item | applied cap | new cap | real fill at applied cap (n, net) | real fill at new cap (n, net) | reason |
|---|---|---|---|---|---|---|
| 7231 | Blue Arten, crit_rate 2, int 4, matk 12, mdef 10, wdef 8, 0 slots | 1,181,499 | 1,300,000 | n=3, +113,342 | n=4, +182,361 | Raise cap 1,181,499 -> 1,300,000: real-fill plain-flip profit +113,342 (n=3) at the old cap vs +182,361 (n=4, +75,861/117,501 by half) at the new one; new cap is under today's flip max buy 1,309,499 |
| 6436 | Claw Attack Scroll: Intermediate | 643,685 | 745,000 | n=2, +16,601 | n=4, +61,291 | Raise cap 643,685 -> 745,000: real-fill plain-flip profit +16,601 (n=2) at the old cap vs +61,291 (n=4, +16,601/44,690 by half) at the new one; new cap is under today's flip max buy 766,299 |
| 5967 | Gloves Attack Scroll: Greater | 722,499 | 811,111 | n=3, +36,001 | n=5, +117,541 | Raise cap 722,499 -> 811,111: real-fill plain-flip profit +36,001 (n=3) at the old cap vs +117,541 (n=5, +36,001/91,791 by half) at the new one; new cap is under today's flip max buy 820,619 |
| 7672 | Kumbi Throwing Stars | 764,999 | 811,111 | n=1, +14,360 | n=3, +56,349 | Raise cap 764,999 -> 811,111: real-fill plain-flip profit +14,360 (n=1) at the old cap vs +56,349 (n=3, +6,100/50,249 by half) at the new one; new cap is under today's flip max buy 824,499 |
| 7669 | Wand Magic Attack Scroll: Intermediate | 603,499 | 719,000 | n=0, +0 | n=4, +64,961 | Raise cap 603,499 -> 719,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +64,961 (n=4, +31,151/33,810 by half) at the new one; new cap is under today's flip max buy 727,499 |
| 7238 | Work Gloves, crit_rate 2, wdef 6, 5 slots | 637,499 | 670,000 | n=2, +125,611 | n=4, +182,640 | Raise cap 637,499 -> 670,000: real-fill plain-flip profit +125,611 (n=2) at the old cap vs +182,640 (n=4, +125,140/38,251 by half) at the new one; new cap is under today's flip max buy 1,163,999 |
| 7241 | Cape INT Scroll: Intermediate | 360,710 | 445,000 | n=1, +4,200 | n=4, +52,440 | Raise cap 360,710 -> 445,000: real-fill plain-flip profit +4,200 (n=1) at the old cap vs +52,440 (n=4, +31,840/20,600 by half) at the new one; new cap is under today's flip max buy 446,199 |
| 7232 | Cape LUK Scroll: Intermediate | 399,499 | 479,999 | n=2, +13,079 | n=5, +36,654 | Raise cap 399,499 -> 479,999: real-fill plain-flip profit +13,079 (n=2) at the old cap vs +36,654 (n=5, +19,580/17,074 by half) at the new one; new cap is under today's flip max buy 484,999 |
| 7662 | Cape LUK Scroll: Lesser | 72,828 | 155,000 | n=0, +0 | n=5, +43,801 | Raise cap 72,828 -> 155,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +43,801 (n=5, +13,301/30,500 by half) at the new one; new cap is under today's flip max buy 155,199 |
| 7234 | Dagger Attack Scroll: Intermediate | 589,050 | 670,000 | n=2, +47,001 | n=4, +86,501 | Raise cap 589,050 -> 670,000: real-fill plain-flip profit +47,001 (n=2) at the old cap vs +86,501 (n=4, +77,501/9,000 by half) at the new one; new cap is under today's flip max buy 678,902 |
| 7708 | Earring INT Scroll: Intermediate | 65,024 | 142,000 | n=0, +0 | n=5, +25,272 | Raise cap 65,024 -> 142,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +25,272 (n=5, +8,512/24,581 by half) at the new one; new cap is under today's flip max buy 145,499 |
| 7245 | Earring LUK Scroll: Intermediate | 65,025 | 140,000 | n=0, +0 | n=5, +41,460 | Raise cap 65,025 -> 140,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +41,460 (n=5, +15,910/31,052 by half) at the new one; new cap is under today's flip max buy 149,379 |
| 7686 | Gloves Magic Attack Scroll: Greater | 62,058 | 123,999 | n=0, +0 | n=4, +44,452 | Raise cap 62,058 -> 123,999: real-fill plain-flip profit +0 (n=0) at the old cap vs +44,452 (n=4, +13,251/31,201 by half) at the new one; new cap is under today's flip max buy 152,192 |
| 7676 | Gloves Magic Attack Scroll: Intermediate | 302,599 | 379,999 | n=2, +28,560 | n=5, +54,882 | Raise cap 302,599 -> 379,999: real-fill plain-flip profit +28,560 (n=2) at the old cap vs +54,882 (n=5, +19,181/35,701 by half) at the new one; new cap is under today's flip max buy 387,999 |
| 7684 | Mokbi Throwing Stars | 192,270 | 240,000 | n=0, +0 | n=3, +80,852 | Raise cap 192,270 -> 240,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +80,852 (n=3, +39,552/41,300 by half) at the new one; new cap is under today's flip max buy 271,599 |
| 7690 | Overall Armor STR Scroll: Lesser | 101,744 | 175,000 | n=0, +0 | n=4, +26,831 | Raise cap 101,744 -> 175,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +26,831 (n=4, +17,531/9,300 by half) at the new one; new cap is under today's flip max buy 184,299 |
| 7714 | Pan Lid, slots 7, wdef 45 | 93,330 | 170,000 | n=0, +0 | n=3, +70,511 | Raise cap 93,330 -> 170,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +70,511 (n=3, +46,211/24,300 by half) at the new one; new cap is under today's flip max buy 179,449 |
| 7704 | Pan Lid, slots 7, wdef 46 | 115,599 | 220,000 | n=0, +0 | n=3, +59,001 | Raise cap 115,599 -> 220,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +59,001 (n=3, +18,251/40,750 by half) at the new one; new cap is under today's flip max buy 223,099 |
| 7658 | Pet Equip Speed Scroll: Intermediate | 199,920 | 265,000 | n=2, +5,450 | n=5, +60,550 | Raise cap 199,920 -> 265,000: real-fill plain-flip profit +5,450 (n=2) at the old cap vs +60,550 (n=5, +17,800/42,750 by half) at the new one; new cap is under today's flip max buy 310,399 |
| 7711 | Selective 5-slot Coupon | 75,096 | 149,999 | n=0, +0 | n=6, +56,453 | Raise cap 75,096 -> 149,999: real-fill plain-flip profit +0 (n=0) at the old cap vs +56,453 (n=6, +18,852/34,093 by half) at the new one; new cap is under today's flip max buy 160,049 |
| 7678 | Shoes Speed Scroll: Intermediate | 108,800 | 185,000 | n=0, +0 | n=5, +46,442 | Raise cap 108,800 -> 185,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +46,442 (n=5, +20,682/28,881 by half) at the new one; new cap is under today's flip max buy 193,999 |
| 7688 | Spear Attack Scroll: Intermediate | 210,850 | 298,000 | n=2, +6,413 | n=4, +20,043 | Raise cap 210,850 -> 298,000: real-fill plain-flip profit +6,413 (n=2) at the old cap vs +20,043 (n=4, +8,613/11,430 by half) at the new one; new cap is under today's flip max buy 310,399 |
| 10558 | Steel Pow | 69,373 | 155,000 | n=0, +0 | n=3, +28,078 | Raise cap 69,373 -> 155,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +28,078 (n=3, +19,600/10,700 by half) at the new one; new cap is under today's flip max buy 174,599 |
| 7703 | Two-handed Axe Attack Scroll: Intermediate | 80,325 | 145,999 | n=0, +0 | n=5, +42,503 | Raise cap 80,325 -> 145,999: real-fill plain-flip profit +0 (n=0) at the old cap vs +42,503 (n=5, +21,981/9,060 by half) at the new one; new cap is under today's flip max buy 184,299 (old cap was a hold-buy entry; hold buys are OFF) |
| 7219 | Two-handed Sword Attack Scroll: Intermediate | 170,981 | 250,000 | n=0, +0 | n=4, +22,701 | Raise cap 170,981 -> 250,000: real-fill plain-flip profit +0 (n=0) at the old cap vs +22,701 (n=4, +5,951/16,750 by half) at the new one; new cap is under today's flip max buy 252,199 |

## Add (11)

| id | item | applied cap | new cap | real fill at applied cap (n, net) | real fill at new cap (n, net) | reason |
|---|---|---|---|---|---|---|
| 7583 | Black Napoleon, acc 4, luk 3, wdef 22, 5 slots | (254,574 before drop) | 288,888 | n=0, +0 | n=4, +73,084 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 288,888 made +73,084 (n=4, +11,984/61,100 by half), 110/day |
| 7694 | Cape DEX Scroll: Lesser | (110,499 before drop) | 119,999 | n=3, +5,922 | n=5, +18,034 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 119,999 made +18,034 (n=5, +5,832/12,202 by half), 210/day |
| 7707 | Cape INT Scroll: Lesser | (102,000 before drop) | 108,000 | n=4, +29,001 | n=5, +37,401 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 108,000 made +37,401 (n=5, +2,901/19,245 by half), 258/day |
| 7643 | Cape STR Scroll: Lesser | (59,500 before drop) | 60,000 | n=3, +17,812 | n=5, +34,462 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 60,000 made +34,462 (n=5, +10,902/23,560 by half), 352/day |
| 7683 | Earring DEX Scroll: Intermediate | (102,000 before drop) | 115,000 | n=3, +8,591 | n=5, +22,940 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 115,000 made +22,940 (n=5, +5,590/17,350 by half), 427/day |
| 7663 | Earring STR Scroll: Intermediate | (104,956 before drop) | 110,000 | n=3, +15,844 | n=5, +32,372 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 110,000 made +32,372 (n=5, +9,872/22,500 by half), 489/day |
| 7211 | Fairy Wand, matk 83, watk 48, 0 slots | (424,999 before drop) | 480,000 | n=0, +0 | n=5, +181,062 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 480,000 made +181,062 (n=5, +132,301/40,300 by half), 73/day |
| 7689 | Gloves Crit. Rate Scroll: Chaos | (84,149 before drop) | 90,000 | n=3, +15,510 | n=6, +34,721 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 90,000 made +34,721 (n=6, +15,510/21,301 by half), 415/day |
| 7641 | Overall Armor LUK Scroll: Greater | (50,999 before drop) | 50,000 | n=5, +21,864 | n=5, +21,864 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 50,000 made +21,864 (n=5, +10,001/14,640 by half), 923/day |
| 7635 | Pet Equip Speed Scroll: Lesser | (116,157 before drop) | 129,999 | n=2, +17,580 | n=5, +45,682 | Dropped Dec 8 as 'no dip or hold entry within 60%', but at real fill a plain-flip cap 129,999 made +45,682 (n=5, +28,231/17,451 by half), 354/day |
| 7220 | Work Gloves, crit 2, 4 slots, wdef 6 | (48,499 before drop) | 34,999 | n=4, +43,600 | n=4, +112,246 | Dropped Dec 8 as 'falling, −12%/wk', but at real fill a plain-flip cap 34,999 made +112,246 (n=4, +27,151/85,095 by half), 34/day |

## Keep (17)

| id | item | applied cap | new cap | real fill at applied cap (n, net) | real fill at new cap (n, net) | reason |
|---|---|---|---|---|---|---|
| 7639 | Dark Cleave, crit_rate 7, luk 4, slots 0, wdef 18 | 250,750 | 250,750 | n=0, +0 | none | No real-fill trigger in the listings era (cap 250,750 is far under today's flip max buy 363,749); costs nothing, earns nothing; no better cap passes the test |
| 9509 | Dark Pilfer | 180,000 | 180,000 | n=0, +0 | none | Ryan's personal buy; not judged by profit |
| 7577 | Fairy Wing | 45,000 | 45,000 | n=1, +6,470 | none | Ryan's personal buy; not judged by profit |
| 7637 | Hat Accuracy Scroll: Intermediate | 44,999 | 44,999 | n=5, +25,923 | n=5, +29,553 | Ryan's personal buy; not judged by profit |
| 9511 | Pan Lid | 140,000 | 140,000 | n=6, +561,947 | n=6, +562,267 | Ryan's personal buy; not judged by profit |
| 9512 | Shield Accuracy Scroll: Lesser | 13,500 | 13,500 | n=1, +1,453 | none | Ryan's personal buy; not judged by profit |
| 9515 | Shoes Speed Scroll: Lesser | 15,000 | 15,000 | n=1, +2,460 | none | Ryan's personal buy; not judged by profit |
| 7661 | Black Napoleon, acc 4, luk 3, slots 5, wdef 20 | 199,919 | 199,919 | n=0, +0 | none | No real-fill trigger in the listings era (cap 199,919 is far under today's flip max buy 290,999); costs nothing, earns nothing; no better cap passes the test |
| 10557 | Blue Arten | 141,813 | 141,813 | n=0, +0 | none | No real-fill trigger in the listings era (cap 141,813 is far under today's flip max buy 232,799); costs nothing, earns nothing; no better cap passes the test |
| 5963 | Bow Attack Scroll: Intermediate | 258,186 | 258,186 | n=0, +0 | n=4, +2,601 | Cap 258,186 never triggered at real fill; best other cap 339,000 gains only +2,601 (n=4), under the 10k bar to re-price |
| 7589 | Emerald Earrings, crit_damage 3, mdef 27, 5 slots | 54,611 | 54,611 | n=0, +0 | none | No real-fill trigger in the listings era (cap 54,611 is far under today's flip max buy 130,949); costs nothing, earns nothing; no better cap passes the test |
| 7671 | Icicle | 1,030,625 | 1,030,625 | n=1, +8,900 | none | Real-fill profit at this cap +8,900 (n=1); no better cap found |
| 7670 | Overall Armor INT Scroll: Intermediate | 489,600 | 489,600 | n=2, +18,520 | none | Real-fill profit at this cap +18,520 (n=2); no better cap found |
| 7673 | Pan Lid, slots 7, wdef 44 | 69,826 | 69,826 | n=0, +0 | none | No real-fill trigger in the listings era (cap 69,826 is far under today's flip max buy 146,469); costs nothing, earns nothing; no better cap passes the test |
| 7692 | Pan Lid, slots 7, wdef 47 | 175,375 | 175,375 | n=0, +0 | none | No real-fill trigger in the listings era (cap 175,375 is far under today's flip max buy 260,929); costs nothing, earns nothing; no better cap passes the test |
| 7679 | Polearm Attack Scroll: Intermediate | 306,000 | 306,000 | n=2, +22,302 | n=4, +24,802 | Real-fill profit at this cap +22,302 (n=2); no better cap found |
| 7677 | Wooden Top | 208,845 | 208,845 | n=0, +0 | none | No real-fill trigger in the listings era (cap 208,845 is far under today's flip max buy 290,999); costs nothing, earns nothing; no better cap passes the test |

## Dropped Dec 8, stays dropped (47)

| id | item | applied cap | new cap | real fill at applied cap (n, net) | real fill at new cap (n, net) | reason |
|---|---|---|---|---|---|---|
| 9661 | Adamantium Avarice | (55,250 before drop) |  | n=1, +13,050 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 10572 | Aqua Brace | (161,989 before drop) |  | n=0, +0 | none | thin |
| 10573 | Black Justice Cape | (167,055 before drop) |  | n=0, +0 | none | thin |
| 7665 | Black Napoleon, acc 4, luk 3, slots 4, wdef 22 | (116,399 before drop) |  | n=2, +74,881 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 7659 | Black Napoleon, acc 4, luk 3, slots 5, wdef 21 | (237,999 before drop) |  | n=0, +0 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 7660 | Black Napoleon, acc 4, luk 3, slots 5, wdef 23 | (246,499 before drop) |  | n=0, +0 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 7664 | Black Napoleon, acc 4, luk 3, slots 5, wdef 24 | (250,749 before drop) |  | n=0, +0 | none | thin |
| 7693 | Blue Arten, crit_rate 2, int 4, matk 8, mdef 10, slots 0, wdef 8 | (552,500 before drop) |  | n=0, +0 | none | thin |
| 10563 | Bronze Crusader Helm | (324,410 before drop) |  | n=0, +0 | none | thin |
| 10559 | Crescent Polearm | (266,749 before drop) |  | n=0, +0 | none | thin |
| 10571 | Dark Avenger | (87,299 before drop) |  | n=0, +0 | none | thin |
| 10570 | Dark Clench | (129,009 before drop) |  | n=0, +0 | none | thin |
| 10575 | Dark Shadow | (67,899 before drop) |  | n=0, +0 | none | thin |
| 10574 | Dark Shadow Pants | (116,399 before drop) |  | n=0, +0 | none | thin |
| 7713 | Dark Shadow, luk 4, slots 7, wdef 49 | (42,500 before drop) |  | n=0, +0 | n=3, +26,692 | falling book |
| 7680 | Emerald Earrings, crit_damage 3, mdef 26, slots 5 | (113,050 before drop) |  | n=0, +0 | none | thin |
| 7699 | Emerald Earrings, crit_damage 3, mdef 28, slots 5 | (127,498 before drop) |  | n=0, +0 | none | thin |
| 10553 | Evil Skull | (2,909,999 before drop) |  | n=0, +0 | none | thin |
| 7213 | Fairy Wand, matk 69, watk 48, 7 slots | (68,000 before drop) |  | n=0, +0 | n=3, +29,935 | falling book |
| 7638 | Green Napoleon, acc 4, dex 3, slots 5, wdef 22 | (80,750 before drop) |  | n=1, +15,361 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 10561 | Hat Accuracy Scroll: Greater | (3,879 before drop) |  | n=6, +6,688 | n=5, +8,991 | no cap passes the real-fill test (n>=3, both halves positive) |
| 10567 | Mystic Shield | (315,249 before drop) |  | n=0, +0 | none | thin |
| 10566 | Overall Armor DEF Scroll: Intermediate | (16,489 before drop) |  | n=1, +4,400 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 7240 | Overall Armor DEX Scroll: Intermediate | (450,500 before drop) |  | n=2, +15,452 | none | falling book |
| 7233 | Overall Armor STR Scroll: Intermediate | (416,499 before drop) |  | n=2, +20,817 | none | falling book |
| 7712 | Pan Lid, slots 7, wdef 42 | (84,999 before drop) |  | n=0, +0 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 7691 | Pan Lid, slots 7, wdef 43 | (93,500 before drop) |  | n=0, +0 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 10564 | Pet Equip Speed Scroll: Greater | (16,489 before drop) |  | n=1, +2,461 | none | no cap passes the real-fill test (n>=3, both halves positive) |
| 7681 | Pink-Flowered Earrings, crit_damage 5, mdef 42, slots 5 | (679,999 before drop) |  | n=0, +0 | none | thin |
| 7697 | Pink-Flowered Earrings, crit_damage 5, mdef 43, slots 5 | (696,265 before drop) |  | n=0, +0 | none | thin |
| 10555 | Ragged Top | (862,221 before drop) |  | n=0, +0 | none | thin |
| 10562 | Shinkita | (760,469 before drop) |  | n=0, +0 | none | thin |
| 7682 | Shinkita, slots 7, watk 68 | (272,000 before drop) |  | n=0, +0 | none | falling book |
| 10568 | Squishy Shoes | (261,899 before drop) |  | n=0, +0 | none | thin |
| 10569 | Squishy Shoes | (280,760 before drop) |  | n=0, +0 | none | thin |
| 7666 | Steel Avarice, slots 7, watk 30 | (53,975 before drop) |  | n=0, +0 | none | thin |
| 7236 | Steel Avarice, watk 35, 0 slots | (229,499 before drop) |  | n=0, +0 | n=3, +167,135 | falling book |
| 10565 | The Nine Dragons | (465,599 before drop) |  | n=0, +0 | none | thin |
| 7675 | The Nine Dragons, slots 7, watk 73 | (263,500 before drop) |  | n=0, +0 | none | thin |
| 7685 | The Nine Dragons, slots 7, watk 75 | (755,554 before drop) |  | n=0, +0 | none | thin |
| 10556 | Torn-Up Jeans | (1,163,999 before drop) |  | n=0, +0 | none | thin |
| 10554 | Work Gloves | (2,338,776 before drop) |  | n=0, +0 | none | thin |
| 10560 | Work Gloves | (614,332 before drop) |  | n=0, +0 | none | thin |
| 7710 | Work Gloves, crit_rate 2, slots 2, watk 2, wdef 6 | (630,499 before drop) |  | n=0, +0 | none | thin |
| 7709 | Work Gloves, crit_rate 2, slots 3, watk 2, wdef 6 | (807,499 before drop) |  | n=0, +0 | none | thin |
| 7674 | Work Gloves, crit_rate 2, slots 5, wdef 5 | (616,249 before drop) |  | n=0, +0 | none | thin |
| 7705 | Work Gloves, crit_rate 2, slots 5, wdef 7 | (679,999 before drop) |  | n=0, +0 | none | thin |

## Apply file

`trend-work/alert-reaudit-20261208.json` holds every alert with its verdict, new cap and roll rules (from the pre-apply backup, so dropped alerts can be recreated). Apply only after Ryan says go, and leave all alerts off.

## Correction 2026-12-08 11:08
- 7711 Selective 5-slot Coupon: DROP (trade-once per MapleStory Expert; a shop-bought copy cannot be resold, so its flip profit is not real).
- Ryan 11:05: no protected personal alerts. Judged on profit: keep 9511 Pan Lid and 7637 Hat Accuracy Scroll: Intermediate; drop 9509 Dark Pilfer, 7577 Fairy Wing, 9512 Shield Accuracy Scroll: Lesser, 9515 Shoes Speed Scroll: Lesser.
- If applied, the list is 48 alerts. All still off.
