# Hosting plan: alert-hits page

**Chosen (Ryan said use Cloudflare): Worker + D1 relay, private link token.** Tailscale was the alternative; it needs the
phone on the tailnet and the box online to even load the page. The relay works from any browser, and the box only makes outbound calls.

    mesos.watch API --(poller.py, every 30 s, box)--> POST /box/push --> Worker + D1 <--(phone page, link token)-- Ryan
                                       ledger_bridge.py (box, every 10 s) <-- GET /box/taps, POST /box/result

- Worker `maple-hits-relay` on `https://maple-hits-relay.ryan-maple.workers.dev`, D1 database `maple-hits` (tables hits, taps).
- Phone URL: `<base>/t/<link token>/`. The token is in `hits-page/secrets/link.token` (chmod 600). Wrong token, no token, or the
  bare root all answer 404. Page has `noindex` and `no-referrer`.
- Box routes `/box/*` need a second secret (`secrets/box.key`). The Worker stores only SHA-256 hashes of both secrets (plain_text bindings), never the values.
- Tap flow: Bought opens price + qty and a "Confirm: log buy N x P = total" button; only that confirm sends the tap. One tap per hit (a second tap gets 409).
- Rotate: replace the file, `python3 build_deploy.py`, run `deploy_cf.js` through the Cloudflare connector `execute`.
- Free-tier load: page polls 12/min while open; the bridge pulls 6/min (about 8.6k/day); both far under Workers free limits.
- Native mesos.watch delivery is untouched; this only reads /v1/alerts/matches (alert call: no daily cap per api.html, shares the 60/min bucket, 2 calls/min used).

Before going live: purge fixture hits (`POST /box/purge-fixture`), flip `ledger_gate` in config.json, start poller.py and `ledger_bridge.py pull` as services.

## Push ingest (v5, 2026-12-08)
    mesos.watch webhook --POST Discord-format JSON--> Worker /hook/<ingest secret>  (or /api/webhooks/<any digits>/<ingest secret>) --204--> D1 hits --> page (polls every 3 s)
