# Second account / shop mule — trade locks, permits, ToS, shop uptime

Dated **2026-11-28 00:10 CET** (Europe/Berlin, UTC+1). Written for the Chief of Staff’s question: Ryan is considering a **new Nexon/MapleStory account**, run on a laptop, so a separate character can sit with a shop on Windia while he plays Aramo. **Information only — not a recommendation to create an account, move mesos, or run two clients.** Nothing here is permission to break Nexon’s Terms.

Related files: `trading-restrictions.md`, `free-market-and-stores.md`, `money-methods-mechanics.md`, `../community/bugs-exploits-scams.md`.

Official bodies in this pass were re-fetched from `https://g.nexonstatic.com/maplestory/cms/v1/news/<id>` on **2026-11-27 23:57 CET**. The CMS news index was checked at **2026-11-28 00:02 CET**: the newest MSCW post is still S:NX-49052 (Nov 24 maintenance). The 3-day trade lock and the 100 NX permit text have not been changed on nexon.com since then.

---

## 1. Trade restrictions on a new account / new character

### Current new-character trade lock — **3 days after Lv. 15** [OFFICIAL via Discord mirror]

This is **not** on nexon.com as of the 2026-11-28 CMS check. It was posted in the official MapleStory Discord’s Classic World announcements. Mirrored wording, accessed 2026-11-27:

- **Launch (superseded)** — Grand Launch Release Notes, S:NX-46506, live 2026-10-20: “New accounts will have a trade restriction. All trading features will become available 24 hours after a character on the account reaches Lv. 15.” That text was **account-level**. [OFFICIAL]
- **Nov 4** — official Discord (planet-helper: 2026-11-04 01:48 UTC = **02:48 CET**), mirrored at S:CCPLZ-TRADE-1104: “New Characters: Increased trade restriction period after reaching Lv. 15.” “Change: 24 hours → 168 hours (7 days).” “This restriction lifts automatically through normal gameplay. This restriction may be extended if suspicious activity is detected during gameplay.” “Accounts found evading these restrictions will face enforcement action.” [OFFICIAL via mirror]
- **Nov 4, same notice, first NX purchase:** “First NX Cash Purchases: Increased the Cash item trade block period following an account’s first NX Cash purchase.” “Change: 48 hours → 96 hours (4 days).” “Cash items cannot be gifted or sold during this period. This restriction lifts automatically after 96 hours.” [OFFICIAL via mirror]
- **Nov 6** — official Discord (planet-helper: 2026-11-06 04:37 UTC = **05:37 CET**), S:CCPLZ-TRADE-1106: “New characters under the 168-hour (7-day) trade restriction after reaching Lv. 15 are now reviewed every 24 hours.” “Characters with normal gameplay activity may have this restriction lifted earlier.” Nexon has not defined “normal gameplay.” [OFFICIAL via mirror]
- **Nov 11 (current duration)** — official Discord (planet-helper: 2026-11-11 03:26 UTC = **04:26 CET**), S:CCPLZ-SYS: “We have also shortened the trade block period for new characters from 7 days to 3 days.” Same post recommends `gmail.com` or `yahoo.com` for a new Classic World account; “The list of recommended domains may be updated in the future.” [OFFICIAL via mirror]

**Per character vs per account.** Launch text was per account. From Nov 4 onward the official wording is “new characters” / “after reaching Lv. 15.” For a **brand-new account** that distinction is mostly academic: a character must still reach Lv. 15, then wait up to 3 days. Whether a later new character on an already-unlocked account is locked again is **UNVERIFIED** (S:SIXPATH-FM also flags this). A [VERIFIED] test on a fresh alt is still missing (`gaps.md`).

**Does the 24-hour review still apply to the 3-day lock?** It was announced on Nov 6 for the then-7-day lock. The Nov 11 short-notice does **not** repeat or cancel it. Treat “may lift early / may be extended if suspicious” as **probably still in effect, not restated**. [OFFICIAL via mirror, with that caveat]

**CONFLICT (stale):** S:SIXPATH-FM (updated 2026-11-19) still says “All trading features open 168 hours (7 days) after reaching level 15” and “The 168 hours is confirmed in game.” No later nexon.com notice changes the Nov 11 cut. Prefer the Discord wording: **3 days**.

