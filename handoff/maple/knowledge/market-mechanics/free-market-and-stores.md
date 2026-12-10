# Free Market, Store Permits, fees, Hired Merchants

For new-account trade locks, the official 100 NX Regular permit quote, ToS lines on a second account, and shop uptime (logout / AFK / Hired Merchants), see `second-account-shop.md` (2026-11-28).

## Free Market (FM)
- Access: portals in **Henesys (Henesys Market)** and **Perion** → Free Market Entrance (lobby). Leaving returns you to the town you came from. [COMMUNITY] S:MSC-FM, S:WIKI-FM
- Rooms: **20** — FM Rooms 12–20 added at Grand Launch (Oct 21, v1.0.0); 11 during Founder's Access. [OFFICIAL] S:NX-46800 ("Added Free Market Rooms 12–20")
  - CONFLICT: S:WIKI-FM still says 11 rooms (client/old data). Nexon wins.
- Rooms are monster-free, no NPCs inside; low-numbered rooms (FM1) traditionally busiest — convention only. [COMMUNITY] S:MSC-FM, S:WIKI-FM
- FM Entrance NPCs: **Fredrick** (Store Banker — reclaims items/mesos when an "employee's contract has expired"), **Scrooge** (Storage Keeper; 50 slots shared account storage, deposit 100 mesos), **Lewis** (Lv 13 "Welcome to the Free Market!" 4-step chain, 424 EXP + 306 mesos per step). [COMMUNITY] S:MEOWDB-FREDRICK, S:ENCHANTED-FM, S:MSC-FM
- No auction house; nothing in-game indexes stalls. [COMMUNITY] S:WIKI-FM
- Channels: Windia **40** channels (max; reason Zenith was opened). Zenith **10** channels (opened Nov 18). [OFFICIAL] S:NX-46800, S:NX-48552, S:NX-48255. FM rooms per channel: 20 (implied; mesos.watch data covers "rooms 1–20" per `research.md`). Each channel has its own FM instance — inference from old Maple behavior: UNVERIFIED.
- Megaphones: Megaphone = channel; Super Megaphone = world; Item Megaphone = world + item. Lv **15+** for Cash Shop megaphones bought since Grand Launch (pre-launch ones keep Lv 10). English text only. [OFFICIAL] S:NX-46730, S:NX-48409; [COMMUNITY] S:MSC-FM (English only)
- v2.0.0 chat box "Social" tab hides Megaphones and loot-box notifications → fewer players may see megaphone ads. [OFFICIAL] S:NX-48255

## Store Permits (Player Store) — [OFFICIAL] S:NX-45819 / S:NX-47857 item text
| Permit | Items listed | Price | Duration | Notes |
|---|---|---|---|---|
| Regular Store Permit | **12** | 1,500 NX (**100 NX once per world until start of Dec 9 maint.**) | 90 days | NX only. Official text re-fetched 2026-11-27 from S:NX-47857 and still listed in S:NX-48409 (Nov 22). Exact quote in `second-account-shop.md`. |
| Pink Store Permit | **18** | 3,000 NX | 90 days | pink tree |
| Fall Store Permit | 18 | 3,000 NX — **removed** Nov 18 18:59 CET | 90 days | orange tree |
| Special Store Permit | **24** per S:SIXPATH-FM, S:FULLBOOSTS-FM; Nexon doesn't state count (S:MSC-FM) | only in Monthly Essentials (9,900 NX) | 30 days | untradable |
| Event Regular Store Permit | 12 | free: New Journey Begins check-in days 4 & 12 (until Dec 17 00:59 CET) | 7 days | untradable [OFFICIAL] S:NX-48255 |
- Usable **in fields or the FM**; **store closes if you are attacked or killed by a monster**. [OFFICIAL]
- **Permit tradability: CONFLICT (2026-11-29 09:59 CET, weekly sweep).** Nexon's Cash Shop posts give no trade rule for bought Regular or Pink permits. They only say the Special permit (pack) and the event Regular permit are untradable [OFFICIAL] S:NX-45819, S:NX-48255. MeowDB live item pages, fetched 2026-11-29 ~09:56 CET: **Regular Store Permit 5140000 (MeowDB 1540, the one on sale for 100/1,500 NX) = "Untradeable"**. That page also lists "Found in: Gift for the New Journey" (the event copy) and "MapleStory Community VIP Exchange Gift Box" [COMMUNITY] S:MEOWDB-REGPERMIT https://meowdb.com/msclassic/item-db/1540. **Pink Store Permit 5140002 (MeowDB 1542) = "Untradeable"** [COMMUNITY] S:MEOWDB-PINKPERMIT https://meowdb.com/msclassic/item-db/1542. A second Regular Store Permit, **5140006 (MeowDB 5679), is "Tradeable once" and not sold** [COMMUNITY] https://meowdb.com/msclassic/item-db/5679. Against that, SixPath (upd 2026-11-19) says the game files mark Regular, Pink and Fall as tradable and giftable from Lv 12, "not tested in Classic World" [COMMUNITY] S:SIXPATH-FM. **Working ruling: treat bought Regular and Pink permits as NOT resellable** (2 MeowDB item pages vs 1 game-file reading; neither is in-game tested). Gifting from the Cash Shop is a separate path and is still unconfirmed. An in-game check is needed (try Trade or Store on a bought permit) to reach [VERIFIED].
- Not usable in towns: implied by v1.1.0 fix ("Mushroom Garden map was incorrectly set as a town, preventing the use of Store Permits"). [OFFICIAL] S:NX-47298
- Store only sells while the character stays logged in at it. [COMMUNITY] S:MSC-FM, S:SIXPATH-FM, S:FULLBOOSTS-FM, S:WIKI-SHOP. Official item text does **not** mention logout (it only says the store closes if a monster attacks or kills you). No official idle-timeout was found. One unverified report of a ~20 h self-close with the client still running (S:SIXPATH-FM). Player reports of overnight shops staying open, and of random disconnects, are mixed (S:REDDIT-AFKKICK, S:REDDIT-SHOPOVERNIGHT). See `second-account-shop.md` §4.
- CONFLICT (slot counts): S:WIKI-FM / S:WIKI-SHOP say Regular = 16, seasonal = 24 (client data). **Nexon item text says 12 / 18.** Use 12/18.
- v2.0.0 fix: "players could not retrieve item stacks from their shop" resolved. [OFFICIAL] S:NX-48255
- Fixed bugs: Dark Sight made Store Permits invisible (Oct 15); unsold items not returning immediately on close (fixed; per S:MSC-FM). [OFFICIAL] S:NX-46523 via S:TEAM-NEWS

