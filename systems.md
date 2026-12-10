# What exists today

Built Dec 10, 2026 from file names, docs and the process list on the old host (the box), without opening secret files or the databases. Claude owns all of this. Paths are on the box and are the one-time copy sources listed in migration.md.

## Collector and market.db

- `/workspace/maple/collector/daemon.py`, started by `supervisor.sh`, checked by `watchdog.sh`. It restarts about every 3 hours by schedule. There is no boot-time autostart; `start.sh` starts it.
- It polls the mesos.watch API for Windia: the newest-listings feed about every 2 minutes, prices every 15 minutes, and queued on-demand pulls (`mwctl.py`). Its own pacing: 45 calls a minute, with 1,500 calls a day left unused. The server pool is 18,000 calls a day shared across up to 5 tokens, 60 calls a minute each (Ryan, interview; mesos.watch/api, Dec 2026).
- Store: `/workspace/maple/data/market.db`, SQLite in WAL mode, about 3.1 GB plus a 222 MB write-ahead log. Key tables: listings, sales, price_summaries, watchlist, requests, api_calls, quota_daily, flags. See `collector/README.md`.
- The feed has served no post-patch data since about 16:00 on Dec 9 (notebook, 21:55).

## Alerts

- About 45 to 50 alerts live in Ryan's mesos.watch account, labeled in `/workspace/maple/alerts/labels.json`. They are created and changed through `GET`, `POST` and update calls on `https://api.mesos.watch/v1/alerts`.
- Each alert message uses 1 credit; API calls cost no credits (mesos.watch/api, Dec 2026). Alert limits and delivery methods (Discord DM, browser notification, webhook) depend on the plan (mesos.watch/terms, Dec 2026).
- Current tooling: `schedule_runner.py` switches alerts by schedule; `site_switch_poller.py` reads the master switch from the site; `shop_guard.py` and `freshness.py` hold alerts when data is stale. Earlier changes kept a backup JSON before, a readback JSON after, and a line in `changes.log`.
- `policy.json` carries a Nov 28 bankroll cap of 50%. The interview does not mention a cap.

## Ledger

- `/workspace/maple/ledger.csv`, about 580 rows. Columns: date, item, variant, qty, buy price, alert id, status, suggested list price, sold price, sale date. Sidecar files for fees, spend and unsold estimates were added Dec 9.
- Entries come from `ledger_add.py` and from `hits-page/ledger_bridge.py`, which pulls Ryan's Bought, Missed and Ignored taps from the site. Sales are detected from mesos.watch scans.

## aramoflips site

- Cloudflare Worker `maple-hits-relay` and D1 database `maple-hits`. Source: `hits-page/worker/index.js` (about 46 files, 5.6 MB with backups). Hosting notes and version history: `hits-page/HOSTING.md`.
- Feeding it from the box: `poller.py` (alert hits), `gateway_relay.py` (reads the Discord alert channel), `tabs_sync.py` (ledger and alert tabs), `shop_feed.py` (shop scan), `ledger_bridge.py` (taps back to the ledger).
- Access: PIN login, a link-token fallback, a master alert switch that needs the PIN to turn on, and web push to Ryan's phone. The Worker stores hashes of its secrets.
- The domain aramoflips.com: HOSTING.md of Dec 8 says it was not yet registered or paid. Whether it is attached to the Worker is UNKNOWN. The workers.dev address works either way.

## Notion and Drive

- Notion: the "Maplestory Market Audit" page tree holds the scroll-path table, the strategy and evidence pages and the study reports.
- Drive: no project files are known to live there. UNKNOWN.
