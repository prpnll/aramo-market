# MSCW Knowledge Base — index

- **Project:** Aramo · **World:** Windia (also Zenith exists) · **Game:** Global MapleStory Classic World (MSCW)
- **Last updated:** 2026-12-06 10:05 CET (weekly deep sweep; earlier: 2026-11-29 09:59 CET) (Europe/Berlin, UTC+1) · **Build:** v0.4 (expansion chunk 3) + later additions — see `changelog.md`
- **Maintainer:** KB builder bot. Other bots: grep, don't edit others' sections; append to `gaps.md` / `changelog.md`.

## Conventions (read before grepping)
- Every fact line carries a tag: `[OFFICIAL]` = Nexon post/CMS; `[COMMUNITY]` = fan site, wiki, DB, Reddit, guide; `[VERIFIED: first-hand …, date]` = observed directly by the team (e.g. Ryan's in-game window).
- Source refs are `S:<id>` keys defined in `sources.md` (URL, publish date, accessed date, reliability). Inline URLs appear where useful.
- `CONFLICT:` marks sources that disagree. `UNVERIFIED:` / `unknown / to verify` marks gaps. Nothing is invented.
- All times converted to **CET (UTC+1)** unless marked UTC. Accessed date for all v0.1 entries: **2026-11-26**.
- **No prices in this KB.** Market prices live in `/workspace/maple/data/market.db` (Market Collector) and Historian/Flip Scout files. This KB records rules, rates, dates, stats.
- Banned sources: meso.watch (never). mesos.watch is the Market Collector's provider; this KB does not call it.
- Grep tips: `rg -n "\[OFFICIAL\]" knowledge/`, `rg -n "CONFLICT" knowledge/`, `rg -n "unknown / to verify" knowledge/`.

## Folders (status: ✅ v0.1 content · 🟡 stub/partial · ⬜ empty, planned)
| Folder | Status | What goes here | Key files |
|---|---|---|---|
| `market-mechanics/` | ✅ | FM rooms, store permits, fees, hired merchants, trade locks, untradable/account-bound rules, Debt System, money-method mechanics, second-account / shop-mule rules (locks, permits, ToS, shop uptime) | `free-market-and-stores.md`, `trading-restrictions.md`, `money-methods-mechanics.md`, `second-account-shop.md` |
| `cash-shop/` | ✅ | Live rotation, Nexon probability tables, rotation history, Aurora stamps, permits/packs | `current-rotation.md`, `probability-tables.md`, `rotation-history.md` |
| `classes/` | ✅ | All 1st/2nd-job branches (no Pirate in MSCW; 3rd job not in game); job advancement (NPCs, tests, HP/MP, SP/AP); Thief/Assassin SP & AP orders | `job-advancement.md`, `thief-sp-ap-builds.md`, `warrior.md`, `magician.md`, `bowman.md`, `thief-assassin.md`, `thief-bandit.md`, `stats-ap-sp.md` |
| `training/` | 🟡 | Spots by level; v0.1 = Assassin Lv 38–70 | `assassin-38-70.md` |
| `scrolls/` | ✅ | 4-tier system, all 208 scrolls with rates, sources, NPC/citizenship/craft | `scroll-system.md`, `scroll-list-full.md`, `glove-scrolling-ev.md` (Steel Pow glove-scroll EV model, provisional prices), `scrolling-audit-facts-2026-12-09.md` (audit facts sheet: tiers, boom, slots, rolls, fees) |
| `items/` | 🟡 | Merch equips (metacw top 7, thief claws/daggers/armor, other classes) with ranges, grades, drops, scroll plans | `equips-merch-by-slot.md`, `equip-rolls-and-thief-gear.md` |
| `events/` | ✅ | Patch/maintenance timeline (newest first), live & upcoming events | `patch-timeline.md`, `current-events.md` |
| `version-differences/` | 🟡 | MSCW vs v62/v83 vs modern GMS | `mscw-vs-other-versions.md` |
| `maps-mobs-drops/` | 🟡 | Training maps Lv 1–70 (player-logged EXP/hr), EXP curve, notable drops, Forgotten Hollow | `training-by-level.md`, `notable-drops.md`, `forgotten-hollow.md` |
| `quests/` | 🟡 | Caretaker's Ledger, jump quests, FH chains, Nov 17 quests | `README.md` |
| `party-quests/` | 🟡 | KPQ, Moon Bunny PQ (ends Dec 10 00:59 CET) | `README.md` |
| `bosses/` | 🟡 | Rotten/Zombie Mushmom, Jr. Balrog, Mushmom, King Slime, minor | `README.md` |
| `potions-npc-shops/` | ✅ | Potions, all 43 NPC shops, citizenship grades and shops | `README.md`, `npc-shops-full.md`, `citizenship.md` |
| `crafting/` | ✅ | Rules, catalysts, all 376 recipes Lv 1–9, Weaponcrafting Lv 7→9 leveling brief (EXP table, routes, tricks) | `README.md`, `recipes-lv1-9.md`, `weaponcrafting-leveling.md` |
| `pets/` | ✅ | Availability, looting, auto-pot, commands, food | `README.md` |
| `economy/` | 🟡 | Meso sinks/faucets, NX↔meso, RMT/Debt, inflation (started 2026-12-06: guild fee, New Year shop) | `README.md` |
| `community/` | 🟡 | Slang, meta debates, exploits and scams | `slang.md`, `meta-debates.md`, `bugs-exploits-scams.md` |
| `_raw/nexon/` | — | Plain-text copies of official Nexon CMS posts fetched 2026-11-26 (`<id>.txt`, `gp_<id>.txt`) for grep/verification | — |

## Top-level files
- `sources.md` — every source with reliability notes and IDs.
- `gaps.md` — running list of missing/unverified items, by topic.
- `changelog.md` — dated build log.

## Related team files (referenced, not copied)
- NX outlook (crate EV, rotation analogs): `/workspace/maple/outlook/nx-outlook-2026-11-26.md`
- Historian crate analysis: `/workspace/maple/historian/nx-crate-patterns.md`, `/workspace/maple/historian/bf-crate-verdict.md`, `/workspace/maple/historian/nx/tables.md`
- News Analyst timeline (machine-readable, affected items): `/workspace/maple/news/timeline.json`, `/workspace/maple/news/README.md`
- Progression Advisor KB (Aramo-specific build, gear tables w/ prices): `/workspace/maple/progression/*.md`
- Character: `/workspace/maple/character/aramo.md`
- Equip roll DB: `/workspace/maple/meowdb/equips.json` (+ `market.db` tables `equip_rolls`, `equip_roll_stats`)

## v0.4 additions (2026-11-26)
- [OFFICIAL] Nexon guides: `classes/stats-ap-sp.md`, `community/glossary.md`, scroll mechanics in `scrolls/scroll-system.md`, merge in `version-differences/mscw-vs-other-versions.md`. Sources: `sources.md` (S:NX-GUIDE-*).
- Gear: `items/gear-warrior.md`, `gear-bowman.md`, `gear-thief.md`, `gear-mage.md`, `gear-any-class.md` (Lv 10–70, all slots).
- Bosses: `bosses/README.md` (7 field bosses), `bosses/boss-drops.md` (vote-ranked, no rates). Outlook: `maps-mobs-drops/lv71-100-outlook.md`.
- Fee status: store 3% [VERIFIED]; direct trade 5% on mesos [VERIFIED: Ryan first-hand, 2026-11-26].

## v0.5 additions (2026-11-27)
- `classes/job-advancement.md` (new): 1st job (Lv 10, no stat gate — Nexon says level only; community consensus, not first-hand verified) and 2nd job (Lv 30, 4-quest chain, Job Instructors, test maps, 9,560 EXP) for all four classes and ten branches; one-time HP/MP per advancement (Warrior +350/+150, Bowman and Thief +250/+250, Magician +150/+350) and flat per-level gains; 3rd-job status (not live; test server early 2027).
- `classes/thief-sp-ap-builds.md` (new): Rogue SP orders, Assassin SP orders (3 variants), MSCW skill numbers and differences, AP rule and claw gates, Steel Avarice DEX 40 note. `thief-assassin.md` now points to it.

## v0.6 additions (2026-11-27 23:50 CET)
- `market-mechanics/money-methods-mechanics.md` (new): mechanics brief for the Market Historian’s money-plan review — crafting (all 6 professions, Lv 6–9 tradeable in/out, fees, fail/catalyst, gates), NPC buy/sell floors and ceilings, scroll sources (no exchange NPC found), tradeability (including scrolled equips and NX after a crate leaves rotation), shop rules, other meso methods. Collector Windia snapshot labelled 2026-11-27 23:31–23:44 CET. Information only; no buy/sell calls.

## 2026-11-28 00:10 CET addition
- `market-mechanics/second-account-shop.md` (new): new-account trade locks, store permits (including the official 100 NX Regular until Dec 9 maint.), Nexon America ToS lines on multi-accounting / RMT / bots, MSCW ban-wave figures through Nov 17, and shop uptime (logout, AFK, Hired Merchants). Information only.

## 2026-11-29 09:59 CET weekly deep sweep
- `items/gear-thief.md`: new "Claw availability in MSCW, Lv 40–70" table (only the Lv 40 Avarice family can be obtained today).
- `market-mechanics/free-market-and-stores.md`: Store Permit tradability CONFLICT; working ruling: bought Regular/Pink permits are not resellable.
- `scrolls/scroll-system.md`: what the Oct 15 "100% Enhancement scroll" is (Lesser tier, community reading).
- `community/bugs-exploits-scams.md`: open trade-window soft-lock bug.
- `cash-shop/current-rotation.md`: status as of 2026-11-29 (no new rotation, rates unchanged).

## 2026-12-06 10:05 CET weekly deep sweep
- No new files except raw copies `_raw/nexon/49181.txt` / `nexon_49181.json` (Hearth and Hollow Update Preview).
- `events/patch-timeline.md`, `events/current-events.md`: Dec 9 "Hearth and Hollow" (guilds 500k mesos, King Clang Lv 50, The Road Home PQ, Happyville Dec 9 → Jan 5, New Year Dec 31 → Jan 1, Winter Boxes Jan 6 → 19).
- `bosses/README.md` (King Clang), `party-quests/README.md` (The Road Home), `economy/README.md` (first meso-sink section), `cash-shop/current-rotation.md` (status check: no new rotation, rate pages unchanged).


## Study sprint (2026-12-09)
- `maplestory-expert-study-2026-12-09.md`: post-patch Assassin cost, Claw Mastery vs Lucky Seven, claw/star gear Lv 40-70, route changes, Road Home PQ, video index, proposals for Ryan.