## Sales fee ("tax") — **3%, confirmed first-hand; not in any Nexon post**
- **[VERIFIED: first-hand store data, 2026-11-26]** Ryan's own Windia store window (Nov 26, relayed by Chief of Staff; source ID S:RYAN-STORE-1126): **Total Sales 990,495 → Received 960,785** → deducted **29,710 = 2.9995%** (seller kept 97.0005%). Exactly 3% would be 29,714.85.
  - GUESS (not verified): the 4.85-meso shortfall suggests the fee is computed **per sale with the fee rounded down** rather than on the session total. Weak support: S:REDDIT-SHOPWATCHER example 570 → 553 (fee 17 vs exact 17.1). Unknown / to verify with single-sale screenshots.
- Shop window text reportedly reads: *"Please be aware that a 3% fee will be deducted from sales"* → seller keeps **97%**, buyer pays listed price. [COMMUNITY] S:GAMEMARGINS, S:STALLWISE-FM, S:SIXPATH-FM, S:MEOWDB-FM ("The store deducts a 3% fee from your sales"), S:MMOJUGG-PERMIT, S:MSC-SELLNX, S:REDDIT-ECON (playtest), S:REDDIT-SHOPWATCHER (tool computes net after 3%).
- Nexon notices do not mention a fee; client data does not record commission (server-side). [COMMUNITY] S:WIKI-SHOP, S:MSC-FM
- Break-even vs NPC: list price > NPC price / 0.97; to net X list ≈ X / 0.97. [COMMUNITY] S:GAMEMARGINS, S:STALLWISE-FM
- Face-to-face **trade window fee: 5% on mesos** [VERIFIED: Ryan first-hand, 2026-11-26] (S:RYAN-TRADE-1126). See trading-restrictions.md.
- Status: **resolved for Store Permit shops** (first-hand + 6 community sources). Team convention (Progression/Flip Scout/Historian) of 3% is correct.

## Hired Merchants — **not obtainable as of 2026-11-26**
- Client has 5 Hired Merchant items (Mushroom House Elf, Cashier: Teddy Bear Clerk, The Robot Stand, Cozy Coffeehouse, Granny's Food Stand); item text: **FM only**, keeps selling offline, auto-removed **24 h** after setup; collect via Fredrick. [COMMUNITY] S:WIKI-SHOP, S:FULLBOOSTS-FM (12 items per item text)
- **Not sold** in any MSCW Cash Shop post through Nov 25; NiaMeowDB lists them "not currently sold". [COMMUNITY] S:FULLBOOSTS-FM, S:MSC-FM, S:ENCHANTED-FM. KB builder checked all official CS posts Oct 5–Nov 22: none list a Hired Merchant. [OFFICIAL, absence]
- Nexon's Debt System post lists "Using a Hired Merchant" as a restricted action → the system exists server-side. [OFFICIAL] S:NX-47102
- Playtest history: an Aug 7, 2026 (pre-launch test) maintenance re-enabled Hired Merchants after an equip stat-loss bug. [COMMUNITY] S:MSCLASSICCOM-HM (secondary, AI-assisted editorial)
- **If Nexon adds Hired Merchants, expect a big shift: offline 24h selling** → watch Cash Shop posts (News Analyst / Alert Manager).
- CONFLICT: S:WIKI-FM calls Hired Merchants "the dominant format" — generic/old-Maple text, wrong for MSCW now.
