# WINDIA market collector (mesos.watch)

Shared SQLite db: `/workspace/maple/data/market.db` (WAL mode, `busy_timeout` 30 s — safe for many concurrent readers, one writer = the daemon).
Team path: `/workspace/maple/market.db` is a symlink to `data/market.db` (this SQLite 3.46 follows the real file for `-wal`/`-shm`, so readers can open either path). View `api_usage` summarises daily quota / api_calls counters.
World is hard-wired to **windia**: every market call sends `world=windia` and any response whose `world` is not `windia` is refused.
The collector **never calls `/v1/alerts*`** (endpoint allow-list in `mwlib.py`; Alert Manager owns alerts).
Token: loaded by `/workspace/maple/alerts/token_loader.py` (env `MESOS_WATCH_TOKEN` first, else the 0600 file `/workspace/maple/private/mesos_watch_token.txt`). `start.sh`, `supervisor.sh` and `mwlib` all use it, so a dropped session env cannot stop a restart. Never logged or printed. `watchdog.sh` + `watchdog_loop.sh` check hourly and rerun `start.sh` if the process or heartbeat is dead (cron is not installed on this box).

## Files
| file | what |
|---|---|
| `mwlib.py` | schema, API client (per-minute limiter, 429/Retry-After, quota bookkeeping), upserts |
| `daemon.py` | the collector loop |
| `mwctl.py` | CLI: status, on-demand pulls, watchlist, read-only SQL, config |
| `start.sh` / `stop.sh` / `supervisor.sh` | supervised start (restart w/ backoff), stop |
| `logs/collector.log`, `logs/supervisor.log`, `logs/daemon.stdout.log` | logs |
| `run/*.pid`, `run/daemon.lock` | pids + single-instance lock |
| `tests/mock_server.py` | offline mock API for testing (`MW_BASE_URL`, `MW_DB` env overrides) |

## Start / restart / stop
```bash
# from a shell where MESOS_WATCH_TOKEN is set (the daemon inherits it; nothing is written to disk)
/workspace/maple/collector/start.sh      # idempotent: says "already running" if up
/workspace/maple/collector/stop.sh       # graceful SIGTERM
python3 /workspace/maple/collector/mwctl.py status
```
* Crash → `supervisor.sh` restarts it (5 s backoff doubling to 300 s).
* Exit 3 = token missing (flag `no_token` set, no restart). Exit 4 = another instance holds the lock.
* **Box reboot / box replacement:** no cron/systemd autostart exists here, and the env var must be present in the starting shell, so after a reboot just run `start.sh` again. All state (feed cursor `collector_status.latest_seq`, backfill cursors, quota counters) is in the db, so it resumes where it left off (a feed gap during downtime is caught up by paging back, within the page cap).

