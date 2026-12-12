# aramoflips.com site code

`worker/index.js` is the live Worker (`maple-hits-relay`). The box's build script (build_deploy.py) was not in the handoff,
so changes are made as patch scripts against the previous live code:

- `patch_v34.py`: v34 hit cards (Dec 10, 2026). Input: handoff/maple/hits-page/worker/index.js (= live v33, sha256 c0bde143...).
  Output: worker/index.js (sha256 bf8d43ec...) and worker/patch_v34.spec.json (the exact replacements).

Deploy route (the connector can't take a 860 KB upload from the Mac): inside the Cloudflare connector's execute, read the live
script, apply the spec's replacements, check the sha256 equals the local build, upload with `keep_bindings`
["plain_text","secret_text","d1"]. Test first on a throwaway Worker + D1 copy (deleted after).

v34 live: version 58a48bbc-2982-4aa4-ae6a-6b3a6dfb986a. Roll back: deploy version f906e9c7-a48f-43a9-9c37-28b57918d6e4.

## v34 hit card
- Big CH / FM ROOM, then the real Free Market room map with the seller's dot (x/y from that alert's mesos.watch card;
  same room bounds and 24-unit lift as mesos.watch's own minimap), seller and shop title, big item icon + name + qty badge,
  small price, "% vs the usual" (mesos.watch's 7-day typical, from the card), small stats/slots, est. profit each
  (alert's resale today - 3% fee - price; alert matched by id, else by item id + its stat rules; no match = no number).
- api/hits gains `card` {x,y,t,q,u,l,s}, decoded from the stored card URL with type checks. No D1 change.
- Room maps and item icons load in the browser from mesos.watch (it returns 403 to Cloudflare's servers, so the Worker can't cache them).
- Hits from before Dec 10 have no card data: no map, everything else shows.

## v35 Plays + Status tabs (Dec 10, 2026)
- `patch_v35.py` builds v35 from the committed v34 (git de26341). Output: worker/index.js (sha256 20f45c41...),
  worker/patch_v35.spec.json, worker/patch_v35.flat.json (replacements on the encoded script, used by the in-connector deploy).
- Live: version ae478fc6-6a70-4f6c-91a4-c6b79b6b882b. Roll back: deploy version 58a48bbc-2982-4aa4-ae6a-6b3a6dfb986a (v34).
- New binding FEED_HASH (plain_text): SHA-256 of the server's feed.secret. It opens POST /box/plays and /box/status only.
  BOX_HASH is unchanged because the old box still pushes the Ledger, Alerts and Shop tabs with it.
- Feeds: the server's `aramo-feeds.timer` runs site-feeds/push_feeds.py every 2 min (status every run; plays when
  site-feeds/plays.json changes, and hourly). plays.json comes from analysis/build_plays.py. Stored in D1 kv tab_plays / tab_status.
- Status verdict "usable for alerts" = fresh post-patch listings (<15 min, mesos.watch's own seen_at) + collector answering +
  relay connected + server report < 10 min old.

## v36 Bankroll + Scrolling tabs (Dec 10, 2026)
- `patch_v36.py` builds v36 from v35 (git a9406f6). Two passes: the main changes, then a second pass added after the first
  test copy (read-only hides edit controls; reserve wording). Output sha256 cf228397...; patch_v36.flat.json = all replacements.
- Live: version 0afca48f-b585-4ebd-a38e-aaa7bcdcecd7. Roll back: deploy ae478fc6-6a70-4f6c-91a4-c6b79b6b882b (v35).
  The new D1 tables (v36_schema.sql) and kv 'bankroll' are harmless to v35, so a rollback needs no database change.
- Bank tab: deployable = confirmed cash − reserve − budget left on active scroll jobs. Cash/reserve edits need the PIN session,
  keep the last 50 changes (kv 'bankroll'.history). Seeded with the Dec 9 21:20 CET in-game reconcile (10,488,345) and the
  provisional 2.5M reserve. Items at cost come from the ledger tab feed (tag flip, held/listed).
- Scroll tab: scroll_jobs / scroll_steps. A job starts from a Plays scroll card (plan, gains, scroll prices filled in) or by hand.
  Undo marks the last step void (kept, struck through). Closed jobs refuse changes. Shows passes vs the assumed rates.
- Tested on a throwaway Worker + D1 (aramo-v36-test, deleted): API with a test session, read-only view at 375px.

## v37 global hold, exposure, notices (Dec 10, 2026)
- `patch_v37.py` builds v37 from v36 (git 111c9db). Live code version 54262161; then 9d151af1 (same code, BOX_HASH and
  SWITCH_HASH rotated to the server's new secrets). Roll back code: deploy 0afca48f (v36), but note it carries the OLD hashes,
  so the server jobs would be refused until the hashes are set again.
- Hold: kv 'hold' (Ryan, POST /api/hold, PIN) + automatic on unusable data (no report 10 min, no post-patch listings, newest
  listing > 15 min, collector not answering). Checked in gateOpen at send time; returned by /api/alert-switch and /api/status.
- Exposure: hit card line + push text "you hold N" from open flip rows of the same item. No limit applied.
- POST /box/notice (feed secret): one push per key per 6 h, not switch-gated (system notices only).

## v38 Plays sorting (Dec 10, 2026)
- `patch_v38.py` builds v38 from v37 (git 90c0417). Page-only. Live version 18ef7c66; roll back to 9d151af1 (v37 with the
  rotated hashes, safe for the server jobs).
- Sort: best first (old grouped order), profit avg, low case, return, cash needed, loss chance; direction button; works inside
  every filter; UNKNOWN values always last; choice kept per device (localStorage ps/pd). Cash and loss default to low-first.

## v39 (Dec 10, 2026): Scroll form item search
- Typing in "Start a scroll job" → Item lists matching equipment; picking one fills stat, usual clean roll, slots and L/I/G gains (same gains as the scroll analysis). Paid/Budget stay blank; pre-patch usual price shown as a hint.
- Item list: site/data/equip.json (1,218 equips, from equip_rolls + equip_roll_stats). Pushed with POST /box/equip (box password only), stored in kv "equip", served at GET /api/equip (public game data, cached 1 day).
- Built by site/patch_v39.py from v38 (423ad9e). Live version e69fa165; rollback is 18ef7c66 (v38).
- v40 (Dec 10, 2026): "Reset all fields" button; "Gain L / I / G" renamed "Points per pass (L / I / G)" with a one-line explanation. Built by site/patch_v40.py from v39 (c97588a). Live version 7bcff667; rollback is e69fa165 (v39).
- v41 (Dec 10, 2026): Ledger "+ Log": Buy item search (ledger items first, then 1,823 mesos.watch names from site/data/items.json, pushed with POST /box/itemlist, served at GET /api/itemlist); picking shows last paid and pre-patch usual price as a hint. New Status entry (Held / Listed / Used up; sold rows refused) written by bridge -> ledger.set_status. "Reset fields" button. Built by site/patch_v41.py from v40 (0ba82b3). Live 13dc7370; rollback 7bcff667 (v40).
- v42 (Dec 10, 2026): hold bar link now "Open the Status tab" (white, underlined) and actually switches tabs; any #tab link switches tabs via a hashchange listener; unstyled links get light blue. Built by site/patch_v42.py from v41 (13ead95). Live 8dedaf65; rollback 13dc7370 (v41).
- v43 (Dec 10, 2026): status changes moved onto the ledger row: tap a row, "Change status" buttons Held / Listed / Used up queue a status entry (90 s Undo); "Sold…" opens Sell with the row picked. Status removed from the + Log types. Built by site/patch_v43.py from v42 (bbab73c). Live b6a54b12; rollback 8dedaf65 (v42).
- v44 (Dec 10, 2026, deployed 18:11 UTC): ledger Undo window 90 s -> 15 s (MANUAL_UNDO_S). Built by site/patch_v44.py from v43 (3ed6733). Live c5e3e268; rollback b6a54b12 (v43).
- v45 (Dec 10): review fixes. Alerts: no-resale alerts shown as UNKNOWN, not "no profit"; readable profit-check time. Ledger: per-row sale fee, row count in "This item", "set by you" on hand-set status. Live c700905d; rollback to v44 c5e3e268.
- v46 (Dec 10, 2026, deployed 21:27 UTC): Alerts tab shows the alert guard: a "guard 228k" / "guard: held" badge per alert and the guard's reason under it, with "watch-only: not applied" while the guard is watch-only. Rows without guard data show nothing new. Built by site/patch_v46.py from v45 (4ffc355). Throwaway upload aramo-v46-test passed and was deleted. Live 1e2d6aaa; rollback c700905d (v45).
- v47 (Dec 11, 2026): the PIN is the first roadblock. Without the session cookie the site shows only the PIN sign-in form; every /api read or write answers 401. Open (no data): sw.js, manifest, app icons, item-icon CSS, robots.txt; server routes keep their own secrets. Page reloads into sign-in on a 401. Built by site/patch_v47.py from v46 (6c3cdfa). Live c9530866; rollback 1e2d6aaa (v46). Checked live: / shows only the PIN form, 7 API reads and a write without session all 401, sync and guard pushes still land.
- v48 (Dec 11, 2026): PIN sign-ins last 30 days (was 1 year); cookies issued under the 1-year rule are refused, so every device asks for the PIN once more. Built by site/patch_v48.py from v47 (6cf5795). Live bbb89727; rollback c9530866 (v47). Checked: no cookie and a forged cookie both get 401; shop feed pushed 14 s before the check.

v49 live (Dec 11, 2026 23:20 UTC): version e62c0b37-0c97-420e-8d31-d57398521394, sha256 e4cc4a61…. Train tab: editable leveling
route (every edit is a new version in training_routes) and a speedrun timer (runs in training_runs, hidden runs marked void).
Tables from site/v49_schema.sql; route '1-10' v1 seeded from site/v49_seed.json. Roll back: deploy bbb89727 (v48); the tables
can stay. Tested on a local copy at phone size: start/split/undo/skip/reset/finish, PB and best-segment marks, a run surviving a
reload, and the editor (add, move, note-only steps, duplicate-name check, new version). Not tested live: a real run with the PIN.

- v50 (Dec 12, 2026): one PIN at the door. A signed-in session turns alerts ON without asking again; the page no longer starts read-only; changing the PIN still needs the old PIN ("Change PIN" link under the switch). Train tab: a run walks the route step by step with one Done button; finishing a checkpoint step records the split by itself; the route's last step must be a checkpoint. Route '1-10' v2 (52 steps, 5 checkpoints) from site/v50_route.json. Built by site/patch_v50.py from v49 (35e5eba). Live fa7e671d; rollback e62c0b37 (v49). Checked: / shows only the PIN form; /api/training and /api/switch without a session get 401.
- v51 (Dec 12, 2026): Alerts tab gets an "Alerts | Changes" switch. Changes = the server's log of every limit move, pause/clear, hold and On/Off with its reason (newest 150), from `data.changes` in the alerts sync. Alerts show a flip / scroll play badge and "also fits a ... play" when they catch a current play's exact starting copy. Page only. Built by site/patch_v51.py from v50 (896a52f). Live 83c6342d; rollback fa7e671d (v50). Checked: 62 changes synced; / shows only the PIN form; /api/alerts without a session gets 401.
