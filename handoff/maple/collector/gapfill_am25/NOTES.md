# AM-25 sales-gap backfill (Dec 5 2026)
- gapfill.py: governor; enqueues `mwctl.py pull sales <id> --days 7 --max-pages N(etc 2, rest 1) --priority 8 --by market_operator:am25-gap` in batches of 10. No API calls of its own.
- Gate: before the 01:00 reset (quota day 2026-12-05): remaining - 3000 - hours_left*other_rate - 2*slice >= 0 (rechecked every 5 min, pauses/resumes by itself). After the reset: pace rule used <= 15000*elapsed + 2500.
- State: state.json (attempted ids), log: gapfill.log. Run: `setsid nohup python3 gapfill.py &` (idempotent, skips attempted ids). Kill: pkill -f gapfill.py
- Config changed (revert values): tape_interval_s 14400->86400, tape_thin_interval_s 43200->86400, recurring_interval_s 3600->10800.
- Ongoing cadence = daemon sales-tape group (recurring.py): items with a stored sale in last 7 d get incremental sales (stop at first stored sale), once per 24 h; cap watchlist_sales_daily_cap 4400/day.
## 10:5x update (Chief: tiers)
- recurring_interval_s restored to 3600 (it is also the recurring PASS interval; 10800 had slowed watchlist/aramo). Alert group now uses recurring_alert_interval_s=10800.
- New group 'hourly' (recurring.py hourly_sets): ledger.csv OPEN/LISTED/HOLD + alert ids in recurring_hourly_alert_ids; rebuilt each pass.
- Tape stays 24h (busy 4h tape does not fit budget). Backup: recurring.py.bak-20261205-am25-tiers
## 11:00 (Chief approved cut)
- Historian hourly listing snapshots PAUSED: `mwctl.py config historian_snap_daily_cap 0` (was 1600; trial end historian_snap_until_ts untouched, 2026-12-11 01:00 CET). RESUME: `python3 mwctl.py config historian_snap_daily_cap 1600` (live, no restart; next hourly pass picks it up). Paused passes are recorded as status 'skipped' in historian_listing_passes (0 calls).
- 12h tape tier: config tape_fast_n=400, tape_fast_interval_s=43200 (recurring.py plan(): top-N non-watchlist tape items by 24h sales, re-ranked every pass). Disable: tape_fast_n 0. Backup: recurring.py.bak-20261205-am25-fast12h
