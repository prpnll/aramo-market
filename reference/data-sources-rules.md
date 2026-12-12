# Rules for third-party MapleStory Classic sites

## metaroad.gg (checked Dec 11, 2026; terms last updated Oct 28, 2026)
- What it has for MSC: guides, news and patch notes, a database (items/mobs), calculators and simulators (scroll, EXP,
  accuracy, crafting, crate), a grind tracker, rankings and metrics (best EXP/meso maps). No Free Market price data and
  no public API or data export found.
- Terms §5: no bots or scrapers "without permission", and no collecting, compiling, copying or redistributing data
  "by automated or manual means and without our prior written permission, in order to build, enrich or publish a
  database, product or service" (includes rankings, grind stats, sessions, community data).
- robots.txt: pages allowed for search/AI-citation bots, but /api/, /_next/*.json and the translated /database/ pages are
  disallowed.
- So: reading pages in a browser is fine. Feeding their data into our analyst, the plays or the site needs written
  permission from metaroad.gg@gmail.com (or their Discord).
- Dec 11, 2026: Ryan's request sent to metaroad.gg@gmail.com (automated reading of database and patch notes, API/export,
  use in analysis, showing credited excerpts inside the PIN-locked site, linking/embedding tools). Promised: nothing public,
  no resale, no training, no competing database, once a day or less. Awaiting answer; nothing pulled until then.

## Nexon's rules on using bot-gathered market data (checked Dec 11, 2026)

Source read: Nexon America Terms of Service, effective Aug 13 2025 (playersupport.nexon.com, article 39101432187156), section V Code of Conduct. It covers Nexon's PC games, so MapleStory Classic World is assumed covered; no Classic World-specific supplement was found (UNKNOWN whether one exists; looked at Nexon support search results and the MapleStory support site).

- Forbidden for the player themself: bots, macros, robot play, third-party software that changes the game or does tasks for you; any robot, spider or manual/automatic process that retrieves, indexes or data-mines the Services or their content; data-mining utilities that read information the game generates; account sales.
- No clause about association, accomplices, or using/benefiting from data someone else gathered. The only "facilitate or promote" wording is about posted content (illegal content, piracy etc.), not data use.
- Nexon keeps broad discretion: conduct is judged "in Nexon's sole discretion", and accounts can be suspended on a reasonable belief of a breach.
- Conclusion: buying mesos.watch or meso.watch data is not named as a breach; the people running the scanners carry the rule-breaking. Residual risk is UNKNOWN but low (no reported bans for using price sites found). Our own collector calls mesos.watch's API, never Nexon's servers or game client.

## Source decision (Ryan, Dec 11, 2026)

Use mesos.watch AND meso.watch together. Different collection methods (scanner bots vs player-shared recordings), same market; more coverage makes the product better and keeps prices flowing if one goes dark. meso.watch joins once Grant clears the bot check, within Ryan's promises (personal use, nothing public, at most one fetch an hour, credit MesoWatch).

## meowdb.com / NiaMeowDB (checked Dec 12, 2026)
- robots.txt blocks AI training crawlers and asks tools to get permission first (contact@meowdb.com, subject "Permission request: "; the
  project must be live and credit NiaDB). Approved tools: one request per 10 s. One item page was loaded while checking; nothing else pulled.
- The server's `equip_rolls` table (from the old setup, Nov 2026) came from meowdb. Whether permission was given then: UNKNOWN.
- Its reuse page (meowdb.com/reuse) wants exactly four lines: project name, live URL, what it does, User-Agent. The project must be
  viewable, with a NiaDB credit linked to meowdb.com. aramoflips.com shows only a PIN page, so it needs a public page first.

## metacw.com / MetaCW (checked Dec 12, 2026)
- Market and item database. Item and price pages carry no trade-once information (checked Mystery Hair Coupon, Man's Shirts, Soft
  Chocolate Fondue Scepter). robots.txt blocks /api/ and /search. No automated pulls set up.