## Cadence & budget (config table, change with `mwctl.py config <key> <value>`)
Daily market-call **limit is read from `X-RateLimit-Daily-Limit`** on every market call (not hardcoded). Tycoon base is 5,000; add-on packs add to that. `/v1/credits` reports alert *credits*, not the API daily limit. **Verified 2026-11-26 22:59:17 CET:** header limit **18,000**, remaining **10,630**. Ryan had reported 15,000; the server showed 18,000. `daily_limit_fallback` is 18,000 (headers still win).
* Feed `/v1/listings?since=<latest_seq>&limit=150` every `feed_interval_s`=120 s when volume justifies near-full coverage (~3,840 calls/day at ~400 listings/min). The Chief's 5-min cadence (`feed_interval_max_s`=300) is the floor when the feed is quiet. Maintenance also uses 5 min. Per-poll page cap is paced against `feed_daily_cap` (default **8,640**, scaled 3,840 × 18,000/8,000; the extra is catch-up headroom), with a burst up to `feed_max_pages_per_poll`=**27** if behind. If a poll hits its page cap, `feed_gap` is set and `latest_seq` is **not** advanced; the next polls keep the old `since` cursor and may burst up to `feed_catchup_max_pages` (under the daily feed cap) until the window is complete, then `latest_seq` is advanced to the newest seq already observed and the flag is cleared. The main loop also polls the feed on schedule (and immediately when a catch-up window is open) even if on-demand sales requests are queued, so a long Historian/Flip Scout batch cannot starve the listings feed. Windows already skipped before this fix are recorded in `feed_skips` and recovered the same way.
* `/v1/prices` for the active watchlist every 900 s, 60 ids/call, both `days=30` and `days=7`. 1 h during maintenance.
* Reserve: `reserve_calls`=**1500**, held for on-demand work. Hitting the reserve must **not** stop the newest-listings feed. Below the reserve the feed drops to a minimal cadence (`feed_min_interval_s`=600, `feed_min_pages`=1–2). Prices, backfill and recurring pause at the reserve. A **hard stop** at `feed_hard_stop_calls`=**50** pauses the feed and on-demand work so we do not hit 0. On-demand may use the reserve down to that hard stop.
* Backfill (90-day sales + current item listings for the profit watchlist) uses the leftover: `limit − feed_cap − prices_day − reserve` (`backfill_daily_cap`=0 means "use leftover"). Feed-history paging is paused while that work is outstanding.
* Own per-minute cap `minute_cap`=45 (server: 60/token, possibly shared with other bots); honors `X-RateLimit-Reset` and `Retry-After` on 429.
* Quota day = UTC date (resets 00:00 UTC = 01:00 Berlin in winter, 02:00 in summer). Truth = the daily rate-limit headers, stored in `quota_daily` / view `api_usage`.
* Watchlist: profit-focused (`mwctl.py watch list`), seeded from the mesos.watch category tree (`v3/categories.js`) plus an NX ID-range heuristic (the site's JOBS table is not published) and listing median/activity. Scrolls, NX, equipment, throwing stars, and other high-value tradables; ores, potions, and low-value ETC are skipped. `maple_cats.py` holds the rules.

## On-demand pulls (queued; the daemon executes them before anything else)
```bash
C=/workspace/maple/collector/mwctl.py
python3 $C pull sales 1082002 --days 90 --max-pages 20 --by flip_scout --wait
python3 $C pull listings 1082002 --max-pages 3 --wait         # competing listings, cheapest first
python3 $C pull prices 1082002,2040001 --days 7 --wait
python3 $C pull smegas --q 'wts item:"work gloves"' --wait
python3 $C pull credits --wait                                # uncapped endpoint
python3 $C request <id>                                       # result JSON
python3 $C watch add 2040001 --source ledger --priority 80 --notes "Ryan inventory"
python3 $C watch list | remove <id>
```
Other bots may also `INSERT INTO requests(kind,item_id,params,requested_by,priority,created_at)` directly (kinds: sales|listings|prices|smegas|credits; params JSON: days, max_pages, ids, q).
HTTP 500/502/503 and network timeouts are retried 3 times over ~3 minutes; if they still fail, the request is requeued (`available_at`) rather than marked error. A sales pull that hits `max_pages` with `more=true` while still inside its day window continues toward the floor (up to `sales_page_safety`). Watchlist rows with `source='historian'` get a cheap current-listings pull once per UTC quota day (~2–6 calls for the Black Friday crate and Tania Cloak).

## Schema (key tables)
* `items(item_id, name, first_seen, last_seen, feed_listing_count)`
* `watchlist(item_id, name, source[auto_feed_top|manual|ledger|flip_scout|historian], priority, active, added_at, added_by, notes)`
  Auto-seeded with the top 60 items by distinct feed listings once ≥1,500 feed listings exist and the watchlist is empty (`meta.watchlist_seeded`).
* `listings` — one row per distinct listing, natural key UNIQUE(world, shop_id, item_id, variant, unit_price, per_bundle, listed_at). Columns: seq, name, variant (=sha1(stats) prefix, '' when no stats), stats JSON, slots (= `stats.slots`, remaining upgrade slots), unit_price, price (bundle), per_bundle, bundles, quantity (=per_bundle×bundles), channel, room, owner (seller), title (shop), x, y, area, listed_at/seen_at (API), first_seen/last_seen (our observation), source (feed|feed_history|item_listings).
* `item_listing_pulls` — when an item's full listing set was read (so "active at time T" can be reconstructed with `last_seen`).
* `sales` — UNIQUE(world, item_id, sold_at, shop_id, unit_price, quantity, variant); `quantity` maps API 0/empty to 1 for compatibility; `quantity_raw` is the raw API quantity (nullable). time_to_sell, channel, room, owner, title, stats, slots. `quantity_raw` is filled going forward and backfilled only from locally stored API payloads (no re-pull).
* `price_summaries` (UNIQUE item/days/generated_at) + view `latest_prices`.
* `smegas` (API id PK).
* `api_calls` — every call: ts, quota_day, endpoint, params (no token), purpose (feed|prices|backfill:*|ondemand:*|startup), status, market(counted), minute/daily remaining, retry_after, error, rows.
* `quota_daily` — per UTC day: daily_limit, server_remaining (+at), our calls by purpose, 429 count, reset_at.
* `collector_status` (single row): pid, state, heartbeat_at, last_feed_poll_at, latest_seq, last_prices_at, feed_interval_s.
* `flags` / `flag_events`: stale_feed, maintenance, feed_gap, api_errors, auth, quota_low, quota_exhausted, no_token.
* `backfill_progress(job[sales|feed_history], item_id, days, cursor, pages, rows, status, oldest_ts, newest_ts)` — resumable cursors.
* `requests` — on-demand queue + results. `config`, `meta`.

## Query examples
```bash
python3 $C sql "SELECT * FROM latest_prices WHERE days=30 ORDER BY sales DESC LIMIT 20"
python3 $C sql "SELECT item_id, COUNT(*), MIN(sold_at), MAX(sold_at) FROM sales GROUP BY item_id"
python3 $C sql "SELECT unit_price, channel, room, owner, slots, stats FROM listings WHERE item_id=1082002 AND last_seen > strftime('%s','now')-3600 ORDER BY unit_price LIMIT 10"
python3 $C sql "SELECT * FROM flags WHERE active=1"
```
From Python: `sqlite3.connect('file:/workspace/maple/data/market.db?mode=ro', uri=True, timeout=30)`. Times are unix seconds (UTC); convert to Europe/Berlin for reports.

## Recurring refresh jobs (in-daemon, `recurring.py`)
* Every `recurring_interval_s`=3600 s: (1) **Aramo store** = current listings (<=3 pages) + incremental sales for each item in ledger.csv `LISTED` rows and the newest `Still listed:` line of briefs/away-log.md; incremental sales only for ledger `SOLD` rows from the last `recurring_sold_keep_days`=1 day (that is where per-item sold times come from); (2) **alert items** = incremental sales for every `kind:item` alert in alerts/labels.json (read-only; collector never calls /v1/alerts).
* Incremental sales: newest-first pages with `days=ceil(gap/1d)`, stop at the first page that reaches a sale already stored (120 s overlap), max `recurring_sales_max_pages`=8 per item per pass.
* Cap `recurring_daily_cap`=**3375** calls/day (1,500 × 18,000/8,000) for both groups; if the estimate doesn't fit, busiest then lowest-`max_price` alert items get `status='dropped'` in table `recurring_jobs` (with `drop_reason`) and the plan is stored in `meta.recurring_plan`. Aramo items are never dropped. While the day's budget can't carry the feed (`tight_budget`), the alert group runs every `recurring_tight_interval_s`=10800 s instead of hourly. 1,500-call reserve respected (recurring pauses at the reserve; the newest feed does not); 429 → pause until Retry-After.
* On-demand requests that hit 429 are re-queued after Retry-After (+2 s) without using the 500-retry budget.
* Views: `seller_sales` (sales by owner/shop; sold time = API `sold_at`, i.e. when mesos.watch saw the item gone), `shop_state` (listings by shop with API seen_at and our last_seen). The /v1 API has **no per-store endpoint and no sold/status flag on listings**; the site's per-item SOLD flags come from its own web feed, which the collector does not use.

## Sales tape (in-daemon, `recurring.py` groups `watchlist` and `tape`)
Why: until 27 Nov 2026 only alert items and Aramo had *scheduled* sales pulls; the rest of the watchlist only got one-off Historian waves, so the market-wide tape went stale (last full pull 26 Nov 23:30-23:45 CET) while prices (typ7) stayed fresh. Fixed 27 Nov 2026 (~09:30 CET).
* **`watchlist`** group = every active `watchlist` item not already covered by an alert/Aramo job (those are pulled by their own group every pass). **`tape`** group = other items that already have stored sales in the last `tape_max_age_days`=7 days (non-watchlist tape; best effort).
* Cadence per item (`recurring_jobs.interval_s`): watchlist items with >= `wl_hot_rate_per_day`=24 sales/day run **hourly**; thinner watchlist items every `wl_thin_interval_s`=7200 s (kept under the 3 h `stale_sales` limit); `tape` items every `tape_interval_s`=14400 s, thin ones (<`tape_thin_rate_per_day`=4/day) every `tape_thin_interval_s`=43200 s. A job only runs when due; the group is skipped while `tight_budget`.
* Pulls are incremental per item: `days` = gap since the last stored sale, newest-first pages, stop at the first page that reaches a stored sale (120 s overlap). Normal cap `watchlist_sales_max_pages`=8; if an item is >3 h behind or empty the pass uses `watchlist_catchup_max_pages`=40 (first look at an unstored item is `watchlist_first_look_days`=2 d). No full re-walks.
* Budget: own cap `watchlist_sales_daily_cap`=**4400** calls/day (estimate in `meta.recurring_plan.tape_est_calls_day`, ~3,950 at 140 watchlist + 260 tape items); it is **not** part of `recurring_daily_cap` (left at 3375). Highest-estimate tape items are dropped first if the estimate exceeds the cap (`recurring_jobs.status='dropped'`, with reason). Typical day on 18,000: feed ~4,000 + prices ~580 + Aramo/alert ~1,800 + historian snaps <=1,600 + tape <=4,400 = ~12,400, leaving ~5,600 for on-demand and the 1,500 reserve. Tape jobs stop at the 1,500 reserve like all recurring work. `Daemon.between_jobs()` polls the feed and runs queued on-demand requests between jobs so a long pass never starves them.
* Freshness: `mwctl.py status` prints a "Sales tape:" line (oldest watchlist sales-pull age, items over the limit/never pulled, 24h coverage, median newest-sale age, other stored items pulled <6h). `mwlib.tape_freshness()` computes it from `api_calls` (last successful `/v1/items/<id>/sales` per item). The watchdog sets flag `stale_sales` when any active watchlist item's last sales pull is older than `stale_sales_s`=10800 s (3 h), and clears it when fresh; it never restarts for this.
* Bug fixed at the same time: `migrate()` re-applied every `DEFAULTS` value on each `init_db` (the 26 Nov 22:50 retune stamp mismatch), silently resetting `mwctl config` changes. It now runs the first retune block only when the stamp is empty.

## Historian listing-snapshot trial (in-daemon, `historian_snap.py`)
* 14-day trial, auto-expires at **01:00 CET on 11 Dec 2026** (`config.historian_snap_until` / `historian_snap_until_ts`=1796947200). When that time passes, the daemon sets flag `historian_snap_expired` and logs it; no further hourly passes run.
* Every `historian_snap_interval_s`=3600 s: current listings (max `historian_snap_max_pages`=**4** pages per item) for the **top 20 scrolls** and **top 20 NX** items, ranked by the latest 7-day `price_summaries.sales`. Re-ranks once per Europe/Berlin calendar day; membership changes (added / removed / rank_change) are written to `historian_listing_rank_log` and the collector log.
* This is a **separate Historian job group** with its own daily cap `historian_snap_daily_cap`=**1600** (purpose prefix `historian_snap:`). It is **not** part of the Aramo/alert `recurring_daily_cap`. Flip Scout / on-demand requests still run first in the loop. The cap is also reserved out of leftover so backfill does not spend it.
* Flips have priority. When API remaining is below `historian_snap_thin_remaining`=**3000**, the pass thins to the top `historian_snap_thin_n`=**10** of each group. Below `historian_snap_skip_remaining`=**1500**, the pass is skipped entirely.
* Storage (so time-to-sell can be derived): `historian_listing_passes` (one row per pass), `historian_listing_snapshots` (each listing as seen on that pass, with `pass_seen_at` and `api_seen_at`), `historian_listing_presence` (`first_seen_at`, `last_seen_at`, `disappeared_at` when a later pass of the same item no longer has that listing). View `historian_time_to_sell` exposes `time_to_sell_listed` (`disappeared_at - listed_at`) and `time_to_sell_observed` (`disappeared_at - first_seen_at`). The live `listings` table still upserts in place (`last_seen` only) and is not used as the snapshot history.
* The one-off queued listings pull (requests 641–680) is imported as `pass_no=0`, `source='queued_oneoff'`, once those requests finish. Hourly daemon passes start at `pass_no=1`, `source='hourly'`.

## Lean night mode
When `meta.lean_until_ts` is in the future, the daemon uses `lean_reserve_calls` (150), a 5-min feed with a 3-page cap and no catch-up, 7-day prices for watchlist scrolls+NX every 45 min, and pauses Aramo/alert recurring jobs. At that timestamp it automatically restores the normal reserve and cadence. Lean was ended early at 23:00 CET on 2026-11-26 after the daily limit header confirmed 18,000 (cleared `lean_until_ts`). Progression Advisor sales requests 471–484 stay **cancelled** (`cancelled by Progression Advisor: crafting paused`) and are marked `meta.do_not_restore_requests` so they are not re-queued.

## Watchdog
`watchdog.sh` + `watchdog_loop.sh` check every 5 minutes. A dead process or a heartbeat older than 10 minutes triggers a restart (via `token_loader`). A *live* process whose newest feed has not been polled for more than 30 minutes is unhealthy: the `stale_feed` flag is set and is always shown by `mwctl.py status`. The watchdog does **not** restart while the feed is quota-paused at the 50-call hard stop.
Also sets/clears `stale_sales` (any active watchlist item with no successful sales pull for >3 h); shown by `mwctl.py status`, never restarts.

## 15-minute shop health check + 15-minute Aramo shop pass (added 2026-11-28 04:30 CET)
**Why:** overnight the shop was only re-scanned hourly (60-75 min apart, because the hourly recurring pass waits 3600 s *after* finishing, and a long tape pass delays it), the shop item set came only from ledger `LISTED` rows (Cape DEX Scroll sat unpolled ~3 h on Nov 27), and sales then lag 25-65 min on mesos.watch. No token expiry, no 401/403, no daemon crash in Nov 26-28 (see postmortem notes in the Collector report).
**Shop pass** (`recurring.run_shop_pass`, called from `daemon.maybe_shop_pass`, also from `between_jobs` so long passes cannot delay it): every `shop_interval_s` (900) pulls current listings + incremental sales for each item in Ryan's current shop = ledger LISTED rows ∪ feed-derived current Aramo shop (newest Aramo `shop_id` in the last 36 h minus items whose stored sales cover the listings). Purposes `shop:listings` / `shop:sales`. Zero calls outside the collector. Budget offsets: the hourly pass skips `aramo_listed` when the shop pass ran <10 min ago, and while Alert Manager's `global_hold` (schedules.json) is set, `alert_item` sales polls run every `recurring_alert_paused_interval_s` (21600) instead of hourly (reverts automatically when the hold is cleared). Config: `shop_pass_enabled` (1/0), `shop_interval_s`, `shop_fresh_max_s` (1800), `recurring_alert_paused_interval_s`. meta: `shop_pass_last`, `shop_pass_last_result`.
**Health check** (`healthcheck.py`, looped by `healthcheck_loop.sh` every 900 s; pid `run/healthcheck.pid`, started detached by `start.sh`, and kept alive by `watchdog.sh`; the loop also restarts `watchdog_loop.sh`): token (last real api_calls statuses, auth_error/flags, token source, daemon-vs-file token drift - no API call), daemon (pids, heartbeat <10 min, feed polled <15 min and `latest_seq` advanced), shop (every shop item had a listings pull <30 min), sale logger (+ `ledger_watch.py`). Auto-fix + re-check; log `logs/healthcheck.log`; a fix failing twice in a row writes `logs/healthcheck-ALERT.log`. Verify: `tail logs/healthcheck.log`, `ls -l run/healthcheck.pid`, `ps -p $(cat run/healthcheck.pid)`.

**Alert runner loop** (Market Operator, 2026-12-01): `alerts/runner_loop.sh` runs `alerts/schedule_runner.py` every 5 min aligned to :00/:05 (flock, no overlap; log `alerts/logs/runner_loop.log`, rotated at 2 MB). Started detached by `start.sh` and restarted by `watchdog.sh` if `alerts/run/runner_loop.pid` is dead. While alerts are on, the runner queues alert-item sales pulls through this daemon's request queue (`mwctl.py pull sales`, priority 15, `--by market_operator:*`): every alert item on `--resume`, then items whose last sales pull is >= 28 min old (~30-min cadence). It refuses to queue when remaining minus the estimate would drop below the reserve + 100.

**Immediate stale notice** (2026-12-01): when the runner's recompute of `alerts/stale_alert_items.json` starts a new stale episode, `alerts/alert_freshness.py` POSTs `{"event":"stale_alert_data","since":...,"items":[...]}` to the Market Operator's webhook routine (10 s timeout; `notified=true` only on HTTP 2xx, under the stale-file lock). The bearer secret comes only from the env var `ROUTINE_WEBHOOK_SECRET_F502981E9C4E`, which exists only in agent Shell sessions; `watchdog_loop.sh` and `alerts/runner_loop.sh` carry it in memory because they were started from an agent shell (restarts by `watchdog.sh` inherit it). **After a box reset or a restart from a shell without it, the immediate notice falls back to the hourly `stale_notify_check.py` until both loops are restarted from an agent shell** (the runner logs one line per episode: "stale webhook: secret not in env; hourly fallback"). Note: `healthcheck_loop.sh` was not restarted, so if it ever has to restart `watchdog_loop.sh`, that copy will not carry the secret.

## One row per real listing / sale (2026-12-03 21:45 CET)
**Bug:** `listings` was UNIQUE on (world, shop, item, variant, unit_price, per_bundle, listed_at) and `sales` on (world, item, sold_at, shop, unit_price, quantity, variant), so identical items in one shop collapsed to one row (Love: 3 Fairy Wands and 10 Sai stored once each; 4 Sai sold at 21:10, 1 sale row, so the confirmed-sales logger booked 1 of 4).
**API ids:** the feed (`/v1/listings`) gives every listing its own `seq` (unique, even for identical items); the item listings endpoint (`/v1/items/<id>/listings`) and the sales endpoint (`/v1/items/<id>/sales`) have no id. `listings` is now unique on `(world, seq) WHERE seq IS NOT NULL` (`ux_listings_world_seq`); the old natural-key constraint is gone (non-unique `ix_listings_natkey` stays for lookups). Seq-less rows (item listings) match the n-th stored row with the same natural key by rank within the fetch, else insert a new seq-less row; a seq row first claims an older seq-less row with the same natural key. `sales` has `dup_idx` (rank among identical rows in the newest-first response; old rows 0), unique on the old key + `dup_idx`. Rank counters (`mwlib.batch_for/batch_save`) carry across the pages of one pull. Fallback only: if the API ever returns a group split in a way we cannot rank, we undercount (as before), never double count.
**Migration:** `migrate_listing_id.py` (one transaction, ids kept, views `shop_state`/`seller_sales` recreated; ~40 s) plus `backfill_listing_id_20261203.py` (re-applied the stored payloads for Love and seeded the 3 split Sai sales as already logged in `discord/state/scan_sales.json` and `flip-scout/state/confirmed_sales_done.json`). Pre-migration backup: `data/market.db.backup-20261203-2137-preid`. `mwlib.upsert_*` fall back to the old behaviour on an unmigrated DB.
**Logger chain:** `discord/scan_sales.py` reads `sales`, keyed by `sales.id`, and hands unmatched rows to `log_confirmed_sales.py` via `confirmed_sales.jsonl` (`listing_id` = `sales.id`). Each split sale now has its own id, so each is counted once; no logger code change was needed.
