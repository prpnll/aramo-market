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

## New home (Dec 10, 2026, Claude)

- Server: DigitalOcean droplet `aramo-collector`, Amsterdam, 146.190.27.134, Ubuntu 24.04, 2 GB RAM, 50 GB disk, $12/month. SSH key only (`~/.ssh/aramo_server` on the Mac, alias `aramo`), firewall allows SSH only, unattended security updates on.
- Collector: `/workspace/maple/collector/daemon.py` runs as user `aramo` under systemd unit `aramo-collector` (restarts on crash; exit 3/4 do not loop). Timer `aramo-heartbeat` restarts it if the heartbeat is older than 20 minutes. Unit files and the token helper are in `server/` in this repo.
- Data: `/workspace/maple/data/market.db` on the server, built from the Dec 10 handoff copy (checksum and integrity verified). A read-only reference copy is on the Mac at `data/market.db`.
- Token: Mac keychain (`mesos.watch-api`), copied once to the server file `/workspace/maple/private/mesos_watch_token.txt` (0600, user aramo). `alerts/token_loader.py` on the server is a new minimal replacement; the original was not in the handoff.
- Started Dec 10 08:47 UTC with only the collector. Alert switching, the site feeders and the ledger bridge are NOT running yet.
- The API blocks Python's default User-Agent with 403; the collector sends `windia-market-collector/1`, which works.
- Old box collector: shut down by Ryan (confirmed Dec 10, 2026). The new server is the only collector using the 18,000-call pool.
- Cloudflare: the Cloudflare API connector (mcp.cloudflare.com/mcp) was connected Dec 10, 2026. Verified: reads Worker `maple-hits-relay` (live version 4f820a50, deployed Dec 9 16:15 UTC), its deploy history and logs, D1 `maple-hits`, and the zone aramoflips.com (active). Deploy access was confirmed by uploading and deleting a throwaway Worker. workers.dev subdomain: ryan-maple.

## Alert relay (Dec 10, 2026)
- Discord #alerts -> aramoflips.com: `aramo-relay` systemd service on the server (gateway_relay.py from the box, unchanged). Reads one channel, never posts.
- Bot: "Aramo Alerts Relay" (token reset by Ryan Dec 10; stored only at /workspace/maple/hits-page/secrets/discord-bot.token, 0600). Set or replace with scripts/set_discord_bot_token.sh.
- Site intake: Worker INGEST_HASH = sha256 of /workspace/maple/hits-page/secrets/ingest.secret (new secret made on the server Dec 10; the box's old one is dead).
- Tested Dec 10: latest real alert replayed through the relay, accepted in 0.39 s, stored with exact price, seller, CH/room and mesos.watch's per-alert map card; test hit deleted. Pushes stay gated while the master switch is off.
- mesos.watch's "usual" in Discord cards = its 7-day typical price.

## aramoflips v35 feeds (Dec 10, 2026)
- Server job `aramo-feeds.timer` (every 2 min, user aramo) pushes the Status and Plays tabs: /workspace/maple/site-feeds/
  (push_feeds.py, plays.json, status_notes.json, feeds.log). Secret: /workspace/maple/hits-page/secrets/feed.secret (0600).
- To update plays: run analysis/build_plays.py on the Mac, copy site-feeds/plays.json to the server. Notes: edit
  site-feeds/status_notes.json and copy it over.
- The old box is still running its Ledger/Alerts/Shop tab pushers (seen Dec 10 ~13:40 UTC); only its collector is off.
- aramoflips v36 (Dec 10): Bank and Scroll tabs live; site D1 has scroll_jobs, scroll_steps and kv 'bankroll'. Details in site/README.md.

## Server jobs that replaced the old box (Dec 10, 2026)
The old box's switch runner, ledger_add.py/ledger_lib.py and shop pricing were never handed over, so these are new code in
server/ops (deployed to /workspace/maple/ops, user aramo, logs in ops/logs, state in ops/state):
- aramo-guard.timer (every 5 min, Dec 10 2026): guard.py sets each alert's price limit from post-patch sales of copies at the alert's own level, and holds an alert when there are < 5 such sales in 7 days, the market is falling > 3%/day, Ryan holds 2+ days of its sales, or the limit would fall below half its original. Writes state/guard.json; logs/guard.log. Mode in state/guard_mode: `watch` (deployed; switch ignores it, nothing edited) or `live` (switch obeys it; max_price edits logged to state/guard_edits.jsonl, undo with `python3 guard.py --rollback --since 2026-12-11T00:00Z`). Spec docs/superpowers/specs/2026-12-10-alert-guard-design.md; Sai replay reports/2026-12-10-guard-sai-replay.md.
- aramo-switch.service: reads the site's on/off button + global hold every 10 s, pauses/resumes mesos.watch alerts, acks to the
  site. Policy holds pre-patch-cap lucky-roll alerts and alerts with < 3 post-patch item sales in 24 h, each with a reason.
- aramo-bridge.service: hit-card taps (bought → ledger buy) and + Log entries → ledger.csv via ops/ledger.py (journal refs, lock).
- aramo-sync.service: Ledger tab (same payload as before, verified row-for-row), Alerts tab (live list, post-patch resale only),
  Shop tab (post-patch median list prices, UNKNOWN under 3 sales; Mokbi kept).
- aramo-watcher.timer (5 min): data-back notice to phones; rebuilds plays on post-patch sales (>= 300) every 6 h or on doubling.
- Secrets: hits-page/secrets/box.secret and switch.secret (0600). Worker BOX_HASH/SWITCH_HASH rotated to these, which locks the
  old box out. Site version with the new hashes: 9d151af1 (code = v37). Units in server/systemd.
- Old box: fully powered off per Ryan (confirmed Dec 10, 2026, after the server took over its jobs).
- aramoflips.com is on v49 (Dec 11, 2026): nothing is readable without the PIN; sign-ins last 30 days; Train tab with an editable 1-10 route and speedrun timer.
- Ledger status set by hand: server keeps /workspace/maple/ledger_status_at.json (line -> time). A hand-set status beats any older shop scan; a newer scan wins again. Sale fees per row come from ledger_journal (sell entries); older rows use 3%.
- Alert guard LIVE since Dec 11, 2026 21:26 UTC (Ryan: alerts must be managed). It edits mesos.watch price caps from post-patch sales; alerts tagged flip (45) or scroll play (9) in alerts/labels.json. Undo: guard.py --rollback --since 2026-12-11T21:25.
- Alert change log (Dec 12, 2026): `ops/state/alert_changes.jsonl` on the server, shown under Alerts > Changes on the site (v51). See the Dec 12 section of the alert guard spec.
- Feed outages (Dec 12, 2026): watcher.py marks the feed stalled when mesos.watch's newest listing is over 30 min old. It sends a phone notice only while the switch is ON, and a "data is back" notice after every outage. The site's automatic hold already stops alerts at 15 min. Server job backups from before this change: /root/opsbak.
- Play alerts (Dec 12, 2026): 61 alerts on the account (plan limit 100). 12039-12045 cover the RECOMMEND plays; see the guard spec. New plays do not get alerts on their own.
- Alert scout (Dec 12, 2026): `ops/alert_scout.py`, every 30 min, adds and removes its own alerts for flips and recommended plays. Spec: docs/superpowers/specs/2026-12-12-alert-scout-design.md. Log: ops/logs/scout.log. Stop it with `scout_mode` = watch. This replaces "New plays do not get alerts on their own" above.
- Sale records since the patch often lack the crit stat on gloves and claws; `ops/sale_stats.py` filters them for the plays and the scout.
