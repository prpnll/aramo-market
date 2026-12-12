# Alert scout: alerts added and removed automatically (Dec 12, 2026)

Ryan, Dec 12: "Good flips as well, which means the market needs to be analyzed regularly to find profitable flips, based on all
factors, and automatically added, removed, etc."

## What runs
- `alert_scout.py`, every 30 min (aramo-scout.timer). Live only when `ops/state/scout_mode` is "live"; else it writes what it would do.
- Flips (`flip_scout.py`): every scroll, throwing star and piece of real gear (ids in `equip_rolls`), and NX that can be resold (below).
  One market = one item with the same stats and slots. Over the last 2 days it needs 12+ sales, 5+ shops, 4+ sales a day, a limit from
  the guard's own `decide`, 2+ copies sold at or under that limit after being listed 5+ min, and 25k+ / 5%+ profit after the fee
  when resold at the low (p25) price.
- Plays: RECOMMEND plays the guard would price right now, after two rebuilds of the plays feed in a row.

## NX (Ryan, Dec 12: fine, but never an item that trades only once)
- `nx_resell.json` is an allow list by crate, from Nexon's cash shop notices: Founder's, Halloween, Black Friday and regular Mystery
  Fashion Crates, whose notices say unwanted items "can be traded to other players" until worn. 280 such items are on the market.
- The sentence does not say how often. The ledger does: Ryan bought and resold Man's Shirts x2, Ice Cold Red x2 and Fluffy Cat Hood,
  from three crates. No purchase-then-resale proof exists for the Founder's, Halloween, Oct 28 and Dec 2 crates themselves.
- Out: Aurora crate items (the notice lacks the sentence), pet gear, 10-day covers, coupons, permits, scroll resets, sealed crates, and
  any name not on the list, so a new crate stays out until its list is added.
- CONFLICT on record: meowdb's badge says "Tradeable once" on the crate clothes checked in November too (Angel Halo, Bunny Slippers,
  Penguin Slippers, Blue Pajama Hat, Dark Suit, Man's Shirts). It omits the sentence "One bought from another player cannot be resold"
  that it writes on hair coupons, SP resets, sealed crates and the Dark Rider cover. Man's Shirts carries the badge and Ryan resold two
  bought copies, so the badge alone is not proof; the sentence is the signal to use. Players on Reddit (Oct 2026) also say crate
  clothes resell until worn. Source: handoff/maple/knowledge/market-mechanics/trading-restrictions.md.
- meowdb requires permission for tools (contact@meowdb.com); request drafted Dec 12, not sent.
- Extra bar (`nx_ok`): last 24 h at or above the day before, and 10%+ profit. Without it: net loss or about zero in 4 of 4 periods
  (Nov 5 to Dec 7). With it: Nov 5-13 +27% and Nov 13-21 +28% (used to choose); Nov 21-29 +169%, Nov 29-Dec 7 -11% (check). These are
  returns at the low resale price on only ~14 trades in all, so the edge is UNPROVEN.

## Adding
- A flip must qualify on every scan for 90 min. At most 4 adds a run, 25 scout flips, 90 alerts in total, 3M per buy.
- Skipped: copies an alert already catches, Steel Slain and Black Sacks (Ryan's earlier calls).
- New alerts are switched off at once (deleted if that fails). switch.py turns them on only while Ryan's button is ON.
- The guard re-prices scout flips every 5 min, up as well as down. A limit changed by hand is never exceeded.

## Removing
- Only alerts labelled `auto`, after 3 days without qualifying. Never one whose limit was changed by hand, never Ryan's older ones.
  Time with stale data doesn't count. The label stays with a `removed` date, so it can be made again.
- Labels, the guard and the scout share a lock (`state/alerts.lock`). Every add and removal goes to the change log with its reason.

## Evidence (pre-patch sales; buys need the item listed 5+ min; at most 2 per market per day)
- Settings picked on Dec 1 to Dec 4 12:00. Checked once on Dec 4 12:00 to Dec 7 12:00: 10.7 buys a day over 15 items; 62% profitable
  reselling at the p25 price of the next 2 days, 91% at the median; net 148k to 304k a day; 6% to 12.5% return.
- Limits of this test: it assumes Ryan gets every reachable deal, it is 3 days, and it is from before the patch.
- Dec 12 11:35 UTC: 0 of 201 busy markets qualify. 92 had a sale under the limit, but only 1 had 2 that stayed up 5+ min. A missing
  time_to_sell mostly means bought before the scanner saw it (scrolls: 90% of bargains vs 57% of normal sales), so it counts as unreachable.

## Data fixes found on the way
- Since the patch, crit_rate / crit_damage is missing from over half of glove and claw sale records. `sale_stats.py` drops those
  records from the plays and the scout.
- Plays on another stat now compare copies with one crit roll (`pins`), and their alerts require it. Before, 1-crit Work Gloves (2.7k)
  were priced with 2-crit results.
- Post-patch sales start Dec 11 10:21 UTC, not at the patch. `DATA_TS` is now the start for guard rates, its 3-day caution and the plays.

## Undo
`echo watch > /workspace/maple/ops/state/scout_mode` stops adds and removals. Backups: /root/opsbak/pre-scout.tgz.
