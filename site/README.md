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
