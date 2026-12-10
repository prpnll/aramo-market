# Market Analyst study sprint — 2026-12-09

Scope: public sources only; read-only study. No model, rule, alert, ledger or routine was changed.
Every link below was opened this session. "Analyst inference" means my own reasoning, not the source's claim.
Round-1 gaps, status after Round 2: Castronova VERIFIED (opened the paper, see Round 2 §R2.2); the debt rules VERIFIED against Nexon's official notice summary (planet-helper), while mapleclassic.wiki itself still timed out and has no archive copy; live price trackers skipped on purpose; Discord/meso.watch banned. Round 5: no earlier item re-opened; mapleclassic.wiki still unverified. Round 4: Albion Data Project docs VERIFIED (official project pages), EV 0 near price 1 CONFIRMED from trend.py (read only), mapleclassic.wiki still unverified after 5 more routes. Round 3: Debt rules now also VERIFIED on a second page (ms-classic.com, Oct 22 patch); mapleclassic.wiki still unverified (timed out twice, no archive copy). Warframe.market fields VERIFIED from a community OpenAPI spec (see R3.0).
Only one video transcript was fetchable (see section 7).

## 1. Robust prices and outlier filtering
- Hampel identifier: flag x if |x - rolling median| > 3 * 1.4826 * MAD. Mean +/- 3 SD can miss outliers because the outliers inflate both the mean and the SD, while median/MAD still catches them.
  https://blogs.sas.com/content/iml/2021/06/01/hampel-filter-robust-outliers.html
- Hampel can also replace a flagged point with the rolling median, but a flag is not proof the point is wrong. A real regime change (patch day) looks like an outlier.
  https://blogs.sas.com/content/iml/2021/06/01/hampel-filter-robust-outliers.html
- WoW addon TSM AuctionDB prices are built to resist "poisoning" by astronomically priced postings:
  - Looking only at the cheapest 30% of listings, it cuts at the first 20% price jump after the first 15%.
  - It then drops points beyond 1.5 SD of the survivors.
  - It then blends 14 days of daily values with a half-life of about 2 days.
  https://support.tradeskillmaster.com/tsm-addon-documentation/auctiondb-market-value
- EVE market reports use a volume-weighted daily price and skip days where the high-low gap points to a single odd deal.
  https://evetrade.ru/reports/month/2026-11/
- Analyst inference: our typo filter is one-sided (drops sales under half the median). Arrow transfers sit above the median (5k-20k vs 0.38), so they pass the filter and, once they are a big share of a day's sales, move the median itself. A two-sided filter in log price handles this. A median only survives while outliers are under 50% of the window.

## 2. Wash trades and RMT-style transfers
- Wash-trade detection on NFT markets uses a directed graph per item (one node per address, one edge per sale) and flags closed cycles, so buyer-seller loops stand out.
  https://arxiv.org/abs/2202.03866
  - Result: 3.93% of addresses and 2.04% of sales flagged. Most flagged patterns alternate among a few addresses, i.e. manual trading.
  - Analyst inference: the same graph logic works on our shop data if buyer or seller ids exist (a repeated pair, one seller dominating an item).
- Nexon's Classic World Debt System (live Oct 22; the five blocked actions and the "unfair trading, such as trades involving illegitimately obtained mesos or items" wording are VERIFIED in Round 2 against https://planet-helper.com/gmsclassic/news/n/47102-introducing-the-debt-system-in-maplestory-classic-world/):
  - Covers RMT and "unfair trading", including trades of mesos or items obtained illegitimately.
  - A debt locks trading, shops, Cash Shop gifts and drops until repaid.
  - From Oct 26 the debt can be doubled.
  - 7,061 accounts were banned Oct 15-24.
  https://metaroad.gg/maplestory-classic/news/maplestory-classic-world-debt-system-rmt-double-penalty
- Nexon warns buyers can be penalised for items priced far below or far above worth ("suspicious prices"). Brokers get permanent bans.
  https://metaroad.gg/maplestory-classic/news/maplestory-classic-world-debt-system-rmt-double-penalty
  - Analyst inference: never trade into an outlier-priced item (e.g. basic Arrows at 5k-100k per arrow). Surface it to Ryan as an account risk, not as a trading opportunity.
- Since Oct 29, accounts in debt also cannot pick up dropped mesos or items. Debt covers trades involving illegitimate mesos.
  https://sixpath.wiki/guides/economy