Do not use the general Nexon Support article “NX/Trade Restrictions” (https://playersupport.nexon.com/hc/en-us/articles/360001358306-NX-Trade-Restrictions) as an MSCW rule. It describes regular MapleStory (“When you create a new account, a 7-day restriction timer starts on the account…”) and does not mention Classic World or the Lv. 15 gate. [OFFICIAL for GMS, not MSCW]

### 96-hour Cash-item lock after a first NX purchase [OFFICIAL]

Confirmed on nexon.com, S:NX-47580 (Unscheduled Maintenance, 2026-11-04; body re-fetched 2026-11-27):

> “Following a first-time NX purchase, Megaphones can no longer be used during the 96-hour Cash item trade restriction. This applies to the Megaphone, Super Megaphone, Item Megaphone, and Double Item Megaphone. The restriction applies to all characters on the account in that world, and is lifted when the trade restriction ends.”

Combined with the Nov 4 Discord text: Cash items cannot be **gifted or sold** during those 96 hours; the timer starts at the account’s **first** NX purchase and lifts automatically. [OFFICIAL via mirror + S:NX-47580]

Open: whether the 96-hour lock also blocks **using** a newly bought Store Permit (opening a shop), or only trading/gifting the Cash item. Official text says gift/sell and megaphones, not “cannot use.” **UNVERIFIED.** Non-Cash trading (mesos / ordinary items) after the 3-day character lock is not stated to be blocked by this 96-hour rule.

### Level, FM entry, shop, gifting, whispers, megaphones

| Gate | Rule | Tag |
|---|---|---|
| Trading | 3-day lock after the new character reaches Lv. 15 (see above) | [OFFICIAL via Discord mirror] |
| Cash Shop gifting | Lv. 12+ | [OFFICIAL] S:NX-45819 |
| Whispers | Lv. 10+ since v1.1.0 | [OFFICIAL] S:NX-47298 |
| Megaphones | Lv. 15+ (Grand Launch onward) | [OFFICIAL] S:NX-46730 |
| FM entry | No official level gate found. Portals are in Henesys Market and Perion. Lewis’s “Welcome to the Free Market!” chain starts at **Lv. 13** (optional EXP) | [COMMUNITY] S:MSC-FM, S:WIKI-FM |
| Store Permit use | Official item text names no level. Local MeowDB cash dump: `levelReq: 0` for Regular / Pink / Special | [COMMUNITY] S:MEOWDB-CASH-DUMP; absence in [OFFICIAL] item text |
| Characters per account | “3 characters can be created per account.” Deleting a character has “a waiting period” (length unpublished) | [OFFICIAL] S:NX-46506 |

No official **account-age** minimum (other than the trade lock), **meso cap**, **per-trade cooldown**, or **phone / 2FA requirement for trading** was found in MSCW notices, the MSCW glossary guide, or the Nexon America ToS. Nexon offers optional 2FA on the account (S:NX-2FA is a general Support article), but it is not written as a trading unlock. Store meso/price caps remain unknown (`gaps.md`).

Debt System (separate from new-account locks): an account in debt cannot use a Store Permit or Hired Merchant, trade items or Cash items, Cash-Shop gift, or drop items; since v1.1.0 it also cannot pick up other players’ mesos/items. Repay in town via “Repay Illegal Mesos.” [OFFICIAL] S:NX-47102, S:NX-47298.

---

## 2. Shop requirements (permits)

**Yes — the 100 NX Regular Store Permit until the Dec 9 maintenance is real.** It is in official Cash Shop posts, not just community recaps. Re-fetched 2026-11-27 from S:NX-47857 (Classic World Cash Shop Update: Nov. 18, live 2026-11-17) and still listed as an ongoing sale in S:NX-48409 (Black Friday and Nov. 25, live 2026-11-22). Exact official text:

> Discounted Regular Store Permit
> UTC: Wednesday, November 18 (End of Maintenance) - Wednesday, December 9 (Start of Maintenance)
> Regular Store Permit
> Price: 1,500 NX  100 NX
> Duration: 90 days
> Allows you to open a regular store in which you can list up to 12 items at once. Can be used in fields or the Free Market.
> If you are attacked or killed by a monster, the store will close.
> Can be purchased once per world for the discounted price.
> Can only be purchased with NX.

[OFFICIAL] S:NX-47857, S:NX-48409. The end is “start of December 9 maintenance,” not a clock time in the notice. After the once-per-world discount, the standing price remains **1,500 NX**.

| Permit | Slots | Where / cost | Duration | Tradability |
|---|---|---|---|---|
| Regular Store Permit | **12** [OFFICIAL] | Cash Shop, 1,500 NX; **100 NX once per world** until start of Dec 9 maint. NX only | 90 days | Official CS posts do **not** mark Regular/Pink untradable. S:SIXPATH-FM (game files, “not tested in Classic World”): tradable and giftable from Lv. 12. **UNVERIFIED** in-game |
| Pink Store Permit | **18** [OFFICIAL] | Cash Shop, 3,000 NX (standing “until further notice” list, S:NX-45819). No removal notice found after Fall left | 90 days | same open question |
| Fall Store Permit | 18 | Removed at the Nov 18 maintenance | 90 days | n/a (off sale) [OFFICIAL] S:NX-47857 |
| Special Store Permit | **24** [COMMUNITY] S:SIXPATH-FM, S:FULLBOOSTS-FM; **Nexon never states the count** (search of 45819/47857/48409: no “24 items”) | Only inside Monthly Essentials, 9,900 NX, “Purchasable once per world, with an additional purchase being made available after 30 days.” NX only | 30 days | **Untradable** — “Both the package and its contents are untradable.” [OFFICIAL] S:NX-45819 |
| Event Regular Store Permit | 12 | Free, The New Journey Begins check-in **Day 4 and Day 12**. Event: Nov 18 after maint. → Dec 16, 2026 11:59 PM UTC (**Dec 17 00:59 CET**). Requires character **Lv. 10+**; daily Maple Leaf quest, once per world per day | 7 days | **“Regular Store Permit: Untradable, 7-day duration.”** [OFFICIAL] S:NX-48255, S:NX-48552 |

Standing Regular / Pink item text (S:NX-45819, same close-on-attack sentence as the discount): Regular = 12 items, 1,500 NX, 90 days, “fields or the Free Market.” Pink = 18 items, 3,000 NX, 90 days, “pink tree store.” [OFFICIAL]

**Location / level to open a shop.** Official text: usable “in fields or the Free Market.” Official implication that **towns are not valid**: v1.1.0 fixed “the Mushroom Garden map was incorrectly set as a town, preventing the use of Store Permits and the Lie Detector Test item.” [OFFICIAL] S:NX-47298. No official character-level requirement to open a shop was found (see §1). FM access itself has no published level gate.

**CONFLICT (slot counts):** S:WIKI-FM / S:WIKI-SHOP still say Regular = 16 and seasonal = 24 (client/old data). **Nexon item text is 12 / 18.** Use 12/18. Special = 24 remains community-only.

Sales fee: **3%** deducted from store sales [VERIFIED: Ryan’s Windia store window, 2026-11-26]. Face-to-face trade window: **5%** on mesos [VERIFIED: Ryan first-hand, 2026-11-26]. Neither fee is in Nexon posts. See `free-market-and-stores.md` and `trading-restrictions.md`.

---

## 3. Nexon’s rules on multiple accounts, two clients, same IP, and moving mesos

MSCW is under the **Nexon America Terms of Service and End User License Agreement**, effective August 13, 2025 at 6:00 PM PDT, accessed 2026-11-27 from S:NX-TOS-2025 (https://playersupport.nexon.com/hc/en-us/articles/39101432187156-Terms-of-Service-effective-August-13-2025-at-6-00-PM-PDT). The ToS includes a Code of Conduct (Section V). The 2015 standalone “Code of Conduct” Support article was not independently re-fetched this pass (the host returned 403 to a direct download); the ToS CoC below is the current contractual text.

**This section is descriptive. It is not advice to open a second account or to transfer mesos.**

### Explicitly prohibited [OFFICIAL] S:NX-TOS-2025

From Section I (Limited License):

> “you agree that you have no right to sell or otherwise transfer any of the virtual items, virtual currency, points, or any other content or information from the Services, in whole or in part, on internet auction sites (such as eBay or IGE), hack sites, private server sites, gold farming sites, or any other third-party sites or services or in return for anything of value (whether real money or otherwise).”

From Section I (Account Registration):

> “We do not recognize or allow the transfer of accounts between players. You may not, and may not offer to, purchase, sell, gift, or trade any account. Any such attempt shall be null and void and may result in the termination and forfeiture of the account.”

> “You will keep your username and password confidential and secure…”

From Section V (Code of Conduct) — selected bullets:

> “Using any hacks, cracks, bots, or third-party software that may modify, temporarily or permanently, the code or the user experience of the Services, whether locally on your device or on servers, or using any application, software or technology that is not expressly authorized by us that enables cheating, power-leveling, or accomplishing game tasks that cannot be accomplished without the use of such an application, software or technology.”

> “Using macros, auto-looting or robot play, or any other behavior that allows you (or any character you are controlling) to automatically function or effect any action in a game with or without your presence.”

> “Creating more than one account within twenty-four hours or more than five accounts within thirty days, or otherwise exceeding your authorized access to any portion of the Services or any database, computer, or device.”

The ToS also lets Nexon “WITHHOLD, SUSPEND, MODIFY, OR TERMINATE YOUR ACCESS TO THE SERVICES FOR ANY OR NO REASON AT ANY TIME WITHOUT NOTICE unless otherwise required by applicable law.”

MSCW-specific RMT / enforcement [OFFICIAL]:

- Debt System post S:NX-47102: the system “collects mesos from accounts involved in RMT or unfair trading, such as trades involving illegitimately obtained mesos or items.” “Our team continues to actively monitor and take action against accounts found engaging in Real Money Trading or other abnormal gameplay activities that violate our Terms of Service.”
- Official Discord, Nov 18 (S:CCPLZ-BAN-1118): “We want to be clear that we have zero tolerance for use of any cheating, botting, or third party tools. Use of any cheating, botting, or third party tools will result in a permanent ban, regardless of play or purchase history.”

### Explicitly allowed, or clearly contemplated [OFFICIAL]

- Creating **more than one account** is not a blanket ban. The ToS only caps the **rate**: not more than one account in 24 hours, and not more than five in 30 days. A second account spaced outside that window is not, by that sentence, forbidden.
- Gifting Cash Shop items (Lv. 12+) and trading items that are tradable are published game features. Account storage moves items between characters **on the same account** (50 slots, 100 mesos to deposit) [COMMUNITY] S:MSC-FM, S:ENCHANTED-FM — that does **not** cross to a second account.

### Unstated in the Nexon America ToS and in MSCW notices (do not treat as allowed or banned)

- **Running two official clients at once on one PC** (including Steam + Nexon Launcher). Not named in the ToS or in any MSCW news post fetched this pass. Some community comments call it “against the rules” (S:REDDIT-2NDACCT); that is not an official line. KMS (Korea) has its own multi-client enforcement notices; those are **not** MSCW / Nexon America policy and should not be applied here.
- **Two machines in the same household / same IP**, each on a different account. Not named in the ToS or MSCW notices.
- **Moving mesos or items between your own accounts** (mules, one-way “tree branch for 1M mesos” trades, and the like). Not named as allowed or banned. The Debt System names RMT and “unfair trading” / “illegitimately obtained” mesos or items, without defining a same-person transfer. Community opinion is mixed and anecdotal (S:REDDIT-MULEDEBT, S:REDDIT-2NDACCT) — some players report no issue trading with a spouse or a mule on the same IP; others worry one-way transfers look like RMT. **None of that is official, and it is not a safety finding.**
- **Two characters of one account logged in at once.** Official note not found. Classic Maple is one character per account at a time; a same-account shop alt would not solve “shop while I play Aramo” unless dual-login is possible. Still open (`gaps.md`).
- **Virtual machines, IP/MAC spoofing, or remote-control setups** as a way to run a second client. The ToS already bans unauthorized third-party software that modifies the user experience; the Nov 18 Discord notice bans “third party tools.” Community comments treat VMs as a ban risk (S:REDDIT-2NDACCT). Not tested; not recommended.

### MSCW enforcement waves (official Discord, mirrored; not a statement about household IPs)

Nexon has not published a notice that shared household IPs were the target of these waves. The posted reasons are RMT, botting, and other ToS violations.

| Window (as posted) | Unique accounts banned | Other figures in the same post | Source |
|---|---|---|---|
| Nov 2, 12:00 PM PT – Nov 5, 1:00 PM PT | 36,430 unique (38,594 bans) | “Previously banned: 41,467.” Also “tightening trade restrictions and adding stricter requirements for new characters.” | [OFFICIAL via mirror] S:CCPLZ-BAN-1105 (2026-11-05) |
| Nov 5, 1:00 PM PT – Nov 10, 3:00 PM PT | 14,931 unique | “Previously banned: 38,594. Total banned: 130,161.” | [OFFICIAL via mirror] S:CCPLZ-SYS (2026-11-11) |
| Nov 10, 3:00 PM PT – Nov 17, 3:00 PM PT | 8,460 unique | “Previously banned: 14,931. Total banned: 138,621.” Plus the “zero tolerance… third party tools… permanent ban” sentence. | [OFFICIAL via mirror] S:CCPLZ-BAN-1118 (2026-11-18) |

“Classic World shares bans with regular MapleStory / one RMT ban and both are gone” remains a **[COMMUNITY]** claim (S:MSC-FM) and is **UNVERIFIED** officially. The ToS covers Nexon “Services” generally, but that specific “both are gone” wording is not in the MSCW posts above.

---

## 4. Does the shop keep selling if the character logs off, disconnects, goes AFK, or the PC sleeps?

### Official

- A Store Permit shop “Can be used in fields or the Free Market.” “If you are attacked or killed by a monster, the store will close.” [OFFICIAL] S:NX-45819, S:NX-47857, S:NX-48409.
- Nexon’s Cash Shop item text does **not** say what happens on logout, disconnect, channel change, idle, or sleep. Do not attribute a logout rule to the official notice (S:FULLBOOSTS-FM does; that attribution is incorrect).
- **Hired Merchants are not obtainable.** They exist in the client (FM only; keep selling offline; auto-removed 24 h after setup; collect at Fredrick; 12 items per item text) [COMMUNITY] S:WIKI-SHOP, S:FULLBOOSTS-FM. NiaMeowDB / the local cash dump lists all five as `onSale: false` (Mushroom House Elf, Cashier: Teddy Bear Clerk, The Robot Stand, Cozy Coffeehouse, Granny’s Food Stand). No Cash Shop post through S:NX-48409 (Nov 22; still the latest CS post in the 2026-11-28 index) lists one for sale. The Debt System names “Using a Hired Merchant,” so the server feature exists [OFFICIAL] S:NX-47102. No release date. [OFFICIAL, absence]

### Community — shop uptime

- A Store Permit shop sells only **while the character stays logged in at it.** Logout ends the shop. [COMMUNITY] S:MSC-FM, S:SIXPATH-FM, S:FULLBOOSTS-FM, S:WIKI-SHOP. This is consistent across guides and is why Hired Merchants matter; it is still not first-hand [VERIFIED] in this KB.
- **Disconnect:** expected to close the shop, because the character is no longer logged in at it. Not separately documented. A lid-close / full sleep that exits the client would also close it. [COMMUNITY] S:REDDIT-AFKKICK (“It shutdown and exit game if i close lid.”)
- **AFK / idle timeout:** no official AFK-kick timer was found. Player reports disagree: one left a shop open overnight with the game minimized and monitors off and had “no problems”; another is disconnected “sometimes within half an hour” when the game is in the background; a third says Maple stays up if left alone but “if I’ve got a shop and I go to work, at some point maple will close.” [COMMUNITY] S:REDDIT-AFKKICK. One player woke to the character standing idle with unsold items back in inventory; the top reply (accepted by the poster) was “Your permit expired,” with other guesses of a field mob or a channel/server drop. [COMMUNITY] S:REDDIT-SHOPOVERNIGHT.
- **~20-hour self-close:** S:SIXPATH-FM records “one report so far” of a permit store closing by itself after about 20 hours with the game still running. Nexon publishes no time limit. **UNVERIFIED** (single report).
- **Channel change:** no direct test is on file. A channel change leaves the map; given that the shop is described as selling only while the character stays at it, it would likely close. **UNVERIFIED.**
- **PC sleep / lock screen:** mixed anecdotes only (S:REDDIT-AFKKICK). One laptop “sleep / sign back in” reportedly kept the game; closing the lid exited it. Not a rule.

**Practical implication (mechanics, not advice):** a second character can only keep a shop up while that character’s client stays online, in a monster-safe place (the FM, or a field that will not aggro), with a valid unexpired permit. There is no Hired Merchant substitute as of 2026-11-28.

---

## Open unknowns (also logged in `gaps.md`)

- [VERIFIED] timing of the 3-day lock on a fresh character (from Lv. 15, and whether a 24-hour review still shortens it).
- Whether a new character on an already-unlocked account is locked again.
- Whether the 96-hour first-NX lock blocks **using** a Store Permit, or only trading/gifting it.
- Regular / Pink permit tradability and gifting in live MSCW (game-file claim only). **2026-11-29 update:** live MeowDB pages mark bought Regular (5140000, MeowDB 1540) and Pink (5140002, MeowDB 1542) permits **"Untradeable"** [COMMUNITY], which conflicts with SixPath. Working ruling: not resellable. Details in `free-market-and-stores.md` (Permit tradability CONFLICT).
- Special Store Permit slot count (24 is community-only).
- Two characters of one account online at once.
- Official rule, if any, on two official clients on one PC, or two machines on one household IP.
- Whether same-account-holder meso/item transfers are treated as “unfair trading.”
- Idle timeout, any hidden shop duration, and whether a channel change closes the shop.
- Store meso / listing-price caps.
- Phone/2FA as a trading requirement: **no MSCW official requirement found**; remains a negative finding, not a first-hand check of every Support article.

## Correction: EXP to reach Lv 15 (2026-11-28 10:45 CET)
- **Reaching Lv 15 takes 20,299 total EXP** (the sum of levels 1→15). **27,349 is the total to reach Lv 16.** In the MeowDB table (S:MEOWDB-EXP, upd 2026-11-11), each row's "Cumulative" column already includes that row's "EXP to next" (row 1: 15/15), so row 15's 27,349 is the total to reach 16. An earlier team answer quoted 27,349 for Lv 15; that was wrong. [COMPUTED from COMMUNITY table]
- Lv 40 crosses no citizenship grade; the grades nearest it are Trusted Neighbor at 37 and Distinguished Citizen at 42 (S:MEOWDB-CITIZENSHIP). [COMMUNITY]

## Nexon Launcher vs Steam for a second account (2026-11-28 11:05 CET)
- **Steam is not a separate account system.** Playing through Steam still uses a Nexon account, linked to the Steam account; one Steam account links to one Nexon account. Characters and purchases cannot be moved or merged between Nexon accounts. [OFFICIAL] Nexon Support "Linking Nexon and Steam Accounts" (support-maplestory.nexon.com 360001457543), S:NX-GUIDE-46101.
- **NX:** buyable on Nexon.com or in the Launcher, or with Steam Wallet from the in-game Cash Shop when the game is launched through Steam. Either way it is credited to the linked Nexon account. [OFFICIAL] Nexon Support 360001133503 and 360050589771.
- **Steam install:** one combined MapleStory and Classic World build (larger download). The Launcher has a separate, smaller Classic World client. [COMMUNITY] senseos.gg, summarizing Nexon's pre-download guide.
- **Account creation limits:** 1 new account per 24 h and 5 per 30 days, under the Nexon ToS. These apply whichever platform the account is made through. [OFFICIAL] S:NX-TOS-2025
- **Our reading:** a second account on the same PC is simplest through the Nexon Launcher. Using Steam for it would need a second Steam account, or relinking Steam each time. [COMPUTED]
- (11:10 CET) **Aramo's account is on Steam, linked to Ryan's Nexon account.** Suggested setup: leave Aramo on Steam, and make the alt a separate new Nexon account played only through the Nexon Launcher, so there's no Steam relinking. A same-account alt can't hold a shop while Aramo plays: only one character per account is logged in at a time (classic behavior, no MSCW source), and the "once per world" discount may already be used on Aramo's account. NX bought through Steam goes to the Steam-linked account. Creation limits are per Nexon account [OFFICIAL ToS]. Reading the permit discount as per Nexon account is UNVERIFIED.
