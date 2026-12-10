# Migration: standing the project up under Claude

Everything MapleStory moves to Claude. This file lists what Claude needs to run it alone, what to copy once from the old host (the box), and the rough monthly cost of each piece. Secret values are never written here; they are created or entered by Ryan in the tool that needs them. Costs marked UNKNOWN have not been checked.

## Running costs at a glance

- Already paid and carried over: Claude $20, Notion $24, mesos.watch API $65 (Ryan, interview) = $109 a month.
- Ryan's preferred ceiling is under $150 a month, so about $41 is left for hosting and any plan changes. Hosting, extra alert credits and any Claude plan change are UNKNOWN.
- The $200 a month Grok subscription is not part of this project's running cost once the work is on Claude. Whether to keep it is Ryan's decision.

## 1. Market data history and the collector

- Copy once: `/workspace/maple/data/market.db` as a consistent SQLite backup (about 3.1 GB plus a 222 MB write-ahead log; the 1.8 GB Dec 3 backup beside it is older), and `/workspace/maple/collector/` (6.8 MB: daemon, supervisor, watchdog, mwctl, README).
- Needs: a place that runs the collector all day. The listings feed is polled about every 2 minutes, so a sleeping Mac leaves gaps. Options: the Mac kept awake (no cost, gaps when it sleeps or travels), a small always-on cloud machine (UNKNOWN, a typical small server is a few dollars a month), or a Cloudflare-based collector with D1 or R2 (free-tier fit UNKNOWN, since 3 GB of history is well over D1's per-database size on the free plan; limits are UNKNOWN until checked).
- The collector has no boot autostart today; whatever host is chosen needs a service that starts it.
- Result: a feed Claude can query and trust, with a gap on the record for any hours the feed was down.

## 2. mesos.watch token and plan

- Needs: Ryan makes a token for Claude on the mesos.watch account page (API tokens; up to 5 per account; shown once). Plan names are Merchant and Tycoon; Zenith needs Tycoon. Ryan's plan: Tycoon, which includes 500 API calls a day; Ryan pays extra to raise the pool to 18,000 a day (Ryan, Dec 10, 2026). The market API costs $65 a month (interview).
- The 18,000 calls a day pool is shared across tokens. The interview says Ryan can make more keys and can increase the pool. Pool price: UNKNOWN.
- API calls cost no credits. Each alert message uses 1 credit. Credit pricing: UNKNOWN.
- Where it lives: the Mac login keychain, service "mesos.watch-api", account "claude". Ryan enters it with scripts/set_mesos_token.sh (hidden prompt); scripts/check_mesos_token.sh tests it with one call. Never in a file in this folder.
- Source: mesos.watch/api and mesos.watch/terms, Dec 2026.

## 3. Ledger

- Copy once: `/workspace/maple/ledger.csv` (96 KB, about 580 rows) and the fee, spend and unsold sidecar files from Dec 9.
- Needs: a home for it that Claude can read and write (the repo or Drive), and a route for Ryan's Bought, Missed and Ignored taps from the site back into it (today `ledger_bridge.py`).
- Cost: none.

## 4. Alerts and webhook

- Alerts live in Ryan's mesos.watch account, so they carry over with the token. Copy once: `/workspace/maple/alerts/labels.json` (the item names behind each alert id) and the latest readback JSON.
- The delivery path to Ryan's phone: the site's poller reads hits and web push alerts him, and mesos.watch also supports Discord DM, browser notification and webhook delivery by plan. Which delivery methods his plan includes and whether a webhook is set: UNKNOWN. The poller (`poller.py`) and the Discord relay (`gateway_relay.py`) are copied with the site files.
- Cost: UNKNOWN beyond alert credits (see 2).

## 5. The site: repository and Cloudflare account access

- Copy once: `/workspace/maple/hits-page/worker/` (source, about 46 files) and `HOSTING.md`, into a private GitHub repository; plus the box scripts that feed the site (`poller.py`, `gateway_relay.py`, `tabs_sync.py`, `shop_feed.py`, `ledger_bridge.py`).
- Copy once: an export of the D1 `maple-hits` tables (hits, taps and the like) for history. The PIN and master-switch rows are recreated rather than copied.
- Needs: Claude access to Ryan's Cloudflare account (OAuth through the Cloudflare MCP, or an API token Ryan makes). Secrets the Worker uses (PIN hash, link token, ingest secret, push keys) are generated fresh by Claude and entered in Cloudflare by Ryan or through the connector; none are copied or written to files.
- Cost: none on the free Workers and D1 plans in use. The domain aramoflips.com: registration, renewal and attachment to the Worker are UNKNOWN; check the Cloudflare dashboard.

## 6. Notion and Drive

- Notion: the Maplestory Market Audit tree is already in Ryan's Notion; connect the Notion connector. Nothing to copy. No extra cost.
- Drive: connect the Drive connector. Storage cost: UNKNOWN.

## 7. Knowledge and study history (reference)

- Copy once: `/workspace/maple/knowledge/` (8.7 MB), the Dec 9 consolidated study report, and `/workspace/maple/flip-scout/trend-work/` (14 MB) so backtests and models can be rebuilt.
- Not copied: secrets files (`secrets.env`, anything under `private/` or `hits-page/secrets/`) and `store.db` files; Claude builds new ones for the new setup.

## Order of work

Claude sets the sequence. A sensible one is: copy the data and ledger, put the repository on GitHub, connect Cloudflare and Notion, create the mesos.watch token, bring the collector up on its host, confirm fresh post-patch data is arriving, rebuild the alert tooling and the site feeds, then run the first session with Ryan.

Done when: the collector writes fresh data, the site loads on aramoflips.com or its workers.dev address with Ryan's on and off buttons working, the ledger takes his taps, alerts reach his phone, and Ryan can shop from it.