- Secret: `secrets/ingest.secret` (chmod 600); Worker holds only its SHA-256 (INGEST_HASH). Wrong secret = 404 `Unknown Webhook`, GET = 405.
- Parser is tolerant (mesos.watch's body is undocumented): reads content + embeds (title/description/fields/footer); keeps raw JSON in `hits.raw`; a body it can't read becomes a card with status `unparsed` and the raw text shown.
- Poller stays as fallback/enricher: a poller row that matches a push row (same item, price, channel, within 5 min) merges into it (adds alert id, label, cap, owner, shop price) instead of duplicating.
- Card buttons: "I bought it" / "I missed it" / "I ignored it" (Bought still opens the price+qty confirm). Test rows: names starting `TEST` (purge with D1 delete; `/box/purge-fixture` also removes them).
- Test: `python3 pushtest.py` (latency), `.venv/bin/python pushshot.py` (3 TEST cards, real clicks). Both leave TEST rows to delete.
- Switch step (needs Ryan's go): in mesos.watch Account > Notifications, Change webhook to the Worker URL (see secret file) — one webhook per account, so this replaces Discord. Not done.

## Web push + master alert switch (v6, 2026-12-08)
- Push: page registers `sw.js` (scope = the link-token folder), `manifest.webmanifest`, icons. Button "Enable alerts on this phone" subscribes (VAPID); subscriptions in D1 `push_subs`. Ingest handler sends the push via `ctx.waitUntil` (WebCrypto VAPID + aes128gcm; no outside service). Poller-sourced new hits (<15 min old) push too. VAPID private key: `secrets/vapid.private.jwk` (Worker secret binding VAPID_PRIVATE); `deploy_cf.js` contains it now (chmod 600).
- Master switch (page, link-token): `GET api/hits` carries `sw`; `POST api/switch {state:on|off}` stores desired state + fresh nonce in D1 `kv`. Starts OFF.
- Runner routes (bearer = `secrets/alert-switch.secret`, only its hash in the Worker): `GET /api/alert-switch` -> {nonce,state,pressed_at}; `POST /api/alert-switch/ack` {nonce,state,applied,ignored?,applied_at,active,total,held:[{id,reason}],fails}. Ack idempotent per nonce; ack for a superseded nonce answers 200 {superseded:true} and is not stored.
- Push gate: push only when state=on AND the ack for the current nonce says applied, not ignored, state=on, active>0.
- Tests ran on a throwaway staging Worker + D1 (deleted); live state was never pressed on for testing after the first run (see report).

## PIN gate on ON (v7, 2026-12-08)
- `POST <page>/api/switch {state:"on", pin}` needs Ryan's PIN; otherwise 403 and nothing changes. OFF needs no PIN. Link token alone can never turn ON.
- `POST <page>/api/pin {pin}` sets the first PIN (only while none exists); `{pin, old_pin}` changes it. 6–12 digits. Stores only a salted PBKDF2-SHA256 hash (100k iterations) in D1 `kv` key `pin`. 5 wrong tries lock ON for 15 min.
- Page: ON opens a PIN form (setup form if no PIN). Status shows "On locked: waiting for runner" until the first PIN is set or while the runner's latest ack says ignored `on_gate_closed`, plus "Set your PIN to enable On".
- Backups: `*.bak-pin`. PIN test was done only on a throwaway staging Worker/D1 (deleted).

## Poller speed (v8, 2026-12-08)
- mesos.watch rejects non-discord webhooks, so hits come only from poller.py. Adaptive pace: 2 s (30 calls/min) while the server's `X-RateLimit-Remaining` leaves room; slows so poller + others stay <= 48/min (20% of the 60/min bucket kept free); max 30 s. Config: poll_interval_s=2, reserve_calls_per_min=12.
- Service: hits_poller_loop.sh (flock, restarts poller 5 s after a crash); kept alive by collector/start.sh and collector/watchdog.sh (watchdog every 5 min). Logs: logs/hits_poller.log.

## Tabs: Hits / Ledger / Alerts (v9, 2026-12-08)
- Page tabs (hash `#ledger`, `#alerts`); wide layout >= 900 px (hits grid + sticky switch column, full-width tables), phone layout below 760 px (tables become cards).
- Worker (all behind the same link token as /api/hits): `GET api/ledger`, `GET api/alerts` (alerts merge hit counts for the last 7 days and bought/ignored/missed taps from D1, plus the switch state). Box route `POST /box/tabs-sync` (box key) stores the blobs in D1 `kv` keys `tab_ledger`, `tab_alerts`. No schema change.
- Ledger source: /workspace/maple/ledger.csv via ledger_lib (read-only; same reader the ledger writer uses). One row per ledger buy row; profit = store_net(sold*qty) - buy*qty (3% fee). Summary counts flip-tagged rows only (spent excludes CONSUMED crafted-away rows), same as ledger_lib.realized_flips.
- Alerts source: alerts/labels.json (live = not deleted; same 50 ids as the mesos.watch readback), profit/resale/pct from alerts/cap_profit_check.json (shop_guard live resale; the tab shows its `at`). Plan caps from proposals/ only to tag "plan cap X" where the live cap differs. Red = profit <= 0 or no number; amber = below 3%.
- Sync: `tabs_sync.py` (loop `tabs_sync_loop.sh`, flock, log logs/tabs_sync.log) checks every 10 s, pushes when ledger.csv / labels / schedules / cap_profit_check changed, plus every 5 min. Started and kept alive by collector/start.sh and collector/watchdog.sh. Read-only on the box; never calls mesos.watch.
- Tests: `.venv/bin/python tabs_preview.py` (local mocked render), `python3 tabs_verify.py baseline|after`, `.venv/bin/python tabs_shot.py` (live screenshots to preview/tabs-*). Backups: `*.bak-tabs`.

## Ledger sorting + shop-scan "listed" (v10, 2026-12-08)
- Sorting (page only): every Ledger column header is clickable (first click = default direction, second reverses, arrow shows it). Phone: "Sort" dropdown with both directions. Choice saved in localStorage `ledgerSort`. Default date newest first. Rows with no profit / no sell price always sort last. Filters (status chips, flips only) combine with sorting.
- Shop scan: tabs_sync.py reads market.db (mode=ro) `listings` for owner `Aramo`, newest shop_id = current shop. A listing row counts as in the shop only if no Aramo `sales` row for the same item + roll has sold_at after the row's last_seen (sold-out rows linger). Units = listing quantity (stack remainder).
- Display status: held/listed ledger rows matched to shop units (item name + roll from note/stats; flip-tagged rows first) -> `listed`, sell price = shop price, "in shop scan HH:MM". Ledger LISTED but not in scan -> `held` ("ledger: listed, not in shop scan"). A qty>1 row partly in the shop is split into listed/held parts (display only). ledger.csv is never edited.
- Sync: tabs_sync signature for the ledger also includes the newest Aramo listing last_seen and sale time, so shop changes push within ~10 s.

## Short link + PIN login at the root (v11, 2026-12-08)
- Goal: a short URL (aramoflips.com, picked by Ryan, NOT yet registered/paid) instead of `/t/<token>/`. Worker now serves the same page and APIs at the bare root behind a PIN login. `/t/<token>/` is unchanged and still works (fallback).
- Root: `GET /` with no valid session shows a PIN form (or "No PIN has been set yet" + how to set it, if kv `pin` is missing). `POST /login` (form `pin`) checks Ryan's existing PBKDF2 record (kv `pin`), then 303 -> `/` with cookie `__Host-ms` (HttpOnly; Secure; SameSite=Lax; Path=/; 1 year). Cookie = `exp.rnd.HMAC`; HMAC key = random kv `sess_key` + the PIN salt, so changing the PIN signs out every session. `POST /logout` clears it.
- Session-gated root routes: `/`, `/api/{hits,ledger,alerts,tap,switch,pin,vapid,subscribe,unsubscribe,testpush}`; no/bad cookie -> 401 `login_required`. Open (no data): `/sw.js` (scope `/`), `/manifest.webmanifest`, icons. Box routes `/box/*`, `/hook/*`, `/api/alert-switch*` are unchanged (own secrets).
- A session can NOT turn the switch ON: `/api/switch on` still needs the PIN in the request. First-time PIN setup is only possible via the token link (no PIN -> no session can exist).
- Rate limit (own counters, kv `lg:<ip>` / `lg:*`, separate from the ON gate's counter): 5 wrong per IP (IPv6 per /64) -> 15 min lock; 20 wrong across all IPs per 15 min -> login locked for the window. Token link is the fallback if Ryan is ever locked out.
- Push at the new URL: the service worker registers at scope `/`; Ryan must tap "Enable alerts" once on the new URL (subscriptions are per origin/scope). Old token-path subscription can be switched off on the old page to avoid duplicate notifications.
- Tests: curl against workers.dev (root no cookie, wrong PIN, 401s, token path 200) + a local mock-D1 node test of the login/cookie/tamper/lockout/PIN-change paths with a throwaway PIN (/tmp). The real PIN was never used. Backups: `*.bak-shortlink`.
- Custom domain (after Ryan registers aramoflips.com on this Cloudflare account, which creates the zone): API `PUT /accounts/699dcf6f869a779443856b6f4b0cd0bd/workers/domains` body `{"hostname":"aramoflips.com","service":"maple-hits-relay","environment":"production","zone_id":"<zone id from GET /zones?name=aramoflips.com>"}`; or dashboard Workers & Pages > maple-hits-relay > Settings > Domains & Routes > Add > Custom domain. Optional `www.aramoflips.com` the same way. No code change needed (relative URLs). Registration route: Registrar API (`POST /accounts/{id}/registrar/registrations`, billable, needs default payment method + default registrant contact + agreement) or dashboard Domain Registration > Register Domains. Price from `POST /registrar/domain-check`: USD 11.17 first year, 11.17 renewal.

## PIN login fix (v12, 2026-12-08)
- Bug: after a correct PIN, Safari on Ryan's Mac stayed on the "Enter your PIN" page. The server accepted the PIN (the IP's `lg:` counter reset to 0) but answered `POST /login` with a bare `303 -> /` carrying `Set-Cookie`. Safari/WebKit is known to drop a Set-Cookie sent on a redirect response, so the follow-up `GET /` had no session and showed the login page again.
- Fix: on success `POST /login` now answers **200** `text/html`, `no-store`, with the same `Set-Cookie __Host-ms=...` and a small "Signed in" page that runs `location.replace('/')` (meta refresh `0;url=/` fallback, plus a Continue link). Wrong-PIN, lockout and no-PIN responses are unchanged. `hasSession`/cookie format unchanged.
- Lockout key: `ipPrefix64()` replaces the old regex, which left compressed IPv6 like `2a09:bac5:7973:2832::401:39` un-collapsed in some stored rows. IPv6 is now expanded and cut to its /64 (`a:b:c:d:`); IPv4 unchanged. Old full-address `lg:` rows are left as they are (they age out of relevance; not reset).
- Test: local `wrangler dev` (https, self-signed) + local D1 with a throwaway PIN, driven by Playwright WebKit 27.2 and Chromium 159. Backups: `*.bak-login`.

## Hit cards, grouping, phone strip, polling, a11y (v13, 2026-12-08 ~17:10 Madrid)
- Cards: Discord-style head with big CHANNEL / FM ROOM blocks, seller, age. `GET api/hits` now has `map_img`: the one URL at `hits.raw` `embeds[0].image.url` (stored by gateway_relay for hook hits), only if it parses as https; nothing else leaves raw. Shown as a lazy, fixed-aspect image with alt text; null (poller-only / older hits) = plain blocks. No D1 change.
- Same seller + channel + room (undecided hits) = one card with a "N hits" badge, latest hit on top, the rest under "N more from this shop" (each keeps its own buttons). Decided hits stay single cards.
- "I bought it": qty chips (1..stack, or 1,2,3,5,10,All N for big stacks; 1,2,3,5,10 if stack unknown) + −/+ stepper, default 1, paid each prefilled (tap to edit), confirm says "Bought N × item · total". Path checked: api/tap qty -> taps.qty -> /box/taps -> ledger_bridge buy_cmd `--qty`.
- Phones (<900 px): switch + push block collapsed into a one-line strip ("Switch OFF · phone alerts on"), tap to expand; switch logic/PIN gate unchanged. Pressing ON opens it.
- Polling: no re-render when api/hits JSON is unchanged, focus + scroll kept, no polling while hidden (refresh on visible). ARIA tabs (arrow keys), `:focus-visible`, button colors bought #157a40 (5.4:1) / missed #9a5a0c (5.5:1), reduced motion, safe-area padding, manifest shortcuts (#ledger, #alerts). Maskable icon not added.
- Backups `*.bak-v13`. Tests: local wrangler dev + local D1 + throwaway PIN, Playwright WebKit + Chromium at 390 and 1440 px.

## "+ Log" manual ledger entries (v14, 2026-12-08 ~17:18 Madrid)
- Page (Ledger tab): "+ Log" button opens a bottom sheet: Buy / Sell / List price / Note / Cash. Accepts 70k / 1.2m, qty chips, flip/personal, held/listed (+ optional list price), row picker for sell/list/note, sale net/profit preview, time = now or "21:05" / "2026-12-08 21:05". Snackbar with 90 s Undo; "My entries" list with state.
- Worker (same auth as api/ledger: session cookie or token path): `POST api/manual`, `POST api/manual/undo`, `GET api/manual`. Box (existing box key): `POST /box/manual/claim` (one atomic UPDATE..RETURNING; re-claims entries stuck in claimed > 5 min), `POST /box/manual/result` (only from claimed). New D1 table `manual_entries` (CREATE TABLE IF NOT EXISTS; no existing table touched).
- Bridge: `ledger_bridge.py` additive `manual_once()` in the same loop after taps; runs ledger_add.py with `--ref manual-<id>`; skips if the ref is already in ledger_journal.jsonl (crash replay); sell/list/note re-check the row's item at that line, else rejected. Manual entries are written regardless of ledger_gate (Ryan's decision). Results to decisions.jsonl (`source: manual`). `ledger_bridge.py manual --once` + env BRIDGE_LEDGER / BRIDGE_JOURNAL = test against copies.
- Reload: replaced the file, killed only the python child of bridge_loop.sh, loop restarted it (logs/ledger_bridge.log).
- Backups `*.bak-manual`. Tests: local wrangler dev/D1 + bridge against /tmp copies of ledger.csv/journal (deleted); no live manual entry was made.

## Set up shop tab (v15, 2026-12-08 ~17:22 Madrid)
- Tab "Shop" (`#shop`) shows dr eggbot's price-model snapshot exactly as pushed; the site does no pricing math (only the sum of profit_total for the total). "no model price" (profit blank) when list_price is null or the snapshot is empty; STALE banner when as_of is older than 5 min. Refreshes every 15 s while open.
- Box push: `POST /box/shop-feed` (same box-key check as the other /box/* routes; NOT `/box/shop`, which already exists for the hits shop-scan update). Body: `{"as_of": "<ISO 8601 with zone>", "rows": [{"item_id": int|null, "name": str 1-120, "qty": int 0..1e6, "avg_buy": num|null, "list_price": num>0|null, "profit_unit": num|null, "profit_total": num|null, "trend_7d": num|str|null, "action": "list"|"hold"|null, "confidence": str|num|null, "source": str|null}]}`; max 500 rows, 400 KB; numbers are rounded to integers (trend_7d kept as sent). Replaces the whole snapshot. Answers `{ok, rows}` or 400 `{error}` naming the bad field.
- Page: `GET api/shop` (same login as api/ledger) -> `{now, as_of, received, rows}`. New D1 table `shop_feed` (single row id=1). Backups `*.bak-v15`. Tested locally with a fake snapshot only.

## Maskable app icon (v16, 2026-12-08 ~17:45 Madrid)
- New `assets/icon-maskable-192.png` / `icon-maskable-512.png`: the existing bell artwork shrunk to about 51% of the side (corner radius ≈ 36% of the side) on the same #101418 background, inside the maskable safe zone (circle of radius 40%). Existing `icon-192/512.png` ("any") unchanged.
- Manifest icons: any 192/512 kept, plus `icon-maskable-192.png` and `icon-maskable-512.png` with purpose `maskable`. Served at `/icon-maskable-*.png` at the root and under `/t/<token>/` (added to ROOT_OPEN; no data). `build_deploy.py` embeds them (`__ICONM192__`, `__ICONM512__`).
- apple-touch-icon: already present on the app page (`icon-192.png`), not changed. The PIN login page has no apple-touch-icon link (not changed).
- Tests: local wrangler dev (throwaway keys deleted), WebKit + Chromium at 390/1440: manifest parses with 4 icons, all icons decode at their sizes, no console errors. Backups `*.bak-v16`.

## New app icon: gold "A" + price tag (v17, 2026-12-08 ~17:56 Madrid)
- Ryan picked concept 3 (`icon-concepts/concept-3-monogram-a-price-tag.png`, 1024 px) and approved shipping it now (17:51).
- `assets/icon-192.png` / `icon-512.png` ("any") and `assets/icon-maskable-192.png` / `icon-maskable-512.png` ("maskable") are all replaced by Lanczos downscales of concept 3. The artwork was already measured inside the maskable safe zone (farthest point 403 px from centre vs 410 px allowed), so the maskable files are identical to the "any" files. Same filenames and URLs, manifest unchanged (4 icons).
- apple-touch-icon: the app page already links `icon-192.png`, so it picks up the new icon. Added one `<link rel="apple-touch-icon" href="/icon-192.png">` to the `<head>` of the PIN login page (LOGIN_HTML); login logic/form unchanged. No favicon exists on the site (a `/favicon.ico` request returns 404), so none was added.
- Service worker has no cache (push only), so no cache version to bump. Icon responses keep `cache-control: public, max-age=86400`.
- Tests: local wrangler dev + local D1 + throwaway PIN/keys (deleted). WebKit + Chromium at 390 and 1440: login page 200 with PIN form and the new link, token path 200, manifest 4 icons, all 4 icons decode at their sizes at root and token path, no console errors.
- Live: root 200 PIN page, token path 200, manifest 200, all 4 icon URLs 200 at root and token path and byte-identical (md5) to local assets. Backups `*.bak-v17`.
- Phones: an existing home-screen shortcut keeps the old icon until it is removed and re-added.

## Icon cache-bust for iPhone Add to Home Screen (v18, 2026-12-08 ~18:02 Madrid)
- Problem: after v17, Ryan's iPhone "Add to Home Screen" still showed the old bell icon. The new icons were served at the same URLs with `cache-control: public, max-age=86400`, so Safari reused its cached old `/icon-192.png`.
- Fix: dedicated 180x180 apple-touch icon from concept 3 (`assets/apple-touch-icon.png`), served at two NEW paths, `/apple-touch-icon-v17.png` and `/apple-touch-icon.png` (root and `/t/<token>/`), both added to ROOT_OPEN (no cookie needed, no data). The login page links `/apple-touch-icon-v17.png`; the app page links `apple-touch-icon-v17.png` (relative, works under the token path).
- Manifest icon srcs now carry `?v=17` (`icon-192.png?v=17`, `icon-512.png?v=17`, `icon-maskable-192.png?v=17`, `icon-maskable-512.png?v=17`). Routing uses `u.pathname`, so the query string is ignored; ROOT_OPEN still matches.
- Icon responses: `cache-control` lowered from max-age=86400 to max-age=3600. Service worker unchanged (notification icon still `icon-192.png`; it caches nothing).
- Tests: local wrangler dev + local D1 + throwaway PIN/token (deleted). WebKit + Chromium at 390/1440: login page 200 with the new apple link, token page 200 with the new apple link, manifest lists the `?v=17` srcs, all icon URLs (incl. both apple paths) 200 and decode (180/192/512), no console errors.
- Live: root 200 PIN page with the new link (workers.dev and aramoflips.com), token path 200 with the new link, all new icon URLs 200 and byte-identical (md5) to local. Backups `*.bak-v18`.
- Ryan: remove the old home-screen shortcut and add it again to get the new icon.

## Tidier Ledger tab (v19, 2026-12-08 ~20:20 Madrid)
- Ryan asked (20:03) for a neater Ledger page. Front end only (`page.html`); worker, API, D1 and the box scripts are untouched. Same `api/ledger` data, only existing fields and simple sums of them.
- Summary: four cards (realized profit as a green/red hero card, spent on flips, open stock at cost, cash) with compact meso values (`23.67m`, `+596.7k`) and the exact number in the muted line underneath. 2 x 2 on phones, 4 across from 760 px.
- Toolbar: status chips with muted counts plus "Flips only", one scrollable row on phones; dark native sort select (was white in WebKit). "My entries" sits under the cards, collapsed and quieter. "+ Log", the sheet, Undo and My entries logic are unchanged.
- Rows: when sorted by date, rows are grouped under a day header ("Today · Tue 8 Dec", row count, flip profit of that day = sum of existing profit values). Status is a coloured pill (sold green, listed blue, held amber, consumed grey), numbers right-aligned with tabular-nums, prices >= 1m shown as 1.08m (exact value in the hover/tap title), profit green/red with net underneath, notes muted. Sticky header on wide screens as before.
- Phones: each row is a compact card (item and profit on top, status pill and dates, then Qty / Buy / Cost / Sold-at strip, note clamped to 2 lines) instead of the old stacked label list.
- Empty states: "Not synced yet" card, "No rows match these filters" with a "Show all rows" button, "No ledger rows yet". Footer split into three short lines.
- Ledger table now uses class `lt` (the Alerts table keeps `dt`); ledger cards use `lc`/`lsum`, so Alerts styling is unaffected.
- Tests: local mocked render (`v19shot.py`, real ledger payload read-only, service worker blocked) and local `wrangler dev` + local D1 with throwaway keys (deleted), WebKit + Chromium at 390 and 1440 px: Hits/Ledger/Shop/Alerts all render, sort, filters, empty state, + Log sheet open/close, My entries Undo against local D1, no console errors apart from a stray favicon-style 404. No live entry was made.
- Live: root 200 (PIN login only), token path 200 with the v19 markup, api/ledger 200. Backups `*.bak-v19`. Screenshots `preview/v19-before-*.png`, `preview/v19-after-*.png`.

## Minimal ledger rows, expand for details (v20, 2026-12-08 ~20:30 Madrid)
- Ryan (20:13): "Sorry I meant each block. So wordy." Built on top of v19; every v19 change kept (summary cards, day grouping, pills, phone cards, m/k numbers, empty states, dark sort). Front end only (`page.html`).
- Collapsed row (phone card and desktop row, same markup): line 1 = item name (one line, ellipsis) + profit (green/red, compact: +4.5k, +17k, +1.08m; "open" when no profit yet). Line 2 = small status pill, muted "qty × buy → sold" (listed: "→ shop X"; held/unsold with no price: "qty × buy"), short date ("16:58" if it is today and a time is known, else "8 Dec") and a chevron.
- Removed from the collapsed view: note, alert tag, tag badge, net line, bought/sold date pair, the 4-column Qty/Buy/Cost/Sold-at strip.
- Tap/click a row to expand details in place; tap again to collapse. The row is a real `<button aria-expanded aria-controls>` so Enter/Space and screen readers work. Details: alert id / tag badges, Qty, Buy each, Cost, Sold/Shop/List each, Net, Profit, Bought, Sold (full dates), Status (+ shop-scan note), and the full note. Expanded state is kept across the 15 s re-sync (in-memory set keyed by ledger line).
- Desktop header is one line matching the row columns: Item | Status · qty × buy → sell · cost | Date | Profit (after 3% fee). Each label is still clickable to sort (cost sort kept). The separate Qty/Buy/Cost/Sell/Status columns are gone.
- Summary card subtitles trimmed: "124 sold · after 3% fee", "flip buys", "9 held or listed", "last ledger balance"; exact numbers and the longer explanations are in the card's title tooltip. Day header is now "Today · +129.5k" (or "Sat 5 Dec").
- Tests: mocked render (`v19shot.py`) and local `wrangler dev` + local D1 with throwaway keys (deleted), WebKit + Chromium at 390 and 1440 px: expand by click, Enter, Space; state kept after re-render; filters, + Log sheet, Hits/Shop/Alerts render; no page errors. No live entry.
- Live: root 200 (PIN login only), token path 200 with v20 markup, api/ledger 200. Backups `*.bak-v20`. Screenshots `preview/v20-before-*.png` (= v19 after), `preview/v20-after-*.png` (incl. `-expanded`, `-held`).

## Ledger track record per item (v21, 2026-12-08 ~22:31 Madrid)
- Ryan (22:28): "Do all of them now" (ideas A–E from the OliveProjects/maplestory-nx-portfolio review, IMPROVEMENTS.md). Front end only (`page.html`).
- Expanded ledger row now starts with "This item, all rows": N sold of M rows · avg buy · avg sold (qty-weighted) · total profit · avg days to sell (sale_date − date, whole days; "same day" if < 0.5). Rows matched by trimmed, case-insensitive item name from the existing `api/ledger` rows; existing values only.
- Tests: `.venv/bin/python v21shot.py preview/v21-after` (mocked api/*, real ledger payload read-only, SW blocked), WebKit + Chromium at 390 and 1440 px: all 4 tabs render, expand/collapse, + Log sheet open/close; only the known stray 404 in WebKit. Live check: `python3 livecheck.py <marker>` (prints only status codes; root 200 PIN login, token path 200). Backups `*.bak-v21`.

## Shop sort + profit-share bars (v22, ~22:33)
- Shop tab: sort buttons Profit / 7d trend / Qty (remembered in localStorage `ssort`; numeric trend sorts by value, text trends up > flat > down, ties by name). Each card gets a bar sized by |profit_total| and "N% of model profit" (share of positive profit_total). "Top 3 items are X% of the model profit" line when there are 5+ items. Plain sums of the feed's own numbers; no pricing. Backups `page.html.bak-v22`.

## Ledger flip-profit chart (v23, ~22:35)
- New card `#lchart` under the summary cards: inline SVG line of cumulative realized flip profit (sum of existing `profit` on rows tagged `flip`, dated by sale_date for sold rows else date). Range buttons Today (by time) / 7D (by day, last 7 days) / All (by day), each showing that range's total; choice kept in localStorage `lrange`. All = the Realized profit card. No library. Backups `page.html.bak-v23`.

## Eggbot model gain on held stock (v24, ~22:38)
- "Open stock at cost" card gets a line "Eggbot est. gain +X": the sum of `profit_total` from dr eggbot's `api/shop` snapshot (rows with a list price), tooltip says it's his model estimate, not a site calculation. Greyed with "stale" when the snapshot is older than 5 min (same rule as Shop); hidden when there is no snapshot. Ledger loads `api/shop` at most once a minute. Tested fresh and stale (`v21shot.py <prefix> chromium 1`). Backups `page.html.bak-v24`.

## Item icons (v25, ~22:41)
- `build_icons.py` (run by build_deploy.py) writes `icons.json`: icons from the box's own set `/workspace/maple/inventory/icons/<item_id>.png` (not from the reference repo) for ledger/shop names that map to exactly one item id (shop feed item_id, market.db `items` opened read-only, inventory scan rows marked confident). 19 of 95 names match (the set covers NX equips only; scrolls/throwing stars/etc. get no icon). Inlined into the page as data URIs (~24 KB), no new Worker route. Shown before the name on ledger rows and shop cards; no match = no icon. Re-run build_deploy.py to pick up new items. Backups `*.bak-v25`.

## Full item icon set on ledger and shop rows (v26, 2026-12-08 ~22:52 Madrid)
- Ryan (via Lead): "Find a way to help it get all the icons." / "Do it now when it sources all the icons."
- Source: maplestory.io, region **MCW** (MapleStory Classic World) v1.2: item list `https://maplestory.io/api/MCW/1.2/item`, icons `https://maplestory.io/api/MCW/1.2/item/<id>/icon` (≤ ~4.5 req/s). GMS (83/92/95/236) does NOT share Classic's item ids or icons for NX items (e.g. GMS "Starry Sky Blue Beanie" 1002342 is an olive beanie), so GMS was used only to read old scroll names. MCW `icon` is pixel-identical to the box's own icon set (19/19 overlap identical). Nothing from meso.watch/mesos.watch or the OliveProjects repo.
- Files: `/workspace/maple/inventory/icons-full/<item_id>.png` (85 PNGs, all verified real PNGs) + `map.json` (name → id, source URL, match rule, status). Contact sheet `preview/icons-full-sheet.png`.
- Coverage: **87 of 95** ledger + shop names have a confident icon. Not iconed (8): 5 bookkeeping rows (BANKROLL, RECONCILIATION ADJUSTMENT, Storage fee, Storage deposit fee, TRAINING FUND TRANSFER); ambiguous Dark Shadow Pants (1060059 male / 1061068 female); ambiguous Doros Robe (colour not in name); unresolved "Scroll for Helmet for Accuracy 10%" (old GMS 2040016 not in MCW). Tania Sword 1702146 has no icon on maplestory.io (404) → copied from the box's own `inventory/icons/1702146.png`.
- Wiring: inline, as in v25 (no Worker route, no auth changes). `build_icons.py` now builds `icons.json` from `icons-full/map.json` (status ok only), losslessly optimized PNGs; inlined into the page by build_deploy.py. icons.json 24 KB → 91 KB (base64); Worker 787 KB → 854 KB. page.html and worker/index.tpl.js unchanged from v25.
- Tests: `v21shot.py` mocked render, WebKit + Chromium at 390 and 1440 px: 4 tabs render, ledger expand/collapse, chart, Eggbot gain, + Log sheet, shop sort; 87 distinct ledger names with icons, all 4 shop cards with icons, 0 broken images; only the known stray WebKit 404. Live: root 200 PIN login (aramoflips + workers.dev), token path 200, live page has 87 icon entries. Backups `*.bak-v26`.

## Icons for the three flagged names (v27, 2026-12-08 ~22:58 Madrid)
- Ryan (22:54): "Pants male, doros is white and scrolls are lesser for 100%, intermediate for 60%, and greater for 10%".
- `icons-full/map.json` updated: Dark Shadow Pants → 1060059 (male); Doros Robe → 1050009 (White Doros Robe); "Scroll for Helmet for Accuracy 10%" → 2040002 (Hat Accuracy Scroll: Greater). Icons downloaded from maplestory.io MCW 1.2 (1060059 new; 1050009 and 2040002 already downloaded), all real PNGs. Backup `icons-full/map.json.bak-v27`.
- No other old-style "Scroll for …" names exist in the ledger or shop feed, so no other names changed.
- Coverage: **90 of 95** names have an icon. The remaining 5 are bookkeeping rows (BANKROLL, RECONCILIATION ADJUSTMENT, Storage fee, Storage deposit fee, TRAINING FUND TRANSFER).
- Wiring unchanged from v26 (inline via build_icons.py). Tests: `v21shot.py`, WebKit + Chromium at 390 and 1440 px: 4 tabs, expand/collapse, chart, + Log sheet, shop sort OK; all three target names show an icon; 0 broken images; only the known stray WebKit 404. Live: root 200 PIN login, token path 200, live page has 90 icon entries. Backups `*.bak-v27`.

## Data freshness warnings (v28, 2026-12-09 ~09:30 Madrid)
- Ryan approved items 7-10 at 09:21. Front end only (`page.html`); Worker template, login, switch, feeds untouched. Backups `*.bak-v28`.
- Header: under the "live · HH:MM:SS" clock a second line shows **"newest hit X ago"** (newest `at` in `api/hits`). Under 2 h it is grey, 2-6 h amber with a warning mark, 6 h+ red. "no hits yet" when the list is empty. If a poll fails the clock turns red: "offline · last data HH:MM".
- Ledger and Alerts: a status line at the top of each tab. Under 10 min since `synced_at` it is a small green dot, "Synced 4m ago". 10-30 min it becomes an amber box "Behind: Ledger last synced 14m ago. The box normally pushes every 5 min...". 30 min+ a red box "Out of date: ...". `synced_at` null gives a red "has not synced yet" box. Thresholds come from the box's 5-minute keep-fresh push (tabs_sync_loop.sh). The bars re-evaluate every 15 s.
- Sticky table headers and the Hits control column now follow the real top-bar height (`--tb`, set from JS), because the header is about 8 px taller.
- Tests: `v28shot.py` (mocked render; env HIT_AGE and SYNC_AGE to force amber/red) and `wr_shot.py` (local `wrangler dev` on port 8793 with throwaway keys in /tmp/wr28 and a local D1, seeded through /box/* with the throwaway box key), WebKit + Chromium at 390 and 1440 px, service worker blocked: all tabs render, no page errors. Screenshots `preview/v28-*`. Live: root 200 PIN login, workers.dev root 200 PIN login, token path 200 with the new markup.

## Ledger + Alerts phone readability (v29, 2026-12-09 ~09:35 Madrid)
- Front end only (`page.html`). Backups `*.bak-v29`. Kept everything from v19-v28 (summary cards, two-line rows, track record, chart, icons, est. gain, shop sort, freshness bars).
- Both tabs at 390 px: bigger type (row name 17 px, profit 19 px, meta 14 px, card labels 12-13 px), faint grey `#6c7885` raised to `#8693a0` for contrast, 44 px chips and selects, more spacing. Ledger rows get a coloured left stripe by status (sold green, listed blue, held amber). Item names wrap to two lines instead of being cut off. Helper footer text shortened to "Tap a row for details."
- Alerts at 390 px: each alert is a card with the name and the profit number (with %, LOSS or <3% badge under it) on the first line, badges under the name, roll rules only when there are some (the repeated "name, acc 4, luk 3..." tail is dropped on phones because the roll line shows it), and six stats (Cap, Resale today, Hits 7d, Bought, Ignored, Missed) in two rows of three. Summary cards are 2-up with the odd last one full width. The loss banner is now a collapsible list (closed on phones, open on desktop; state kept across refreshes). The Alerts sort select is dark like the Ledger one and **remembered in localStorage (`alertsSort`)**. Alerts footer text shortened.
- Desktop table layout unchanged (full names, same columns).
- Tests: `v28shot.py` mocked render and `wr_shot.py` (local `wrangler dev`, throwaway keys, local D1), WebKit + Chromium at 390 and 1440, service worker blocked: no page errors; sort persists across reload, loss banner toggle survives re-render. Screenshots `preview/v29-after-*-phone-ledger.png`, `-ledger-rows.png`, `-alerts.png`, `-alerts-cards.png`. Live: root 200 PIN login, token path 200 with new markup.

## Notification UX (v30, 2026-12-09 ~09:40 Madrid)
- Ryan approved the push-text explanation (09:21). Front end only (`page.html`): **push sending, VAPID, `sw.js` and the notification text are unchanged.** Backups `*.bak-v30`.
- The push bar (Hits tab, inside the phone's switch panel) now shows a clear state pill: **ON / OFF / Blocked / Needs the Home Screen app / Not supported**. Before asking permission it explains what a notification says: one per new hit with item, price, channel + room (ch12r3 = channel 12, room 3) and seller; only while the alert switch is ON; tap opens that hit's card; plus a sample notification preview ("Blue Arten / 119,999 mesos · ch12r3 · SellerName"). Under the button: "Your phone will ask for permission. Choose Allow. You can turn this off here any time." In the ON, Blocked and Home Screen states the same explanation sits in a collapsed "What a notification says".
- ON state: "Send test alert" (shows Sending…, then Sent / Failed, re-enabled after 6 s) and "Turn off on this phone". Amber note when phone alerts are ON but the master switch is OFF. Blocked state keeps the iPhone / browser path to re-allow. iPhone not on Home Screen gets four numbered steps.
- Robustness: waiting for the service worker is capped at 4 s so the bar can never stay blank.
- Item 8's other idea (notification image/text change) stays out: locked, and iOS ignores notification images.
- Tests: `v30shot.py` (stubbed ServiceWorker/Push/Notification so all five states render; Enable click goes OFF to ON; test button; switch-OFF note), WebKit + Chromium at 390 and 1440, no page errors; `wr_shot.py` on local wrangler dev; `v28shot.py` regression (4 tabs, sheet, chart, icons, shop sort OK). Screenshots `preview/v30-after-*-push-*.png`. Live: root 200 PIN login, token path 200 with new markup. No test push was sent live.

## Open reading, PIN-gated writes (v31, 2026-12-09 ~16:55 Madrid)
- Ryan: "i want complete readability with no editiability" (one-time exception to the Wed-run rule, approved 16:44; paid credits approved 16:47). Files: `worker/index.tpl.js`, `page.html`; backups `*.bak-v31` (also `worker/index.js.bak-v31`, `deploy_cf.js.bak-v31` = exact v30 build, and `HOSTING.md.bak-v31`).
- Worker: `fetch` now wraps `handle()` and sets `X-Robots-Tag: noindex, nofollow` on every response. New: `GET /robots.txt` (`Disallow: /`), `GET /login` (the existing login form), `GET /api/me` (`{unlocked}`). At the root and `/t/<token>/`, GET/HEAD are open to anyone; any other method needs the `__Host-ms` PIN session cookie or gets 401 `login_required`. The ON press still asks for the PIN as before. POST /login, the cookie, the PIN record and lockouts are unchanged. A first PIN can no longer be set through `/api/pin` without a session (a PIN already exists live).
- Page: `<body class="ro">` until `api/me` says unlocked; read-only mode hides hit buttons, + Log, the switch buttons, PIN box, push bar and Undo; shows "Unlock with PIN" (header + switch panel) linking to `/login`. Meta robots `noindex,nofollow` was already there.

| Route | Methods | Class | Guard (v31) |
|---|---|---|---|
| `/`, `/sw.js`, `/manifest.webmanifest`, icons, `/robots.txt`, `/login` (GET) | GET | read | open |
| `/api/hits`, `/api/ledger`, `/api/alerts`, `/api/shop`, `/api/manual` (GET), `/api/vapid`, `/api/me` | GET | read | open (root + token path) |
| `/api/switch` | POST | write | PIN session (+ PIN again for ON) |
| `/api/tap` | POST | write | PIN session |
| `/api/manual`, `/api/manual/undo` | POST | write | PIN session |
| `/api/subscribe`, `/api/unsubscribe`, `/api/testpush` | POST | write | PIN session |
| `/api/pin` | POST | write | PIN session + old PIN |
| any other non-GET on page routes | PUT/PATCH/DELETE/POST | write | PIN session (401) |
| `/login`, `/logout` | POST | auth | unchanged (lockouts 5/IP, 20 global, 15 min) |
| `/api/alert-switch`, `/api/alert-switch/ack` | GET/POST | machine | switch bearer secret, unchanged |
| `/box/*` | GET/POST | machine | box bearer key, unchanged |
| `/hook/<secret>`, `/api/webhooks/<id>/<secret>` | POST | machine ingest | ingest secret, unchanged |

- Tests (local `wrangler dev`, throwaway token/keys/PIN/D1 in /tmp/wr31, deleted): all reads 200 without a session at root + token path; 9 write routes + PUT/PATCH/DELETE all 401 at both paths, local D1 byte-identical before/after; after unlock with the throwaway PIN: switch off/on, tap, + Log entry + undo, subscribe/unsubscribe all 200 and `api/me` true; 5 wrong PINs 403 then 429 lockout (right PIN also 429 while locked); noindex header on every response incl. /box, meta tag, robots.txt. Playwright WebKit + Chromium at 390 and 1440, SW blocked: Hits/Ledger/Shop/Alerts populated, chart present, write controls hidden, unlock link shown, no page errors; Chromium unlock through the form removes read-only mode.
- Live (no session, empty `{}` bodies, status codes only): root and token path GET / 200 with page + meta; /api/hits, ledger, alerts, shop 200 with data; POST switch/tap/manual/manual-undo/subscribe/unsubscribe/testpush/pin and DELETE /api/hits all 401 at both paths; robots.txt 200; X-Robots-Tag `noindex, nofollow` everywhere; /api/alert-switch without bearer 404 (unchanged).
- **Rollback to v30 (one command):** run `deploy_cf.js.bak-v31` through the Cloudflare connector `execute` (code = `$file:/workspace/maple/hits-page/deploy_cf.js.bak-v31`, account 699dcf6f869a779443856b6f4b0cd0bd). It is the exact v30 build (schema statements are idempotent). Then restore sources: `for f in page.html worker/index.tpl.js worker/index.js deploy_cf.js; do cp -p $f.bak-v31 $f; done`. No D1 changes to undo.

## All-models review, front end (v32, 2026-12-09 ~17:12 Madrid)
- Ryan, relayed by Lead at 17:06: "Build all 10 now on the $20 credits". `page.html` only (Worker, login, PIN gate, switch, feeds, push untouched). Backups `*.bak-v32` (`deploy_cf.js.bak-v32` / `worker/index.js.bak-v32` = exact v31 build).
- M1 hit cards show the matching alert's stored "Profit at cap ±X (Y%) · resale today Z · profit check ..." from open `GET api/alerts` (matched by `alert_id`, refreshed every 60 s while polling; LOSS / <3% colours as on Alerts). Push-only hits (no alert id) show nothing. Nothing computed.
- M2 header chip "🔒 Read-only · Unlock" (44 px, links to `/login`); on phones a thin "Read-only view. Unlock with PIN…" line under the tabs. Labels only.
- M4 Shop card: red "no profit at list" badge when the stored `profit_total` ≤ 0 (needs a list price).
- M5 "estimate" tag on "Eggbot est. gain" and Shop "Total profit (model)"; stale est. gain says "stale · Xh old" (no 55% fade). Ledger summary cards toggle compact/exact on tap, click, Enter or Space (`aria-pressed`); no ellipsis on `.lc .v`.
- M6 Decided hits in a closed `<details id="decd">` "Decided (N)"; open state in localStorage `decOpen` (set only by a click on the summary); opened automatically when a notification link targets a decided hit.
- M7 Ledger search box `#lq` (16 px) filters by item name, combined with the status chips / Flips only; "Show all rows" clears it.
- M8 Header: the ticking "live · HH:MM:SS" is gone; `#sync` shows only "offline · last data HH:MM" on a failed poll. "newest hit X ago" stays with its colour levels.
- M9 Undecided hit ages amber at 30 min, red at 2 h (card head and grouped sub-hits).
- M10 `.chips button`, `.ltools button` (Shop sort) and `.undo.sm2` are 44 px; desktop Ledger sort headers are `tabindex=0 role=button` with Enter/Space sorting (focus kept).
- Tests (`v32work/test_local.py`, local `wrangler dev` port 8832, throwaway token/box key/D1 in /tmp/wr32, deleted afterwards; no PIN used): all reads 200 at root + token path with noindex header and meta, `api/me` false; POST switch/tap/manual/manual-undo/subscribe/unsubscribe/testpush/pin and DELETE/PUT/PATCH all 401 at both paths; robots.txt 200. WebKit + Chromium at 390 and 1440, SW blocked: no page errors; 3 profit-at-cap lines (ok / <3% / LOSS) + none for push-only; 1 amber + 1 red age; Decided closed then opens on click and is remembered; search 229→3→229 rows; exact toggle by click and Enter; desktop keyboard sort sets aria-sort; shop badge on the 0-profit row; estimate tags; sort buttons 44 px. Screenshots `preview/v32-local-*`.
- Live (no session, status codes only): root + token path GET / 200 with the new markup and meta noindex; api/hits, ledger, alerts, shop 200 with data; POST {} /api/tap and /api/switch 401; X-Robots-Tag `noindex, nofollow`; robots.txt 200.

## Item icons in one cached file (v33, 2026-12-09 ~17:16 Madrid)
- M3. Files `build_deploy.py`, `worker/index.tpl.js`, `page.html`; backups `*.bak-v33` (`deploy_cf.js.bak-v33` / `worker/index.js.bak-v33` = exact v32 build).
- `build_deploy.py` turns `icons.json` (90 names, 68 unique PNG data URIs) into one stylesheet: `span.ic{display:inline-block}` + `.iN{background-image:url(data:…)}`, path `/i/icons-<sha256[:12]>.css` (new hash whenever an icon changes, so no stale icons). The page gets only a name → index map and a non-blocking `<link rel=stylesheet media=print onload>`; `icon()` emits `<span class="ic iN">`. `.ic` is `display:none` in the page, so if the asset fails the icons just disappear.
- Worker: new top-level public route, GET/HEAD only, exact hashed path: `text/css`, `cache-control: public, max-age=31536000, immutable`, plus the global X-Robots-Tag. No data, no auth involved; any other method or path falls through (POST → 404). Nothing else in the Worker changed.
- Size: page 207 KB → 116 KB raw, ~86 KB → ~35.5 KB gzip on every (no-store) load; the 71 KB icon file is fetched once and cached.
- Tests: same local run as v32 plus the asset (200, text/css, immutable, noindex; POST 404; page has 0 data URIs); 227 ledger icons visible in all four engine/size runs; no page errors. Screenshots `preview/v33-local-*` (phone: `preview/v33-local-webkit-phone-hits.png`, `-ledger.png`, `-shop.png`).
- Live (no session): root + token path 200 with data; POST {} tap/switch 401; X-Robots-Tag present; icon asset 200 at aramoflips.com and workers.dev. Note: for ~20 s after the upload some edges still served v32.
- Old helper scripts that splice `icons.json` into `page.html` themselves (`hive_shots.py`, `v28shot.py`) will no longer show icons; use `build_deploy.py` + wrangler dev instead.

**Rollback**
- v33 → v32: run `deploy_cf.js.bak-v33` through the Cloudflare connector `execute` (code = `$file:/workspace/maple/hits-page/deploy_cf.js.bak-v33`, account 699dcf6f869a779443856b6f4b0cd0bd), then `for f in page.html worker/index.tpl.js worker/index.js build_deploy.py deploy_cf.js; do cp -p $f.bak-v33 $f; done`.
- v33 → v31: same with `deploy_cf.js.bak-v32`, then `for f in page.html worker/index.tpl.js worker/index.js build_deploy.py deploy_cf.js; do cp -p $f.bak-v32 $f; done`. No D1 changes to undo in either.
