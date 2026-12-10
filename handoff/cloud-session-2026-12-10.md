# Handoff from the cloud session, Dec 10 2026 (about 13:20 UTC)

Ryan moved work back to a local Claude Code session on the Mac, because a cloud session needs a permission prompt for every command run on the laptop.

## Checked today
- Server `aramo` (146.190.27.134): `aramo-collector` and `aramo-relay` active at 13:19 UTC.
- Collector's last API call 13:11:46 UTC, HTTP 200, 0 new rows. 13,536 of 18,000 calls left today.
- Newest listing in the server's market.db: **Dec 9 15:00:25 UTC**. mesos.watch has still published no post-patch data; nothing is wrong on our side.
- Keychain token works (`zsh scripts/check_mesos_token.sh`): Tycoon, 3,666 of 5,000 monthly alert credits.
- Site D1 (via the Cloudflare connector): master switch OFF; newest hit Dec 8; 0 taps; 2 push subscriptions; tabs last synced 10:12 UTC, shop feed 10:14 UTC.

## Corrections
- The "Dec 9 site review items" (synced-ago marker, estimate vs profit labels, bigger bought/missed/ignored buttons) are ALREADY LIVE in the Worker (v28 data freshness, "Est." badges, "after 3% fee" labels, 44px buttons). Do not redo them.

## Permissions
- Allow rules for `ssh aramo *`, the token check script and `grep *` were added to `.claude/settings.local.json` and `~/.claude/settings.json`. They apply to local sessions; cloud sessions prompted regardless.

## Cloud leftovers (Ryan to clean up)
- The cloud environment "Default" holds an api.mesos.watch network secret that is INVALID (mistyped). Delete it in the environment's settings.
- The mesos.watch allowed host was removed from that environment by Claude.
- The cloud session can be archived from claude.ai/code.

## Still open
1. When post-patch listings appear: verify seen times, re-run the scroll scan on post-patch prices only, reset the lucky-roll caps (alerts 11517–11525, off), report to Ryan.
2. Trade-window fee 3% or 5%: Ryan to note on his next trade.
3. Glove-scroll shop purchase limit at Ben's shop: Ryan to check in game.
4. Reserve (2.5M, provisional): revisit with post-patch prices.
5. Notion "all-in-one SOP" page: unread (download failed).
6. Old Cloudflare Developer Platform connector: removal not confirmed.
