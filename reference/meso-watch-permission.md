# meso.watch (MesoWatch): written permission

meso.watch is a separate site from mesos.watch (our paid data provider). Its terms (last updated Nov 22, 2026) forbid any
script, crawler or AI system from collecting its data, unless MesoWatch gives written permission.

## The permission (email to Ryan, Dec 11, 2026, 5:07 AM, from Grant Postma, grant@meso.watch)
- Allowed, "for your personal Windia AI analyst":
  - the public read-only API: /api/v1/search and /api/v1/item/:slug
  - the MCP server: https://meso.watch/mcp
  - `Accept: text/markdown` item and market pages (4-hour delayed aggregate snapshots)
- Rate limit 60 requests/min. Docs: https://meso.watch/llms.txt
- Off limits: /data/ (per the terms and robots.txt). Never request it.
- He asked to be told about issues, rate-limit friction or missing fields.
- Screenshot of the email was given in chat by Ryan; the original is in Ryan's Gmail.

## Limits we keep
- Ryan's own promises in his request (Nov 29, 2026): for his own play only, "nothing public, sold or shared"; one fetch an
  hour or less; credit MesoWatch wherever the data is referred to; never republish, redistribute, resell or train on it.
- Personal use for Aramo's analysis only. Not covered: republishing meso.watch prices on aramoflips.com (which anyone with the
  link can read), reselling, or training. Ask Grant before showing their numbers on the site.
- Never get around their bot checks, rate limits or blocks (terms section 2). If a request is challenged, stop and ask Grant.
- Their data is read from public video and 4 hours delayed: use it as a second opinion and for items mesos.watch lacks,
  not for live alert decisions.

## Status (Dec 11, 2026, ~11:15 UTC)
- llms.txt and robots.txt load. The API, MCP and markdown pages all return HTTP 403 with a Cloudflare "Just a moment..."
  challenge to a plain script (from Ryan's Mac, user agent "aramo-analyst/1.0 (personal)"). Not bypassed. Needs Grant to
  allow our client (e.g. a skip rule for /api/v1, /mcp and markdown requests, or a key).
- Dec 11, 2026: reply sent to Grant (same thread) asking him to let "aramo-analyst/1.0 (personal)" past the bot check. Awaiting answer.