- Reddit after the Oct RMT bans (one user's report): most items fell 20-25% within days. NX items went from about 20k to 13-15k, and the NX-to-meso ratio moved from 1:10 to 1:8. Treat ban waves as a deflation shock. Anecdotal, n=1 post.
  https://www.reddit.com/r/MSClassicWorld/comments/1x9gxw7/the_market_after_rmt_bans/

## 3. Forecast baselines and evaluation
- The naive forecast (last value) "works remarkably well" for many economic and financial series, and is optimal for a random walk. The drift method (naive plus average historical change) is the next baseline.
  https://otexts.robjhyndman.com/fpp3/toolbox.html
- The same chapter gives a naive prediction interval that widens as sigma * sqrt(h) with horizon h, and a residual-bootstrap interval for non-normal errors. Check interval coverage, not just point error.
  https://otexts.robjhyndman.com/fpp3/toolbox.html
- Fitted values that use the whole sample (e.g. a drift fitted on all data) are not true forecasts. This backs our no-hindsight backtest rule.
  https://otexts.robjhyndman.com/fpp3/toolbox.html
- The same chapter credits Hyndman and Koehler (2006) for MASE (error scaled by the naive error). MASE below 1 means the model beats the naive forecast. I did not open that paper.
  https://otexts.robjhyndman.com/fpp3/toolbox.html
- Analyst inference: "beat the baseline 4 of 8" is 50% with a 95% interval of roughly 16%-84% (exact binomial). It cannot separate us from a coin flip. About 30+ scored forecasts are needed before judging skill.

## 4. Momentum vs mean reversion
- Time-series momentum: an asset's own past return predicts the next 1-12 months in the same direction, then partly reverses at longer horizons. It held for each of 58 liquid futures.
  https://w4.stern.nyu.edu/facdir/lpederse/papers/TimeSeriesMomentum.pdf
- Weekly returns: US stocks show a brief reversal, then a long-lasting continuation. Extreme weekly moves were "not extreme enough" ex post, with or without public news.
  https://www.rogutierrez.net/files/Long-lasting-weekly-momentum_2008.pdf
- Fit to our data: momentum 71% vs reversion 22% matches the continuation literature. Analyst inference: after a patch shock, assume the 7d move continues.
- Analyst inference for the 7d-down / 30d-up conflict: the literature says the 30d level is not a magnet. Anchor on recent fills, not the 30d median. The same case caused the Mokbi miss.

## 5. Liquidity, undercut and fee math
- Fee: you keep 97% of the list price. To net X, list X/0.97 (100k in hand needs about 103.1k). The in-game store window shows the 3% warning. The page flags it as one screenshot only, and says direct trade-window sales are unconfirmed.
  https://sixpath.wiki/guides/free-market
- Analyst inference from our formula net = price - floor(price*3/100): floor(3p/100) = 0 for p <= 33, so there is no fee below 34 mesos. EV 0 on items near 1 is therefore not a fee effect. It comes from tick and rounding (a 1-meso undercut is a huge percentage) or from how the model computes per-unit EV. [Round 4: CONFIRMED by reading trend.py, see R4.0. Cause = whole-meso truncation of a sub-1 per-unit EV; already patched in the current file.]
- Flipping tools (HeneFM) set the resale price at the lower of the recent sale median and the cheapest other ask, so the profit survives an undercut. Profit = resale - tax - buy.
  https://henefm.com/guides/flipping
- Same page: time to resell is estimated from sales per day and how many shops ask the same price ahead of you. Few sales a day means a slow resale. Also check how old the listing snapshot is.
  https://henefm.com/guides/flipping
- Club FM pricing rules: "Typical" is the middle of the last 24h of sales (3 days when quiet). Price just under the cheapest listing to sell fastest. Never go below the low end of recent sales, or below what an NPC pays.
  https://maplefm.gg/guides/price-an-item/
- Same page: equips price by stat roll and scrolls by success rate, so mixed grades give false medians.
  https://maplefm.gg/guides/price-an-item/
- Six Path pricing rules: an ask is only a hope, so match the last few real sales. Thin items are unreliable. Check the price on the day you sell.
  https://sixpath.wiki/guides/free-market
- Analyst inference: a time-to-sell proxy is (listings at or below my price) / (sales per day). A cheap sibling, the share of no-sale days, helps for thin items.

## 6. Classic World behaviour around patches, events and supply
Nov 18 update ("Forgotten Hollow"), per U4N's Windia report: https://www.u4n.com/news/maplestory-classic-world-post-patch-market-shifts.html
- Category moves were small (weapons < 1%, scrolls about -2%, ammunition about -6%, cash items +47%). The real action was single items, so use item-level data, not categories.
- 2-handed-sword attack scroll 60% went 140k to 210k in a week (about 3x from 70k on Nov 1), about 180 sales a day. Cause given: new Lv 52 weapon Lion's Fang. This is our Bow Int +52% analog.
- Staff magic scroll +31%, Fairy Wings +43%. The scroll's rise started Nov 13, before the patch, so part of a patch move may be anticipation.
- Crafting level 9 recipes used 45 Magic Fragments each: fragments +48%, Black Crystal Ore +37%, over 50k fragments traded a day. Consumed materials rise when a recipe opens.
- Glove crit scroll 60% fell 44% in one day (420k to 235k) after about 12 flat days. The cause given is a new craftable 100% alternative. Expect a step drop when a substitute appears, not a slide.
- Cheaper shop permits (1,500 NX to 100 NX until Dec 9) raised seller supply. U4N calls this "plausible", not proven.
- Thin items such as snail shells (29 sales) can print fake highs. Check repeat buyers before trusting a mover.
- Fashion box +47% before its Dec 2 removal. Items leaving a shop or expiring (crates last 7 days) get a pre-expiry bid. Crates should be sold first; reset scrolls have no timer.
  https://sixpath.wiki/guides/free-market

Dec 9 v3.0.0 notes, per MS-Classic: https://ms-classic.com/news/december-update-v3-0-patch-notes
- Star recharge prices roughly doubled: Mokbi 500 to 1,000, Kumbi 600 to 1,200, Icicle 600 to 1,200, Tobi 700 to 1,500, Steely 800 to 1,800, Ilbi 900 to 2,200. More monsters now drop Mokbi, Tobi and Steely.
  - Analyst inference: that is cost up and supply up together, which fits the star crash (Mokbi -21.8%).
- Six new Lv 45 Warrior weapons: Kaiser (1H axe), Iron Truncheon (1H blunt), Bardiche (2H axe), Spiked Mace (2H blunt), Heavenpiercer (spear), Ascetic Path (polearm). Analog watch-list: attack scrolls for those weapon types, like 2H sword on Nov 18. The notes don't say where they drop. This is a hypothesis, not a call. Nov 18 added 15 weapons and only some weapon scrolls moved.
- Lucky Seven (Rogue) was cut, Steal was cut, and the notes say thieves "get the short end".
- Bowman changes (more Crossbow damage, bows and crossbows switch to melee about 30% sooner) are more likely to touch arrows and bow scrolls. Direction unproven.
- Event dates for event priors: Happyville to Jan 5 2027, New Year's Dec 31 - Jan 1, Winter Box Jan 6-19.

Supply, inflation and sinks:
- Meso Index (Oct 14-20): the index fell 16.2%, gear and NX items cheaper, scrolls and rare cosmetics higher than launch. Faucets are drops, NPC sales and quests. Sinks are the 3% fee, crafting fees, NPC shops and repaid debt. Their advice: gear hoarded for resale drifts down.
  https://mesoindex.com/learn/guides/meso-inflation
- Scrolls sell to NPCs for 1 meso and are consumed on use, so demand renews. Scarcity (no shop sells it) beats stats. Don't compare against Founder's Access (October) prices.
  https://sixpath.wiki/guides/economy
- Potions, stars and arrows are the main hourly sink. Stars cost about 150 mesos to recharge per Subi stack instead of 500 for a new set.
  https://ms-classic.com/guides/meso-sinks-and-saving-mesos
- Reddit (single question post, no answers read): scrolls "tanked" about 2 months ago as new players sold quest scrolls. Low confidence.
  https://www.reddit.com/r/MSClassicWorld/comments/1xell4b/scroll_market_has_absolutely_tanked/

## 7. Other virtual-economy evidence
- OSRS study (Grand Exchange, Aug 2021-Aug 2022): a 1% sales tax did not change volume at the tax boundaries. An item sink raised luxury prices (+7.0 and +14.7 percentage points for the two sink rounds) with no volume loss. The illicit gold market looked unaffected.
  https://arxiv.org/pdf/2210.07970
  - Analyst inference: a cost or fee change moves price, not volume. Expect volume to hold after the star cost rise.
- EVE: in Jan 2026, PLEX (the cash-shop token) plus PLEX-related items was about 36.6% of market spending (175.1T + 132.5T of 840.8T ISK; the blog states the 63.4% non-cash-shop share). PLEX fell 20.1% over a year while the money supply rose 15.8%. The author credits cash-shop and store sales, so developer events can outweigh money supply.
  https://nosygamer.blogspot.com/2026/02/a-different-look-at-eve-onlines-monthly.html
  https://nosygamer.blogspot.com/2026/07/the-june-2026-monthly-economic-report.html
- EVE store sales: the Nov 6-26 sale added PLEX supply and the Omega discount added demand. Store events move the traded price through both sides.
  https://evetrade.ru/reports/month/2026-11/
- Merchant video (transcript, different MMO, low weight): price from the last about 10 completed sales, ignore very low and very high outliers, check buy and sell volume, and prefer fast-moving, high-volume items.
  https://www.youtube.com/watch?v=c9IFYDmLggc

## 8. Proposals for Ryan (proposals only, nothing implemented)
1. Two-sided robust outlier filter. Run it on log price: trailing rolling median +/- 3 * 1.4826 * MAD, with a MAD floor, replacing the "under half the median" rule. Add a hard rule that a sale over 10x or under 0.1x the 30-day robust median is excluded and logged. Backtest on the Arrows data first. (see §1, §2)
2. RMT / transfer flag. Mark item-days where one seller or one buyer-seller pair takes a large share, or one round price repeats day after day (arrows: round prices for days, stacks of 1,000). Excluded sales stay in the DB, tagged. Flagged items get "no model call". (see §2, NFT wash-trade paper).
3. Trend-conflict handling. When 7d is down and 30d is up, price off last-k fill VWAP (or 7d fill median plus drift), never off the 30d level. Backtest against the current rule on Mokbi, Kumbi and Icicle. (see §3, §4)
4. Patch/event feature table. Log each patch with typed flags: new weapon class, recipe consumption, substitute item, cost change, supply change, permit price change, store sale. Report analogs with n and the realised move. Don't use as a signal until backtested. (see §6)
5. Forecast scoring. Add a drift baseline, MASE and interval coverage. Report n beside every hit rate. Hold judgement until about 30 forecasts. (see §3)
6. Low-price items. Compute EV in stack terms (e.g. per 1,000) and model tick size. Fee is zero below 34 mesos, so EV 0 is likely a tick-size or rounding artefact in unit terms (check the model code first). (see §5)
7. Liquidity haircut. Add the time-to-sell proxy (listings ahead / sales per day) and no-sale-day share to SELL/CUT EV for thin items. The "fewer than 20 sales a day" caution then becomes numeric. (see §5)
8. Debt-risk screen. Auto-skip any buy or sale where the price is more than 10x from the robust median, and tell Ryan. (see §2)
9. Stars. Add recharge cost and drop-supply changes as known inputs to the star model once the v3.0.0 fills settle. Today's drop fits cost and supply together. (see §6, §7)

---

# Round 2 — 2026-12-09

Same rules as Round 1: public pages only, no market API calls (I read documentation pages, not API responses), no meso.watch, no Discord, no secrets, no model/rule/routine/alert/ledger changes, model code not opened. Every link below was opened. "Analyst inference/calc" = my own reasoning or arithmetic, not the source's claim.

## R2.0 Verification status
- Castronova: VERIFIED (section R2.2). Debt System rules: VERIFIED via Nexon's official notice summary (Round 1 §2 updated).
- [Round 3 update: Warframe.market statistics fields now VERIFIED, see R3.0.] Was unverified in Round 2: Warframe.market's statistics fields (the OpenAPI spec page I opened was empty), the Albion Data Project docs (I opened only a third-party design doc built on it), and the cause of EV 0 near price 1 (inference only, see Round 1 §5).
- Not verified: a "meso price fell nearly 15%" figure for the 2021 GMS incident came from a search summary only. The NamuWiki page I opened gives direction, not sizes.

## R2.1 How other trackers clean outliers
- Fuzzwork/EVE Nexus: the quoted "percentile" price is the volume-weighted price of the cheapest 5% of sell volume (for sells), not the min or the mean. It values what you can take instantly. https://www.evenexus.app/methodology
  - The Fuzzwork sample shows why: for one mineral the sell side has median 6.38, a max of 2,201,571 and stddev about 177k, while the 5% percentile is 5.92. Max and SD are poisoned by a stray order; the percentile and median are not. https://market.fuzzwork.co.uk/api/
- EVE market reports: volume-weighted daily price, skipping days where the high-low gap signals a single odd deal (Round 1, same page: https://evetrade.ru/reports/month/2026-11/).
- Saddlebag Exchange (FFXIV) removes "suspicious sales" from all statistics and shows them separately. Its stated cause is gil laundering: one account posts an item at an absurd price and a second account buys it, to move currency past a cap, usually on items with a reduced sale tax. Items that sell for hundreds of millions are labelled "outlier sales, not a real chance of selling for that price". https://saddlebagexchange.com/blog/guides/how-to-use-item-data-searches-to-help-you-find-good-items-to-trade
  - Closest public analog to our arrow transfers: round, huge prices on a cheap item, between a few accounts. Analyst inference: same fix (quarantine and label, don't average).
- Saddlebag competition metrics: green if undercutters move prices by less than 10k and gaps between postings exceed 30 min. A posting gap under 1 min suggests a bot. Analyst inference: time-between-relists per seller is a usable undercut-pressure signal. Same page.
- OSRS Wiki real-time prices: 5-minute and 1-hour averages of the high and low sides with trade counts, plus the latest high/low with timestamps; the page I opened documents no outlier filter. Data before 2026-09-30 came from RuneLite only, later data from Jagex (a source change; watch for series breaks). https://oldschool.runescape.wiki/w/RuneScape:Real-time_Prices
- OSRS Grand Exchange guide price: since the 2026-09-30 update it refreshes every 3 hours (was 24h) and moves up to 20% per update (was 5%), with low-volume items refreshed more often. The page still says low-volume guide prices can be inaccurate. Jagex says it intervenes only as a last resort against manipulation. https://oldschool.runescape.wiki/w/Osrs_grand_exchange
- Gielinor Gains (OSRS update tracker): compares the typical price over the 3 days before an update with the latest day, and never lists items under 1M GP/day as big movers because a few trades can swing them. https://www.gielinorgains.com/game-updates
- Albion design doc (built on AODP data): drop prices older than about 2h, drop price 0, cross-check against the 7-day moving average (spread over 3 sigma means outlier, not opportunity), and use item_count to judge liquidity. Example flagged: sell_price_min 580 vs sell_price_max 13,292. https://glama.ai/mcp/servers/cesarscf/albion-market-ia
- Club FM and HeneFM define "typical" as the middle half of recent sales and resell at the lower of the sale median and the cheapest other ask (Round 1 §5). Analyst inference: nobody opened here relies on a mean.
- Common pattern: robust centre (median, low-percentile of volume, middle half), a volume floor, a freshness floor, and a quarantine for sales that look like transfers. TSM's 20%-jump cut (Round 1 §1) is the one rule built for listings, not sales.

## R2.2 Patch and event shocks: dated sizes and decay
OSRS "The Fractured Archive" (released 2026-10-20), new raid items; prices vs first day: https://www.gielinorgains.com/game-updates/2026-10-20-the-fractured-archive-out-today
- Rondache 338M to 11.2M GP: -90.3% by week 1, -97.0% by month 1, -96.7% now.
- Obligator 4.4B to 1.89B: -37.7% week 1, -47.1% month 1, -57.1% now.
- Zorya's Tome -93.6%, Ascension crossbows -85.8%, Ascension bolts -67.6% since first day.
- Analyst calc: about two-thirds to three-quarters of the month-1 log decline had happened by day 7 (Rondache 66%, Obligator 74%). The first-day price is a scarcity premium that bleeds fast.
- The 2026-10-28 update raised the Ascension shard buy limit from 100 to 30,000. Shards fell 11.1% (783 to 696), bolts -65.1% (209 to 73), Rondache -65.7% vs its pre-update price. Rondache's -46.7% in week 1 after that update was mostly the earlier decay continuing, so "move since update" mixes event effect and prior trend. https://www.gielinorgains.com/game-updates/2026-10-28-halloween-event-2026-tfa-tweaks-and-more
- Sink change after the crash: the 2026-12-01 update let Death's Coffer take more of these items; Rondache +10.7%, Hallowfell +15.5%, Crimson kisten -15.3%. By 2026-12-09 Rondache was a further +5.9% on a later update. Analyst inference: a sink gives a bounce of about 10%, not a reversal of the crash. https://www.gielinorgains.com/game-updates
- Other dated moves on that index: Obligator -32.5% (Nov 3) and -28.9% (Nov 11) vs each update's own baseline (continued decay); Net trap -60.3% since its Oct 7 release; Butterfly jar +44.0% after the Oct 14 gathering update. Same page.
- Source caveat from the page itself: a move shows what happened next, not proof the update caused it.

WoW Classic / Season of Discovery (anecdotes, one server each, low weight):
- A stockpile review before Phase 2: recipes and herbs mostly lost money (stockpiled or leveled past); thick leather bought at 6-7s sold at about 13.5s then fell back to 6-7s; Bolt of Mageweave bought at 20-22s was over 50s; silk and truesilver paid only if sold between the reveal and the release. The author blames gold sinks (mount, epic recipes) for deflation. https://www.reddit.com/r/woweconomy/comments/1aurtyq/sod_stock_preparation_for_p2_what_worked_and_what/
- A newcomer's post: small flame sacs and wildvine roughly halved within days of being farmed once others noticed. n=1. https://www.reddit.com/r/classicwow/comments/1atu262/big_price_drops_on_items_i_farmed_for_gold/
- Analyst inference: stockpiling pays when the patch consumes the item (crafting, new recipe) and fails when it only adds supply or buyers spend elsewhere. This matches Nov 18 in Windia (Magic Fragments up, crit scroll down; Round 1 §6).

MapleStory (GMS) and Classic World:
- GMS 2021 probability scandal (Feb 18 - May 28, 2021): the NamuWiki page lists "in-game item sales increase, prices fall, meso market price plummets". No sizes or recovery dates on the page I opened. https://en.namu.wiki/w/%EB%A9%94%EC%9D%B4%ED%94%8C%EC%8A%A4%ED%86%A0%EB%A6%AC%20%ED%99%95%EB%A5%A0%EC%A1%B0%EC%9E%91%20%EC%82%AC%EA%B1%B4
- Classic World, Nov 30 - Dec 6 weekly report (GMS Hub): the biggest risers and fallers were thin items (Blue Arten 300k to 22.2k, -93%; Cat Soul +117%). Gaps mark days with fewer than 5 listings. Analyst inference: weekly mover lists are dominated by thin items; our n filter matters. https://gms-hub.com/en/report/
  - Same page, megaphone buy calls that week: Gloves Attack Scroll 60% 269, Tobi Throwing Stars 196, Kumbi 177, Steely 134. Priced Dec 6: Kumbi 849.5k, Tobi 4M. Buy calls were high before the star crash. A demand signal is not a direction call.
- Castronova (EverQuest, 2001): items get so cheap that "the item is just loot", priced at what a merchant NPC pays. New items keep a player-to-player market alive only through initial scarcity. Overall index 100 to 71 in 3 quarters (-29%), expansion-era items -59%, older items -17%. Platinum price fell from $0.0133 (May) to $0.0098 (Sept), about -25% in a quarter, measured on completed auctions with a clear winning bid only. https://cyber.harvard.edu/studygroup/castronova.pdf
  - Analyst inference: NPC price is a hard floor for EV (Club FM says the same); new-item premiums decay; use completed sales only.

Decay summary (analyst): new-item premium decays 90-97% in 1-4 weeks (OSRS Rondache), with most of it in week 1; a supply cut or sink bounce is about +10%; a substitute step-drop (glove crit scroll) is one-day, not gradual; a consumption recipe lifts inputs for weeks (Round 1 §6). Not enough Classic World history yet to put decay times on star or scroll patch shocks.

## R2.3 Scoring forecasts and ranges
- MASE scales error by the in-sample one-step naive MAE. Hyndman and Koehler say MAPE-type measures can be infinite or undefined, and that multi-step scaled errors are typically above 1 because the scale is a one-step error. https://robjhyndman.com/papers/mase.pdf
  - Analyst inference: for our 72h forecasts the naive denominator must be horizon-matched (mean |y(t) - y(t-72h)|), or MASE above 1 does not mean worse than no-change.
  - FPP3 recommends against sMAPE. https://otexts.com/fpp3/distaccuracy.html
- Pinball (quantile) score: Q = 2(1-p)(f-y) if y < f, 2p(y-f) otherwise; at p = 0.5 it equals absolute error. Winkler score for an interval = width + (2/alpha) * distance outside. https://otexts.com/fpp3/distaccuracy.html
- CRPS equals twice the integral of the pinball score over all quantile levels, so the average pinball over many quantiles approximates it. https://fabletools.tidyverts.org/reference/distribution_accuracy_measures.html
  - Analyst inference: with fewer than about 50 scored ranges, report pinball at 0.1/0.5/0.9 plus coverage and width rather than a CRPS number.
- Interval coverage (analyst calc): a true 80% interval scored over n ranges has a 95% sampling band of about +/-25 points at n=10, +/-17.5 at n=20, +/-11 at n=50. A coverage reading below 40 scored ranges is mostly noise.
- Diebold-Mariano: test E[loss differential] = 0, with the Harvey-Leybourne-Newbold small-sample rescale sqrt((P+1-2h+h(h-1)/P)/P) compared with t(P-1). Use HAC standard errors when forecasts overlap. https://davidubilava.com/forecasting/docs/comparing-forecasts.html
  - Implementation reference: statsmodels diebold_mariano_test(..., harvey_adj=True, horizon=h), with mae/mse/poly or a custom loss. https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.diebold_mariano_test.html
  - Analyst inference: logged 72h forecasts made daily overlap; score a non-overlapping subset or use HAC.
- Sign test vs no-change (exact binomial, analyst calc, one-sided 5%):
  - 4 of 8: p = 0.64; 95% interval 16%-84%. At n=8 you need 7 wins to reject, and power at a true 70% win rate is 26%.
  - Forecasts needed for 80% power: true win rate 0.60 needs 158; 0.65 needs 69; 0.70 needs 37; 0.75 needs 23.
  - Our model hit rates: SELL 0.90 on n=90 has a 95% interval of about 82%-95%. CUT 0.515 on n=33 has about 34%-69%, which cannot be told from a coin flip. Rates are reconstructed from the stated figures (81/90, 17/33).

## Proposals for Ryan (Round 2, proposals only, nothing implemented)
10. Fuzzwork-style low-percentile price: for LIST and CUT prices on the sell side, use the volume-weighted price of the cheapest 5% of listing volume, in addition to the median of clean sales. Ignore max and SD. Compare against the Round 1 filter in a backtest. (see R2.1)
11. Suspicious-sale quarantine with reason codes: price ratio over 10x the robust median, a repeated seller-buyer pair, one round price repeated across days, a seller with relist gaps under 1 min. Show each item's quarantined share, like Saddlebag. Keep rows tagged, never delete. (see R2.1, Round 1 §2)
12. Volume gate for reports and movers: do not rank or score items below a sales-per-day floor (Gielinor Gains uses 1M GP/day; the existing 20/day cutoff is the natural analog). (see R2.1, R2.2)
13. Event-effect attribution: store each patch's pre-update 7d trend and measure the effect as deviation from that trend, not raw % since the update (Rondache example). Add `days_since_first_trade` as a feature; new-item premiums decay fastest in week 1. Backtest before any use. (see R2.2)
14. Scoring protocol: horizon-matched naive denominator, pinball at 0.1/0.5/0.9, Winkler for ranges, coverage with its sampling band, DM-HLN with HAC on non-overlapping forecasts, sign test only after about 37+ scored forecasts, hit-rate intervals beside every rate. (see R2.3)
15. CUT call credibility: the CUT hit rate has a 95% interval of 34%-69% on n=33. About 96 CUT outcomes are needed for a +/-10-point interval at p near 0.5. Until then print CUT as "no model call" or show the interval next to it. (see R2.3, analyst calc)
16. NPC-price floor: use the NPC sell price as a lower bound on any hold or CUT EV. Trackers publish the "worth more at NPC" list. (see R2.2, Castronova)
17. Optional demand input: public megaphone buy-call counts (GMS Hub weekly report) as a demand feature. Needs Ryan's approval to collect, since collection would be new scraping. (see R2.2)

---
# Round 3 — 2026-12-09

Same rules: public pages only, no market API calls, no meso.watch, no Discord, no secrets, no model/rule/routine/alert/ledger changes, model code not opened. Every link below was opened this session. "Analyst calc/sim" = my own Python on assumed numbers, not a source claim. All simulations are illustrative; the price spreads are assumptions, not our data.

## R3.0 Verification status (what Round 3 closed)
- Warframe.market statistics: VERIFIED from the community OpenAPI spec (WFCD/market-api-spec). `/items/{url_name}/statistics` returns `statistics_closed` and `statistics_live`, each with a `90days` list of daily rows: `datetime, volume, min_price, max_price, open_price, closed_price, avg_price, median, donch_top, donch_bot, id`. Analyst inference: a daily median plus min/max plus volume is the same shape as our per-day table, and Donchian top/bottom is a ready-made range band. Caveat: this is a community spec; the official docs page (warframe.market/api_docs) returned 403 to my fetch tool and a Cloudflare check page to curl, so I did not read it. https://raw.githubusercontent.com/WFCD/market-api-spec/master/openapi.yaml
- Debt System: second page confirms the Oct 22 rules (blocked while in debt: Store Permit, Hired Merchant, trade, Cash Shop gifting, dropping items; repay in town via "Repay Illegal Mesos", installments OK; "unfair trading" = trades with illegitimately obtained mesos or items; the system can hit receivers, not only sellers). https://ms-classic.com/news/october-22-maintenance-debt-system
- Oct 29 (v1.1.0) added: a player in debt can no longer pick up items other players dropped; monster drops they defeated are still pickable. Same notes: Final Attack Spear/Polearm absorb cap 15% (was 25%), Arrow Conversion now 100 Arrows for Bows <-> 50 for Crossbows per craft, Clang/Drake/Tortie/Copper Drake HP lowered. Source is a community notes site built from Nexon's notice and client data. https://henesys.gg/updatenotes/v1-1-0
  - Analyst inference: the arrow-conversion change (a 10x larger craft, same rate) could shift arrow supply patterns, but I have no data tying it to the 5k-20k arrow transfers. Do not assume a cause.
- STILL unverified: mapleclassic.wiki Debt page and its Oct 29 update page (both timed out, archive.org has no copy; the two pages above cover the same rules). [Round 4: Albion docs now VERIFIED and EV 0 near price 1 CONFIRMED, see R4.0. mapleclassic.wiki still unverified.]
- Source-hygiene note: PSU STAT 415, Variance Explained and an MDPI hedonic paper errored (500/403), so none is cited.

## R3.1 Robust resale estimators when sales are few
- Harrell-Davis (HD) quantile = a weighted average of all order statistics with Beta weights (for the median, a=b=(n+1)/2). It was designed for small samples and gave more than 1.1x the efficiency of the usual sample quantile for most light/heavy distributions tested, except Cauchy-like ones. Authors do not recommend it for small n with extreme quantiles. http://rfuncs.project.s3.amazonaws.com/Harrell82A+New+Distribution-Free+Quantile+Estimator.pdf
- Heavy tails or outliers: trimmed and winsorized HD beat plain HD, trimmed best; for light tails the estimators are about equal (n = 3-40 simulated). https://aakinshin.net/posts/wthdqe-efficiency/
- Hodges-Lehmann = median of all pairwise averages; its breakdown point is about 29%, so it tolerates a minority of outliers. https://en.wikipedia.org/wiki/Hodges%E2%80%93Lehmann_estimator  Trimmed/winsorized means: I did not open a standalone source; their behaviour here comes only from the sim below (and the trimmed-HD page above).
- Analyst sim (log price, 4,000 samples per cell, true centre 0; RMSE ~ relative price error; 10% of sales are x10 or /10 outliers like our arrow transfers):
  - Clean data, sd of log price 0.15: n=5 mean .067, HD .069, trim20 .071, median .080; n=12 mean .043, HL .044, trim .045, HD .047, median .051. HD/HL/trim beat the median by about 8-15%.
  - With 10% outliers, sd 0.15: n=5 median .149, trim .197, HD .211, HL .236, mean .337; n=8 median .077, HD .108, HL .131, trim .163, mean .264; n=12 median .058, HD .063, trim .088; n=20 HD .043, median .045, trim .045 (mean .166).
  - Same ranking at sd 0.30 (n=8 with outliers: median .142, HD .159, mean .279; n=20: HD/trim .085, median .091).
  - Reading (analyst): below about 12 sales the plain median is the safest; from about 20 sales HD or a 20% trimmed mean is about 5-10% more precise (more in clean data); the mean is never safe where transfer-type outliers exist.
- Shrinkage / empirical Bayes: James-Stein-type rules pull each item estimate toward the group mean by a weight B; Efron's baseball example shrank each estimate 78% of the way to the grand mean and called it an over-shrinker that is favorable for total squared error. Efron also flags "relevance": which other cases belong in the group is the hard part. https://www.efron.ckirby.su.domains/papers/2021EB-concepts-methods.pdf
  - Analyst sim (60 items, item log-level spread tau, sale noise sd 0.30, shrink item medians toward the group mean with weight from the observed spread): tau 0.15 (similar siblings): RMSE raw -> shrunk = n=3 .200->.129 (-36%), n=5 .160->.114 (-29%), n=10 .110->.091 (-17%), n=20 .081->.072 (-11%). tau 0.40 (unlike items): only -10% at n=3 and -4% at n=10. Group mean alone is far worse (.40).
  - Analyst inference: shrink only inside tight families (same scroll tier, same equip base, same set of similar sales spread). Mixed families give little gain.
- Comparables / hedonic for equips: the real-estate literature predicts a "normal" list price from a hedonic regression on attributes and measures Degree of OverPricing = log(list) - predicted log(list). https://eres.scix.net/pdfs/eres2001_105.content.pdf  (I did not open a game-equip hedonic source; applying it to varying-stat equips is analyst inference: regress log sale price on the stat rolls and star level within an equip base, then price the rolled stats, not the item name.)

## R3.2 Real drops vs noise
- CUSUM: S_{n+1} = max(0, S_n + x_n - omega), alarm when S exceeds a threshold; it is built to detect a persistent shift quickly while ignoring wobble. https://en.wikipedia.org/wiki/CUSUM
- Bayesian online change-point detection (Adams and MacKay): keep a posterior over "run length" since the last change, with a hazard prior for how often changes happen; works online, one observation at a time. https://arxiv.org/abs/0710.3742
- Bootstrap CI on a median: with integer prices the bootstrap median takes few values (in the SAS example over 80% of resamples had the same median); a smooth bootstrap adds small jitter (U(-0.5,0.5) for integers) and gave a much narrower interval. https://blogs.sas.com/content/iml/2016/08/17/smooth-bootstrap-sas.html
  - Analyst caution: that narrower interval is not automatically better. The jitter only makes sense when prices are rounded to a unit much larger than the true noise; for mesos at 10^4+ the plain order-statistic CI (R3.4) is safer.
- Analyst sim, CUSUM on the daily median of m sales/day (sale noise sd of log price 0.25, drop of 0.20 in log = about -18%, reference level and spread known, lower-side CUSUM on z-scores, omega 0.5):
  - h=5: false alarm in a 60-day clean run 2-5%; median detection delay 7 days at m=3/day, 3 days at m=10, 1 day at m=30, same day at m=100. Never missed within 40 days in any case.
  - h=4: faster by about 1-2 days at the lowest volumes but 7-14% false-alarm runs.
  - Analyst reading: at m=3/day the -18% drop is only 1.1 standard errors of a daily median, so any single-day "drop" at that volume is noise; the CUSUM accumulates across days and calls it in about a week.
- Control-chart rule of thumb (analyst): chart the daily median of clean sales with limits = baseline median +/- 3 * 1.4826 * MAD of the daily medians, as in the Hampel identifier of Round 1 §1; use CUSUM, not single-point limits, for drops smaller than about 2 standard errors.
- Not opened: any EWMA chart source; not cited.

## R3.3 Sell-through and the list-price trade-off
- Houses (Guren): list 1% above the local mean cuts the 13-week sale probability by 1.4 points on a base of 46.8 (about -3%); list 5% above cuts it by 14 points (-30%). Raising price above the market is steeply punished; cutting below it helps only slightly (concave demand). https://people.bu.edu/guren/Guren_momentum_causes_consequences.pdf
- Anglin et al.: a 1% higher list price at DOP=0 raises average time on market by 1.3%, and the effect is larger in segments where comparable list prices are tightly grouped. Withdrawn listings carry a higher list price, and ignoring them (censoring) biases time-on-market estimates downward. They use a Weibull hazard model. https://eres.scix.net/pdfs/eres2001_105.content.pdf
- Kaplan-Meier: the standard non-parametric way to estimate the share still unsold at time t while counting listings removed without selling (right-censored) correctly: S(t) = product of (1 - d_i/n_i). https://en.wikipedia.org/wiki/Kaplan%E2%80%93Meier_estimator
  - Analyst inference: our shop listings that expire or are delisted unsold are censored, not "sold in 7 days". The Round 1 proxy (listings at or below my price / sales per day) ignores them.
- Analyst derivation, optimal list price with a fee and an opportunity cost: let sale rate lambda(p) fall with price at elasticity e (lambda ~ p^-e) and let r be the per-day cost of holding the item and slot. Expected value per listing V(p) = 0.97 * p * lambda/(lambda + r). Then d ln V / d ln p = 1 - e * r/(lambda + r), so the optimum is where e = 1 + lambda/r.
  - A proportional 3% fee multiplies V by 0.97 and does not move the optimal list price. It only moves the buy threshold (buy at or below 0.97 * resale - target margin). The floor() makes the fee exactly 0 up to 33 mesos and 1 meso at 34-66, so only at tiny prices does it change tick math.
  - Illustrative numbers only: with lambda = 0.2/day and r = 0.05/day the optimum is e = 5: keep raising the price while a 1% rise cuts the sale rate by less than 5%. On Guren's house curve (about -3% sale probability per +1%, -30% per +5%, i.e. e around 3 then 6) that stops at roughly +1% to +4% above the market. Houses are not Windia; this shows the method, not a target.
  - e and lambda have to come from our own sales-by-relative-price data; none is known.

## R3.4 How many sales before you trust a median
- Distribution-free CI for the median: with n independent sales, the interval from the k-th smallest to the k-th largest has coverage P(k <= W <= n-k) with W ~ Binomial(n, 0.5); ranks are discrete, so real coverage usually exceeds the target, and with ties the wider interval is the conservative choice. R: DescTools::QuantileCI. https://library.virginia.edu/data/articles/distribution-free-confidence-intervals-percentiles
- Exact ranks (analyst calc from Binomial(n, 0.5), 95% target, interval = k-th lowest to k-th highest sale): n=6 (k=1, actual 96.9%); n=8 (1, 99.2%); n=10 (2, 97.9%); n=12 (3, 96.1%); n=15 (4, 96.5%); n=20 (6, 95.9%); n=30 (10, 95.7%); n=40 (14, 96.2%); n=50 (18, 96.7%); n=100 (40, 96.5%).
  - Minimum n for any 95% interval is 6 and it spans min to max; a 90% interval needs n=5. With 3-5 sales the honest statement is the range, not a median.
- Precision in price terms depends on spread. Large-sample rule (analyst): relative half-width of the 95% CI about 2.46 * s / sqrt(n), where s = sd of log sale price (use 1.4826 * MAD of log price from clean sales). Sample size needed (formula; simulated exact order-statistic CI in brackets):
  - s=0.10: +/-10% needs n=7 (9); +/-5% needs n=25 (30)
  - s=0.20: +/-10% needs n=25 (30); +/-5% needs n=97 (101)
  - s=0.30: +/-10% needs n=55 (56); +/-5% needs n=218 (218)
  - s=0.50: +/-10% needs n=151 (149); +/-5% needs n=604
  - Analyst reading: n halves the width only when it quadruples. For items whose sale prices spread 20% or more, a median from under 30 sales cannot be trusted to better than +/-10%. Shrinkage toward a family median (R3.1) is the practical way to get below that with fewer sales.
- The spread s is NOT known for our items. The model should log it per item; until then treat these as examples.

## Proposals for Ryan (Round 3, proposals only, nothing implemented)
18. Print an order-statistic CI next to every median: for n sales, report the k-th lowest to k-th highest from the table above, and print "range only" for n under 6. Replaces the single-number "thin" flag with an actual interval. (R3.4)
19. Estimator ladder by sample size: n under 6 = range only; 6-12 = median; 13-30 = Harrell-Davis or 20% trimmed mean after a two-sided filter; above 30 = same plus bootstrap CI. Never use the plain mean where transfer-type outliers can appear. (R3.1)
20. Empirical-Bayes shrinkage inside tight families (same scroll tier, same equip base): shrink a thin item's median toward its family median with weight from the observed spread. Test offline on past data first; the simulated gain is 10-35% lower error at n of 3-10 only for similar items. (R3.1)
21. CUSUM drop alert for the CUT/SELL check: on the daily median of clean sales, alarm at h=5 with omega=0.5 (false alarm 2-5% over 60 days); for items under about 3 sales/day treat any single-day move as noise and wait for the cumulative sum. Backtest against the Mokbi and Nov 18 cases first. (R3.2)
22. Log time-to-sale with censoring: record listing start, price relative to the clean median at listing, and the outcome (sold, expired, delisted). Fit Kaplan-Meier by price band; this is the data for the optimal-list-price rule. Needs only our own shop records. (R3.3)
23. List-price rule: choose the price where the sale-rate elasticity e equals 1 + lambda/r (R3.3); the 3% fee does not change it, so keep the fee in the buy threshold only. Needs item-level e and lambda from proposal 22 before use.
24. Hedonic table for equips with variable stats: fit log price on stat rolls within a base item, price by rolled stats, show "price vs expected" like DOP. Only if equip sales are frequent enough (about 30+ per base item). (R3.1)
25. Log s (the spread of log price) per item next to n, so the n needed for +/-10% is known per item; items needing more than the sales they have should print "no model call". (R3.4)

---
# Round 4 — 2026-12-09

Same rules: public pages only, no market API calls (no API responses read), no meso.watch, no Discord, no secrets, no LLM API calls, no model/rule/routine/alert/ledger changes. trend.py was read, not run or edited. Every link below was opened this session; for videos I read the auto-captions and give the timestamp. Videos by Maple Math quote mesos.watch sales as their own data; I did not visit that site. "Analyst calc/inference" = my own arithmetic or reasoning. Reddit's JSON endpoints answered with a redirect (302) and WebFetch could open only some threads, so Reddit evidence is limited to pages I opened.

## R4.0 Closed items
- EV 0 near price 1: CONFIRMED (read-only). trend.py's own comments state the cause: `_ev_num` says "int() turned a 0.9997 EV into 0" and `_net` says the old `rr.store_net` "rounds the gross to an int first, so 1.3 -> 1 and 0.4 -> 0". Arithmetic: net(1) = 1 - floor(0.03) = 1, and EV_now = net x p_clear with p_clear = 1 - exp(-rate x 2d) < 1, so EV at a 1-meso item is always below 1 and int() made it 0. Current code keeps 4 decimals under LOW_PRICE = 10 and for EV below 1 (file edited 2026-12-09 05:56; the Dec 7-8 backups lack `_ev_num`). Not a fee effect (fee is 0 under 34). File: /workspace/maple/flip-scout/trend.py lines 108-147, 391-407.
  - Analyst observation (not a bug claim): EV is per unit but `slot_cost_per_day` (40,000) is subtracted per call regardless of `qty`, so for cheap stackable items "hold" can never beat "sell now". That is probably intended; confirm with the owner of trend.py before relying on a HOLD call for ammo.
- Albion Data Project docs: VERIFIED from the official project pages. API docs live per server (west/east/europe .albion-online-data.com/api-docs; the Swagger page itself rendered only its title for me); item and location ids come from items.json and world.json. https://www.albion-online-data.com/api/  Developer page: data comes from player-run clients; messages are deduplicated over a 5-minute window; for market orders "track the last time an order was seen; after not seeing it for X hours, remove it as probably completed"; confirmed activity schedules (festivities) are available from `/api/v2/stats/festivities`; market-history timestamps are C# ticks. https://www.albion-online-data.com/developer
  - A third-party guide (tested 2026-11-29) lists history `time-scale` 1/6/24 (hourly/6-hourly/daily), warns that a price is only as fresh as the last client that opened that market, and that heavy users get throttled. https://albionfreemarket.com/articles/view/albion-online-api-guide
  - Client README: it reads local network traffic, needs no game modification, and Sandbox says passive analysis is allowed. https://raw.githubusercontent.com/ao-data/albiondata-client/master/README.md
  - Analyst inference: the "stale order = probably completed" rule is the Albion analog of our "listing vanished = sold" assumption, and it is also exactly the censoring problem in R3.3.
- mapleclassic.wiki Debt page: STILL unverified. Tried: plain fetch (522), browser User-Agent (522; `index.php?action=raw` returned a Cloudflare "Just a moment" challenge), MediaWiki `api.php?action=parse` (522), archive.org availability API (no snapshot), archive.ph (no response). Rules are already covered by the ms-classic.com and henesys.gg pages in R3.0.

## R4.1 What the Classic World economy did around its own patches (dated sizes)
- Sprint-and-slide after launch (Maple Math, mesos.watch data, 428 items): typical item +8% from Oct 30 to Nov 4, then back to +3% by about Nov 15; the busiest day was Nov 3 (over 165,000 recorded sales) and Nov 5 had about 67,000. Glove Attack 60% scroll: about 1M Oct 30 -> 2M Nov 4 -> about 1.5M after. Claw Attack 60%: about 180K -> 530K top. Toby stars: about 4.04M (Nov 4) -> 1.94M in one week (-52%). Kumbi -35%, glove crit 60% -50% (800K -> 400K), claw 10% -40%. https://www.youtube.com/watch?v=LyM08m63_GE  [0:00-0:30, 1:30-2:30, 3:03-4:05, 13:47-14:19]
  - Timing against supply shocks: 36,430 accounts banned Nov 2-5 and 14,931 more Nov 5-10; new characters got a 7-day trade lock on Nov 4 (later 3 days). The scroll index fell about 170 -> 147 (-13.5%) within 3 days of the first ban window. https://www.youtube.com/watch?v=_kleYXJmm48  [9:48-10:18]. Analyst inference: a one-off supply or demand shock of a few days produced a 13-50% reversal; the reversal was fastest on the most speculative, easily transferred items (Toby, 60% glove scrolls).
- Items with a hard supply cap kept rising while steady-supply items went flat: wand scroll 60% 150K -> 460K (+207%), polearm scroll 60% 89K -> 233K, scroll crafting catalyst 30K -> 89K, Piece of Ice 20K -> 64K, Mushmom spore 50K -> 219K (+338%, touched 299K on Nov 4). Potions and ore stayed flat (orange potion 135 -> 139, iron ore 319 -> 309 over Oct 30-Nov 15). Basket of potions/ore/scrolls +10% in 16 days; one 60% glove scroll alone moved it to +76%. https://www.youtube.com/watch?v=_kleYXJmm48  [5:08-7:11, 8:15-8:45]; https://www.youtube.com/watch?v=LyM08m63_GE  [4:05-6:07]
  - Analyst inference for the model: split items by supply regime (capped quest supply vs farmable vs shop-fixed) before applying one momentum rule; "reversion" is expected in speculative transferable items, not in capped-supply items.
- New cash-shop cosmetics crash in week 1: Pillow about 200K (Nov 4) -> 49K in 7 days (-75%); Teddy Bear 300K -> 109K; new cosmetics as a group -19% in 7 days, 10 of them lost more than half; older cosmetics rose (White Label Ring roughly doubled to 778K). https://www.youtube.com/watch?v=LyM08m63_GE  [8:40-9:41]
- Patch-cycle playbook from Nov 12-26 (Maple Math, a video made about 9 days before Dec 9): the preview post came 6 days before the Nov 18 update; rumor items peaked on preview day, not update day (Piece of Ice 20K Nov 1 -> 65K Nov 12 -> 50K Nov 18 -> 30K Nov 26); items the update needed rose beforehand (staff scroll 60% 125K -> 250K); crafting catalysts peaked the day before (armor catalyst 40K -> 68K, then 55K 3 days after; scroll catalyst 100K Nov 16-18, 70K by Nov 22); scrolls the new quests handed out lost about two-thirds in a week; update day itself is a slow selling day (about 3,700 elixirs vs almost 10,000 the day before); a crafted glove scroll sold about 450K on day 1 and 280K a few days later. https://www.youtube.com/watch?v=TBYQJ5W2w-8  [5:06-7:08, 19:52-20:53]
  - Analyst calc (Piece of Ice, base 20K): excess over base 45K at peak -> 30K after 6 days -> 10K after 14 days = excess half-life about 6.5 days (about 10 days in the first 6 days).
- Event-end dumps, Windia Dec 1-8: Event Trophy 40K -> 12.3K (-69%), Yellow Starry Bandana 20K -> 5,000 (-75%), Single Earring -74%, Set of Match Cards -72%; the same week Toy Rifle +178%, Ragged Top +131%. https://maplefm.gg/recap/  Thanksgiving events and stamp deals ended Dec 8 at 23:59 UTC (video, 19:52-20:53). Analyst inference: low-value event drops lose 65-75% within the event's last week or two; a weekly "biggest movers" board is dominated by thin items, so use sales counts.
- Dec 9 (v3.0.0) patch contents that can move prices: Throwing Star recharge now about twice the cost (Mokbi 500 -> 1,000, Kumbi 600 -> 1,200, Tobi 700 -> 1,500, Steely 800 -> 1,800); more monsters drop Mokbi/Tobi/Steely; new Lv 45 warrior weapons; training-map changes with faster respawns; guild creation 500,000 mesos, capacity steps 250,000-2,000,000, tags 500,000-2,300,000 per 30 days, emblem 250,000 or 1,000,000; Happyville Dec 9-Jan 5 (first trip 10 Squishy Liquid + 10 Tree Branches + 1,000 mesos); Winter Box Jan 6-19. https://henesys.gg/updatenotes/hearth-and-hollow
  - GMS Hub movers on Dec 9 (day-over-day, live listings; under 10 listings excluded): Steel Slain 650K -55.9%, Sai -46.7%, Nine Dragons -42.9%, Tree Branch 56 -27%; Cromi 1.3M +46.7%. https://gms-hub.com/en/tools/market/today/  Analyst caution: these are listing medians a few hours after maintenance, not completed sales, so treat as unconfirmed; they match the Round 3 expectation that new Lv 45 weapons push the Lv 50 weapon tier down.
  - Analyst inference: the doubled recharge cost raises the carrying cost of stars (a sink on the stars' demand side), which fits the Mokbi -21.8% in the brief and the "supply up and cost up" read in Round 1 §6.
- Nov 18 patch price table (U4N): cash items +47% as a category, scrolls -2%, ammo -6%, with single items between -44% and +50%; the shop permit was cut from 1,500 NX to 100 NX until Dec 9 (more sellers able to list stored loot). https://www.u4n.com/news/maplestory-classic-world-post-patch-market-shifts.html  Analyst inference: the permit discount ends at the Dec 9 maintenance, which removes a source of listing supply.
- Meso faucets and sinks that changed on dated days (Meso Index): Oct 8 Coconut NPC price 145 -> 10; Oct 15 Bandit Steal (mesos and items even on a miss) and DoT double-drop fixes; Oct 22 Debt System (repaid mesos go to nobody); Oct 14-20 index -16.2% (weapons 7.2, NX items 4.4, scrolls/potions 1.8 points). Its stated reason prices rise later: higher monsters drop bigger piles and sinks are small. https://mesoindex.com/learn/guides/meso-inflation
  - Maple Math adds: 3% store fee is the only sink that grows with prices (a 1.85M sale burns about 55K); shop prices never inflate (red potion 50 at launch and now); one level 30-40 character prints about 1.4-2M mesos (analyst-style estimate by the video), quests are about 212K total across 242 quests. https://www.youtube.com/watch?v=_kleYXJmm48  [2:04-4:37]. Analyst inference: this says to expect slow meso-driven price creep with spikes tied to supply caps, not a model-able inflation rate.
  - Reddit OP (Oct 31) asks if Oct 29 cut drop rates because clean Cromi/Slain moved from 1.2-1.4M to 1.8M+ in 5 days while more people farmed them; the OP later edited to say a 30% move in 2 days for Lv 50 weapons is normal. https://www.reddit.com/r/MSClassicWorld/comments/1xkgclp/i_think_nexon_may_have_nerfed_item_drop_rates_in/  Analyst note: that Cromi/Slain +30-50% jump also followed v1.1.0 (Oct 29) HP and drop-table changes (henesys.gg v1-1-0 above), so check patch date against price.

## R4.2 Other MapleStory servers: event-item cycles
- MapleRoyals forum (Jan-Mar 2021): dinner sets sold for 8M the first week of the Christmas event and 3M in January (-62%); white scrolls fall after Easter (treasure maps drop them); APR 16-17M -> 13M after NX bonus events; an increased apple drop would lower apple prices "for the next months". https://royals.ms/forum/threads/can-you-predict-market-prices.183559/  Analyst inference: event-sourced supply decays prices in weeks, while sinks (ULU1 spawn nerf) act over months. Anecdote-grade evidence.
- I could not open the 2015 GMS Reddit thread (WebFetch blocked, JSON endpoint redirected), so its weekend/time-of-day claim is not cited.

## R4.3 OSRS, EVE, WoW Classic, Albion
- OSRS new-item decay, dated (Fractured Archive, launched Oct 20-21, 2026): Rondache 259M (Oct 21 daily average high) -> 32.5M on Oct 26 (-87%); Zorya's tome -72%; Horn of Bran -58%; Ascension crossbows -66%; Obligator (1/15 chance) -35%; the most common unique fell hardest; Rondache volume grew about 5x (958 buys/1,301 sells vs 194/284). Ascension shards peaked at about 1,935 GP on Oct 23 and traded near 800 GP by Oct 26. https://timesaver.gg/blog/osrs-fractured-archive-unique-prices
  - Against the first thin 6-hour prints: Rondache 653M -> about 34M (-94.8%), Zorya's tome -93.4%, the 5-unique index -69% in the first week; Tonalztics of Ralos +202% in the week, peaking Friday, then 10.5% below its 24h average. The write-up says launch prints are thin and "markers" only. https://quantscapers.com/resources/ge-desk-2026-10-25/
  - Later decay of the same item (Gielinor Gains): Rondache 32.7M before Oct 28 -> 11.2M on Dec 9 (-65.7%); first week -46.7%, first month -67.6%. https://www.gielinorgains.com/game-updates/2026-10-28-halloween-event-2026-tfa-tweaks-and-more
  - Analyst calc of half-lives: days 1-6 about 2 days (259M -> 32.5M); launch days 8-15 about 8 days (-46.7% in the week after Oct 28); launch days 16-37 about 32 days; flat by about launch day 37 (10.6M at month, 11.2M on Dec 9). Each stage is about 4x slower than the last. Use this as the shape of a new-item decay, with the caveat that it is one item.
- EVE, CCP injecting items (Arms Race, Dec 2017, Jita weekly averages): Drake 42.9M -> 37M on Dec 13 and back to 41.9M by Dec 19 (recovered in about 6 days); Raven -20M and not recovered; Myrmidon -20% in the week, volume 3x; Megathron -20M in under 24h; Harbinger -10%; Hurricane about -4% then up (heavily used = absorbs supply); Apocalypse -20%+ with orders +900%, still 20M below its Dec 4 average on Dec 30. https://imperium.news/arms-race-event-effect-on-the-market/  Analyst inference: the same injection crashes thin-use items and barely moves items with steady consumption; recovery time depends on consumption, not on size of the shock.
- WoW Classic Season of Discovery: after a harder raid (Sunken Temple) consumable prices doubled and tripled in the first reset week; "trickle down" lifted every tier; the author expected normalisation to a lower but still elevated price as players return to gathering; sell on reset days and Sundays, buy mats on other days. https://thelazygoldmaker.com/consumables-are-selling-like-crazy-alchemy-is-booming-in-sod  A Reddit poster measuring phase-3 prices argued that material prices rose because players stopped farming (incursions paid more per hour), not because of gold inflation, and suggested stable-demand items as the inflation gauge. https://www.reddit.com/r/classicwow/comments/1ccxy4c/p3_inflation_graph_updated/ (only the post body was readable).
- OSRS tracker design reference (not opened as a repo): see Round 2 §R2.1 for GE data cleaning.
- Albion: festivities and "Bandit Event" schedules are published by the data project (R4.0), so event cycles can be read as dates rather than guessed.

## R4.4 What the evidence says, in one place (analyst synthesis)
- The same four-part cycle appears in every game: rumor/hype up before the preview or update, peak at the preview, items the update hands out fall 50-75% in week 1, items it consumes rise before and cool 30-50% within 1-2 weeks after. The size depends on supply regime (capped supply holds, farmable supply decays).
- Decay is front-loaded. Maple new cosmetics -75% in 7 days; OSRS new uniques -87% in 6 days then halving every 8 days then every month; Piece of Ice excess half-life 6.5 days; EVE injected ships recovered in days (heavily used) or stayed down for weeks (thin use).
- Update days are quiet for sales (Nov 18 elixirs -63% vs the prior day); do not read update-day prices as confirmed.
- Where the model said "momentum holds 71% of the time", the evidence agrees for the first leg of a spike (days 0-3) and breaks at supply-cap or preview events, which is when reversion showed up (Nov 4-5, Nov 12-18).

## Proposals for Ryan (Round 4, proposals only, nothing implemented)
26. Patch-calendar features: store each preview date, update date and event-end date (known dates: Nov 12 preview and Nov 18 update per Maple Math; Dec 8 event end per the same video; Dec 9 maintenance, Jan 5 Happyville end and Jan 6-19 Winter Box per henesys.gg). Give the model `days_to_preview`, `days_since_update` and `days_to_event_end`; evidence says prices peak at preview and event items dump in the last week or two. (R4.1)
27. Supply-regime tag per item: capped (quest-only, boss-only), farmable, shop-fixed, event-only. Apply the momentum rule to all, but allow the reversion signal only on farmable or event items; do not expect a reversal on capped-supply items. (R4.1)
28. New-item decay prior: for any item first traded in the last 14 days, forecast the decline with the stage shape above (about -50% to -75% in week 1 for cosmetics and event drops, slowing about 4x per stage) instead of a flat momentum rate, and widen the interval. (R4.1, R4.3)
29. Event-end watchlist: for items whose source event ends in under 10 days (Happyville, Winter Box), mark SELL-side risk and require a lower price; Club FM's Dec 1-8 board shows -67% to -75% on low-value event-type items (that they are Thanksgiving items is my inference). (R4.1)
30. Update-day quiet rule: on maintenance days, require at least 50% of the prior day's sales count before treating a median as confirmed; Nov 18 sold about 37% of the prior day's elixir count. (R4.1)
31. Sink/faucet log: record each dated change in a file (potion drop rate, NPC sell prices, recharge costs, guild fees, shop permit price, debt system) so a price move can be attributed; Meso Index and henesys.gg already list them. (R4.1)
32. Do not trade or backtest on day-of-patch listing medians (GMS Hub style); use completed sales only, and wait for at least 5 sales before calling the post-patch level. (R4.1, R3.4)
33. EV near 1: keep the sub-1 decimal EV fix, and add a test that EV is not floored for prices under 10; also scale `slot_cost_per_day` by `qty` or label EV as per unit so hold/sell comparisons for ammo are meaningful. Needs the owner of trend.py to decide. (R4.0)

---

# Round 5 — 2026-12-09
Study only. Every link below was opened this round (or in an earlier round of this file, where marked "see R#"). Items marked "Analyst inference/calc" are my own reasoning, not source facts. Market data facts only: no buy/sell calls. Price tables on maplestory-classic.com are daily median sale prices from completed sales, updated Dec 9 2026 11:30 UTC.

## R5.0 Not opened (so not cited)
- ClassicCarlos Happyville video (yt-dlp HTTP 429, no transcript); NBER w24306 PDF (fetch failed); the r/woweconomy Small Egg thread (WebFetch returned only the title, so no comment numbers); the r/classicwow thread returned the original post only (see R5.1). Search-snippet figures from those pages are NOT used.

## R5.1 Holiday-event price paths

### Classic World, Happyville inputs (Dec 9, event runs to Jan 5, 2027 per henesys.gg, see R4.1; https://henesys.gg/updatenotes/hearth-and-hollow)
- Tree Branch (daily median sale, mesos): 15 flat Oct 27 - Nov 8 (13 days), then a steady ramp that STARTED about 4 weeks before the Dec 9 event start: 16 (Nov 9), 20 (Nov 16-18), 25 (Nov 21-23), 30 (Nov 26), 35 (Nov 27/29), 40 (Nov 30 - Dec 3), 43 (Dec 5), 45 (Dec 7), 49 (Dec 8), 50 (Dec 9). Sales per day fell while price rose: 335-467/day Oct 30 - Nov 4, 100-150 mid-Nov, 33-83 Dec 4-9 (Dec 9 is a part day). 74% sell-through, 127 sellers with 2,850 listings, median ask 50 = median sale. https://maplestory-classic.com/market/tree-branch
  - Analyst calc: 15 -> 50 = +233% in 31 days = about 4.0%/day compounded; weekly steps +33% (Nov 8-16), +25%, +60% (Nov 23-30), +12% (Dec 3-7), +11% (Dec 7-9). The last two steps (after the Dec 8 notes) are the smallest, i.e. most of the rise was in before the notes came out. Cause is not in the data; I do not claim why it began Nov 9.
  - GMS Hub's Dec 9 mover list showed Tree Branch 56, -27% day-over-day (R4.1), while the sales median that day is 50 and rising from 49: a listing-median read and a completed-sales read disagree in sign on the same day.
- Squishy Liquid: about 10 (the one-meso tick) from Oct 26 through Dec 6, then 12 (Dec 7), 15 (Dec 8), 20 (Dec 9) = +100% in 3 days, with the first step on Dec 7, on or before the Dec 8 notes date used in earlier rounds. Typical asking price 30 vs median sale 18, sell-through 37%. https://maplestory-classic.com/market/squishy-liquid
  - Analyst calc: at a price of 10, one meso is a 10% tick, so a "+6.7% since notes" figure is within a single rounding step (15 -> 16) and carries no information on its own; use daily medians with sale counts.
- Pet Food: no run-up. 33-34 on Dec 1-7 (1 sale/day, 203 sales ever, 10 sellers, 161 listings, sell-through 56%), down from 50 on Oct 24-Nov 1 (-34% by Nov 17); NPC buys at 15. https://maplestory-classic.com/market/pet-food
  - Analyst calc, cost of the three inputs for one 10/10/10 set at the daily medians: Nov 8 about 670 mesos (SL 10, TB 15, PF 42), Dec 6 about 870, Dec 9 about 1,030 (200 + 500 + 330) = +54% vs Nov 8; Tree Branch is 49% of the Dec 9 cost. If any other fee exists I did not see it.
- Three inputs, three paths in the same event: a farm drop with a deep market (Tree Branch, 8,051 sales) ramped early and smoothly; a thin 10-meso item (Squishy Liquid) stepped late and fast; a thin quest-style item (Pet Food) did not move. Analyst inference: the path follows depth and when the requirement became known to each seller, not just "needed by the event".
- Rudolph's Horn and the ornaments: I found no completed-sale page for them (not on the sites opened), so no path is given. Their analogues are in the sections below.

### Past Classic World event cycles in this file (see R4.1)
- Preview-day peak then fall (Piece of Ice 20K -> 65K on Nov 12 -> 50K Nov 18 -> 30K Nov 26); event-end dump on Windia Dec 1-8 (Event Trophy -69%, Yellow Starry Bandana -75%; Toy Rifle +178%, Ragged Top +131% the same week) and the Thanksgiving events/stamp-deal end on Dec 8 23:59 UTC. These are the best in-game evidence for "event items fall at the end"; they are NOT yet evidence about permanent tradable items whose source ends (the Dec 1-8 board items are my inference to be event-type).

### Other MapleStory servers (see R4.2 for dinner sets 8M -> 3M, Christmas, Royals)
- MapleRoyals Jan 10 2022: a player says APR (a cash-scroll currency item) fell because the Christmas event gave free NX from white-present drops and "prices should be normalizing anytime soon"; another poster in the same thread says APR was 12M in 2020 and 9M now, and that the fall is correlated to a quest that made HP washing unnecessary. https://royals.ms/forum/threads/about-gachapon-and-other-things.199756/  Analyst caution: two causes offered in one thread, no dated series; the event cause is a forum opinion.
- I found no dated price series for MapleLegends/Royals Christmas event items beyond R4.2's 8M -> 3M dinner sets.

### OSRS (permanent, tradable holiday items; Christmas 2025 event ran 10 Dec 2025 - 7 Jan 2026 and gave noted partyhat sets, Santa hats and Christmas crackers to accounts with 25+ hours: https://oldschool.runescape.wiki/w/2025_Christmas_event)
- Santa hat, monthly average (low-high) via GE data on Gielinor's Ledger: Jan 2026 18,176 (15,209-20,526) [the month the event ended] -> Feb 19,819 -> Mar 21,508 -> Jul 29,196 (21,150-32,337) -> Oct 26,755 -> Nov 27,380 -> Dec (9 d) 27,124. Spread now 719 gp (2.83%); GE tax 2%. https://ge-linor.com/item/1050/santa-hat
  - Analyst calc: Jan -> Jul +61%; Jan -> Dec +49%. The trough month is the post-event month; the recovery took about 6 months and came after the supply stopped.
- Christmas cracker: Jan 2026 107,635 (low 102,142, high 124,375) -> Feb 103,795 -> Mar 91,714 -> Aug 83,214 -> Oct 81,664 -> Nov 61,467 (low 47,132) -> Dec (9 d) 62,535. https://ge-linor.com/item/962/christmas-cracker
  - Analyst calc: Jan -> Aug -23%, Jan -> Nov -43%. Opposite direction to the Santa hat: the cracker is a consumable/gamble item, so supply is destroyed on use, yet the price fell for 10 months.
- Red partyhat (drops from a cracker): Jan 2026 9,093 (low 5,843) -> Feb 10,671 -> Oct 14,263 (high 22,770) -> Nov 9,394 -> Dec 9,847. Range 5,843-22,770 in 12 months. https://ge-linor.com/item/1038/red-partyhat
  - Analyst calc: Jan low -> Oct high is +290%; the spike was brief (Oct monthly average 14,263, Nov 9,394).
- Takeaway of the three OSRS items (analyst inference, n = 1 year each): permanent tradable holiday items did not collapse to zero after the event; one troughed in the post-event month and recovered +61% in 6 months, one drifted down -43% in 10 months, one was flat with an Oct spike. The sign of the post-event drift depends on the item (accumulating hat vs. destroyed-on-use cracker), so it should not be one rule.

### WoW (Winter Veil)
- r/classicwow OP (Dec 2023): Small Eggs are the Winter Veil item whose price runs up before launch and then falls fast. Only the OP was readable; no numbers or comments are cited. https://www.reddit.com/r/classicwow/comments/18kjgpm
- thelazygoldmaker (opened in an earlier round of this sprint, see R4.3 for the SoD reset-week case): the guidance is to sell on reset days and buy mats on other days; no dated holiday series there.

## R5.2 Backtest hygiene for event and patch windows
- Dummies: FPP3 lists intervention variables for exactly this: a spike variable (1 on one day, 0 elsewhere; one-off outlier), a step variable (0 before, 1 after; level shift), a slope/ change-of-trend variable; holiday dummies for moving events; with k categories use k-1 dummies (the "dummy variable trap"). https://otexts.com/fpp3/useful-predictors.html
- Purging and embargo: remove training samples whose label window overlaps the test window, and add an embargo after the test window to cut leakage from autocorrelation; the walk-forward test must keep a final holdout that no tuning touched. https://eslazarev.github.io/purged-cross-validation/methodology/
- Event-study window design (eventstudy.de): keep the estimation window separate from the event window; leave a gap of 5-30 days so event days do not contaminate the "normal" estimate; avoid overlapping events in the estimation window; if there is a structural break, shorten or roll the window; check robustness with wider/narrower windows. https://eventstudy.de/docs/window-selection
- Where this bites on Classic World (analyst calc on the daily medians from maplestory-classic.com pages, Oct 18 - Dec 9 2026, patch/update dates Oct 22, Oct 29, Nov 4, Nov 18, Nov 24, Dec 9 from the file's earlier rounds): a patch every 6-14 days means an exclusion window covers most of the sample: [update, +3d] covers 43% of the 49 days Oct 22 - Dec 9, [update, +7d] covers 73%, [-3d, +7d] 86%, [update, +14d] 100%.
  - Absolute 7-day log change of the daily median, split by "a patch inside the last 7 days" (n = 31) vs clean (n = 15): Kumbi Throwing Stars median 23% vs 25%, 90th percentile 65% vs 51%. Gloves Attack Scroll: Intermediate (60%) median 24% vs 25%, 90th 65% vs 35%. Source series: https://maplestory-classic.com/market/kumbi-throwing-stars and https://maplestory-classic.com/market/gloves-attack-scroll-intermediate
  - Reading it (analyst inference): typical week-over-week movement is about 25% on both Classic items in all regimes (the server is young and every week is volatile), but the TAIL is heavier right after a patch (90th percentile 65% vs 35-51%). A threshold trained on the 15 clean days (2x median = +56%) was exceeded on 16% (Kumbi) and 13% (Gloves) of patch-window days vs 7% and 0% of clean days. Sample is tiny (15 clean days), so treat the direction, not the numbers, as the finding.
  - Consequence: dropping patch windows would leave about 15 days, which is too few; use flags/dummies and heavy-tail-robust estimators, and report caps per regime (patch-window, event-end, clean) rather than one cap.
- Other items (Kumbi stars) show the type of event that dummies must carry: Nov 4 update (price +25% day-over-day, 590K -> 740K -> 690K -> 550K -> 496K over Nov 3-7), Dec 1-2 spike (1.19M) that reversed to 890K by Dec 3, and Dec 9 -18% (849,999 -> 699,000) on the v3.0.0 recharge doubling day. Single-day spikes of this kind get a spike dummy; they should not set a "normal range" or cap. https://maplestory-classic.com/market/kumbi-throwing-stars
- White Potion (shop-like, 34,345 sales): median 310 for 17 days (Nov 23 - Dec 9) after a 280 -> 300 -> 310 climb over Oct 26 - Nov 23 and an early-October thin-sale range of 210-300 on 4-17 sales/day. Analyst inference: a launch-week series (under 20 sales/day) belongs in a separate burn-in regime, not the training window. https://maplestory-classic.com/market/white-potion
- Regime flags and separate models (proposals below): none of the pages above gave a paper showing separate event models beat dummies for game prices; this is my design suggestion, not evidence.

## R5.3 Fill-price gap: how far fills sit from quoted asks
### Classic World pages (typical asking price vs median completed sale; "sell-through" = share of listed units that sold, as defined on https://maplestory-classic.com/market)
- Squishy Liquid ask 30 vs sale 18 = ask +67%, sell-through 37%. Kumbi Throwing Stars ask 820,000 vs sale 737,500 = ask +11%, sell-through 98%. Gloves Attack Scroll: Intermediate ask 2,176,812 vs 2,099,999 = ask +3.7%, 96%. Tree Branch ask 50 = sale 50, 74%. White Potion ask 310 = sale 310, 99%. Pages as linked in R5.1/R5.2 (tree-branch, kumbi-throwing-stars, gloves-attack-scroll-intermediate, white-potion, squishy-liquid).
  - Analyst calc: sale = 60% of the ask on the weakest-selling item, 90% and 96% on the middle two, 100% on the deep ones. Only the 37% sell-through item shows a large gap; the other four are 0-11% and not ordered by sell-through (Kumbi 98% has +11%), so with n = 5 I cannot say sell-through predicts the gap. The median "ask" is the median over current listings, so stale high asks inflate it; it is not a quote that a buyer faces.
- Pet Food: the mapleclassicprices.com page showed transfer-style outlier prices (88,888,888 and 100,000) next to median sales of 33-39 (https://www.mapleclassicprices.com/ Pet Food page, opened in an earlier round of this sprint). A displayed price outlier is not a fill estimate.

### eBay Best Offer (real "ask vs fill" at scale)
- 88.4M listings in the dataset (Backus, Blake, Larsen, Tadelis, QJE 2020): 21.5% sold; mean sale price / list price 0.832 over sold listings; for bargained sales 0.727 of list; listings that never received an offer sold 7.9% (at 0.996 of list) vs 73.9% for listings that did (at 0.765). One-third of bargaining threads end at the first offer. https://faculty.haas.berkeley.edu/stadelis/qjaa003.pdf
- CompsAPI (blog, one dataset): median accepted Best Offer 14.9% under the ask, 90th percentile 40.8% under. https://compsapi.com/best-offer-gap
  - Analyst calc: sale at 83% of list on average and 73% when bargained, vs the Classic World completed-sale vs ask gap of -3% to -40% above; both fit the picture "a posted price is a ceiling, filled price is a discount, wider where the item is thinner".

### Thin equities (Rule 605 reports, effective vs quoted spread)
- Hambleton (Zenodo, Rule 605): effective spread = 2 x (execution price - NBBO mid) for buys. Effective/quoted ratios: wholesaler about 0.18-0.24, exchanges about 0.78-0.83; in thin stocks the exchange effective spread is 13.67 cents vs 3.55 cents at the wholesaler. https://doi.org/10.5281/zenodo.23073141
  - Analyst calc: with exchange E/Q = 0.777, quoted spread Q = 17.6 cents, half-spread 8.8 cents; a buy on the exchange fills 6.8 cents above the mid, i.e. 2.0 cents (22% of the half-spread) below the ask; the wholesaler fills 1.8 cents above the mid, 7.0 cents (80%) below the ask. The fill is below the ask by 0.2-0.8 of the half-spread depending on who fills.
- Fialkowski and Petersen (JFE 1994): effective spread averages about half the posted spread for most orders; when the posted spread widens, only 10-22% of the widening shows up in the effective spread. https://www.kellogg.northwestern.edu/academics-research/research/detail/1994/posted-versus-effective-spreads-good-prices-or-bad-quotes/
  - Analyst calc: if a buy fills at half the posted spread above the mid, it is 25% of the posted spread below the ask (0.5 x half-spread).

### Crypto and OSRS
- Kaiko (Korean exchanges, Dec 2025): effective spread = 2 x size x (trade price - mid at arrival) / mid; slippage = percentage difference between the mid (or best bid/ask) and the simulated price needed to fill the order size by walking the current order book. It gives definitions and exchange comparisons but I found no single "typical fill below ask" figure to quote. https://resources.kaiko.com/hubfs/Research/The%20State%20of%20Liquidity%20on%20Korean%20Crypto%20Markets.pdf
- OSRS instant-buy vs instant-sell (the two sides of a flip, both completed prices): Santa hat spread 2.83% (719 gp), Christmas cracker 0.77% (537 gp), Red partyhat 3.99% (399 gp), before the 2% tax; the cracker's margin after tax is -1.24% ROI, the hat's +1.92%. https://ge-linor.com/item/962/christmas-cracker , https://ge-linor.com/item/1038/red-partyhat , https://ge-linor.com/item/1050/santa-hat  (the Red partyhat page showed 1 price point and no 30-day volume, so it is a thin-data example).

### One-line synthesis (analyst)
- Quoted ask overstates the completed-sale price by 0-11% on four Classic items (74-99% sell-through) and by 67% on the one with 37% sell-through; eBay Best Offer sales close 15-27% under list on average (median 14.9% under ask in one dataset, 27% under on bargained sales in the other); equities fill 22-80% of a half-spread under the ask depending on venue. The model's input should be completed sale prices with their sell-through, not the lowest displayed ask.

## Proposals for Ryan (Round 5, proposals only, nothing implemented)
34. Event-input path tag: record, per event, the first date an input's daily median left its 10-day range (Tree Branch Nov 9) and the date the requirement was announced (Dec 8 notes). The early start means a model that conditions on "notes day" would be 4 weeks late for the deep item and on time for the thin one. (R5.1)
35. Tick-size guard: for items priced under 20 mesos, report change as ticks (1 meso = 10% at 10) and require a 3-day median of sales before any "+x% since" is shown; a +6.7% line on Squishy Liquid is inside one tick. (R5.1)
36. Per-regime caps/thresholds: store separate quantiles for patch-window (update to +7d), event-end (last 10 days of an event to +7d) and clean days; use heavy-tailed quantiles (90th percentile of absolute 7-day change) rather than a single SLOPE/UPLIFT cap. (R5.2)
37. Regime flag plus spike dummy, not exclusion: on Classic World, a +7d exclusion removes 73% of days (R5.2), so keep every day and add `in_patch_window`, `in_event_end_window`, `launch_burn_in` (under 20 sales/day) and a one-day spike flag. Requires the owner of trend.py to decide; do not train on a window with no flags. (R5.2)
38. Holdout by regime: keep the Dec 9 patch window and the Happyville end window (Dec 29 - Jan 12) out of tuning; evaluate there once, report CUT/SELL hit rates separately, and compare to the clean-day numbers (SELL 0.90 n=90, CUT 0.515 n=33). (R5.2)
39. Post-event drift is per item, not global: log events that end for item classes (accumulating cosmetic vs consumed item) and wait for at least 2 event cycles before using a post-event prior. OSRS shows both signs (+61% in 6 months for Santa hat, -43% in 10 months for crackers). (R5.1)
40. Ask-to-fill discount feature: the quote the model sees should be the 3-day median of completed sales and its sell-through; if an ask is used, consider a discount, but the five Classic pages show only 0%, 0%, +4%, +11% (74-99% sell-through) and +67% (37%), too few to fit a rule. Calibrate it on the ledger's own buy fills vs displayed asks at decision time before relying on it. (R5.3)
41. Disagreement flag: when a listing-based mover (GMS Hub) and completed-sale median disagree in sign (Tree Branch Dec 9: -27% vs +2%), mark the item "unconfirmed" rather than choosing one. (R5.1)
