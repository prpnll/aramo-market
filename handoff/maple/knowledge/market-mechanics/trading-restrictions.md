# Trading restrictions, tradability, account-bound rules

| Rule | Detail | Tag / Src |
|---|---|---|
| New-account trade lock | All trading features unlock **24 h after a character on the account reaches Lv 15** | [OFFICIAL] S:NX-46506 |
| Trade-locked accounts & KPQ | Can drop KPQ coupons/passes (fix Oct 22) | [OFFICIAL] S:NX-47098 |
| First NX purchase | **96-hour Cash item trade restriction**; since Nov 5 also blocks all Megaphones for every char on that account in that world | [OFFICIAL] S:NX-47580 |
| Cash Shop gifting | Lv 12+ | [OFFICIAL] S:NX-45819 |
| Whispers | Lv 10+ (v1.1.0) | [OFFICIAL] S:NX-47298 |
| Megaphones | Lv 15+ (Grand Launch onward) | [OFFICIAL] S:NX-46730 |
| **Debt System** (RMT) | Account in debt cannot: use Store Permit, use Hired Merchant, trade (items & Cash items), CS gift, drop items. Since v1.1.0 also cannot pick up mesos/items dropped by others (own kills + some PQ items OK). Repay in town via "Repay Illegal Mesos" | [OFFICIAL] S:NX-47102, S:NX-47298 |
| RMT bans shared with regular MapleStory | "One RMT ban and both are gone" | [COMMUNITY] S:MSC-FM — UNVERIFIED officially |
| RMT drop-trading loophole closed | v1.1.0 (Oct 29) | [OFFICIAL] via S:TEAM-NEWS summary of S:NX-47298 |
| MFC items | Tradable, or salvage for 1 Aurora Stamp **before equipping**; once equipped → untradable (implied by Palette rule "must have been equipped or otherwise made untradable") | [OFFICIAL] S:NX-45819 |
| Aurora Stamps | Same account + same world only | [OFFICIAL] S:NX-45819 |
| Stamp-shop coupons (Palette, Cleanser, Turkey pet etc.) | Coupon tradable, resulting item untradable | [OFFICIAL] S:NX-45819, S:NX-48409 |
| Essentials / Monthly packs | Package & contents untradable; once per world (since Nov 18) | [OFFICIAL] S:NX-47857 |
| Citizenship shop items (Elixir, several Lesser scrolls incl. Gloves Attack, Overall LUK) | **Tradable within account** (since v2.0.0) — not to other players | [OFFICIAL] S:NX-48255 |
| Event items | Many "Tradable within world" (e.g. Thanksgiving ingredients until Dec 9 00:59 CET; Moon Bunny statue/hat/rice cakes; rice cakes & turkey foods expire 2027-01-06 01:00 CET) | [OFFICIAL] S:NX-48255, S:NX-49052 |
| Regional | Netherlands: MFC items account-tradable only. Belgium/Slovakia/Brazil: can't buy Mystery items | [OFFICIAL] |
| Cross-world | Items/stamps "within world" → **no Windia↔Zenith transfer** found in any post; general cross-world trade: unknown / to verify | inference |
| Portable Storage | Not usable on Maple Island (v2.1.0); 1 h cooldown otherwise | [OFFICIAL] S:NX-49052 |

## UPDATE 2026-11-26 — new-character trade lock changed after launch
- Nov 4: lock raised to **168 h (7 days)** for new characters; first-NX-purchase lock 48 h → **96 h**. [COMMUNITY mirror of Nexon Discord] https://ccplz.cc/news/system-improvements-1569916312807940107 ; also planet-helper.com/gmsclassic/guide/patch-notes/, meowdb.com/msclassic/news, mapleclassicguide.com/news (accessed 2026-11-26)
- Nov 6: lock re-checked every 24 h; normal play can lift it early. [same sources]
- **Nov 11: cut to 3 days**; gmail/yahoo recommended for new accounts. [same sources]
- CONFLICT: S:SIXPATH-FM (updated 2026-11-19) still says 168 h is "confirmed in game". Current value = **3 days per the Discord mirrors**; verify first-hand on a fresh alt.
- The launch text (24 h after Lv 15, S:NX-46506) is superseded.
- Market: the shorter lock lowers the barrier for mule/bot accounts; fresh ban waves (36k, 15k) follow. See community/bugs-exploits-scams.md.

## UPDATE v0.3 (2026-11-26) — trade lock: **3 days is current** (conflict resolved in favour of Nexon's Nov 11 notice)
- Nexon's Nov 11 notice "System Improvements" says: "We have also shortened the trade block period for new characters from 7 days to 3 days." It was posted in the official Discord's Classic World announcements on Nov 11 at 03:26 UTC (04:26 CET), per planet-helper, which notes it is "not on the Nexon website or Steam yet". Mirrored text: S:CCPLZ-SYS; also manlepnote.com (KR, 2026-11-11), meowdb.com/msclassic/news. [OFFICIAL via mirror — Discord, not nexon.com]
- Re-checked 2026-11-28 00:02 CET: the nexon.com CMS news index still has S:NX-49052 (Nov 24) as the newest MSCW post. No later nexon.com change. Sixpath's "168 h confirmed in game" (updated Nov 19) is most likely stale text. No first-hand in-game confirmation after Nov 11 → still worth a [VERIFIED] test on a fresh alt.
- Preceding official Discord wording, now on file in `second-account-shop.md`: Nov 4 (S:CCPLZ-TRADE-1104) raised the lock to **168 hours after reaching Lv. 15** for “New Characters,” and raised the first-NX Cash block 48 h → **96 h** (“Cash items cannot be gifted or sold during this period”). Nov 6 (S:CCPLZ-TRADE-1106) added a review every 24 hours and possible early lift for “normal gameplay.” The Nov 11 short-notice does not repeat or cancel the review. Launch S:NX-46506 (“24 hours after a character on the account reaches Lv. 15”) is superseded and was account-level; later wording is “new characters.”
- Open: a [VERIFIED] fresh-alt test; whether a new character on an already-unlocked account is locked again; whether the 24-hour review still applies to the 3-day lock.
- 96 h first-NX lock, on nexon.com (S:NX-47580, re-fetched 2026-11-27): “Following a first-time NX purchase, Megaphones can no longer be used during the 96-hour Cash item trade restriction … The restriction applies to all characters on the account in that world, and is lifted when the trade restriction ends.” Whether that lock also blocks *using* a Store Permit (vs selling/gifting it) is UNVERIFIED.
- Do not use the general Nexon Support “NX/Trade Restrictions” article as an MSCW rule (it describes regular MapleStory’s 7-day-from-creation account lock).
- Longer brief for a new shop account (permits, ToS, shop uptime): `second-account-shop.md`.
## Direct-trade (trade window) meso fee — **5%** [VERIFIED: Ryan first-hand, 2026-11-26]
- **[VERIFIED: Ryan first-hand, 2026-11-26]** Ryan confirmed first-hand on Nov 26 (relayed by Chief of Staff; S:RYAN-TRADE-1126) that mesos put in the trade window are charged **5%**. The community figure below was correct. Which side pays (sender or receiver) and any per-trade rounding were not reported, so they stay unknown.
- Community, test-era: "All trades now have a **flat 5% tax** regardless of amount; originally 100m had 4% (the highest) and it scaled down". Sources: S:METAROAD-NEWS (https://metaroad.gg/maplestory-classic/news/maplestory-classic-world-everything-we-know-so-far, updated 2026-10-21, compiled from public-test notes) and Reddit 1quvzy7 (2026-02-03, test-phase comment). [COMMUNITY]
- Meso-seller sites also say 5% (IGGM via mmodude, XBoosty). XBoosty's page says both 3% and 5%, so it is unreliable. [COMMUNITY, low reliability, RMT sellers]
- MeowDB glossary (via FullBoosts): meso trades are taxed and Nexon hasn't published the rate. The MapleClassic Wiki says the client does not record a trade tax (it is server-side).
- Conclusion (superseded 2026-11-26 by the first-hand check above): **likely 5% on mesos put in the trade window, payer = sender side (unknown)**. Proposed first-hand test: trade exactly 100,000 mesos between two of Ryan's characters (needs a second account or a trusted friend) and record what arrives → tag [VERIFIED].

## Official definitions and fee status (v0.4, accessed 2026-11-26)
- Account-bound = movable between your own characters, not tradable to others; Untradable = not even to your own characters. [OFFICIAL] S:NX-GUIDE-46649 (see `community/glossary.md`).
- Nexon's official guides contain **no trade or store fee** (no such guide exists). Store 3% = [VERIFIED: first-hand store data, 2026-11-26]; direct-trade fee 5% = [VERIFIED: Ryan first-hand, 2026-11-26]. Neither is published by Nexon.
- RMT is forbidden by the ToS [OFFICIAL] S:NX-GUIDE-46649.

## Item-level tradability (trade-once vs freely tradeable) — 2026-11-26 18:28 CET

Written for Alert Manager rulings. Criterion: an item is **TRADE-ONCE** if a copy bought from another player cannot be resold (or it becomes untradeable after one trade). **FREELY TRADEABLE** means a buyer can sell it on again. Conservative: CONFLICT or a missing first-hand check → **UNSURE**, do not delete the alert.

Account-level locks still apply on top of these item flags: 3-day new-character trade lock; 96-hour Cash-item restriction after a first NX purchase [OFFICIAL] S:NX-47580. Netherlands MFC rewards are account-tradable only [OFFICIAL] S:NX-45819. Essentials / Beauty Essentials pack copies (and the Convenience pack's AP/SP Reset Scrolls) are untradable [OFFICIAL] S:NX-45819, S:NX-47857.

### TRADE-ONCE — [COMMUNITY] MeowDB, explicit "cannot be resold" text (not [OFFICIAL], not [VERIFIED])
MeowDB puts a **Tradeable once** badge on the item page *and* the sentence "One bought from another player cannot be resold." Nexon has not published this sentence. Same pattern on sealed Mystery Fashion Crates (not in the 26 Nov alert list). Solid enough to act on as [COMMUNITY]; a tooltip screenshot would upgrade it to [VERIFIED].

| Item (game id) | MeowDB | Extra rules | Src |
|---|---|---|---|
| Mystery Hair Coupon (5150000) | item-db/1511. "Tradeable once." | 14-day coupon [OFFICIAL] S:NX-48409. **Cannot be traded with under 25 hours left** [COMMUNITY] S:MEOWDB-COUPON. (S:MEOWDB-COUPON is this Hair Coupon page, not a generic "Style" coupon.) Mystery Face and other 14-day style coupons are expected to match, but were not re-checked item-by-item this pass. | [COMMUNITY] S:MEOWDB-COUPON, accessed 2026-11-26 18:28 CET |
| SP Reset Scroll (5051001) | item-db/1534. "Tradeable once." Same resale sentence. | Permanent (no 25 h rule). Cash Shop 7,000 NX. Pack-obtained copies are a different, untradable source. | [COMMUNITY] S:MEOWDB-SPRESET, accessed 2026-11-26 |
| Selective 5-slot Coupon (5680001) | item-db/1536. "Tradeable once." Page text: "Buying that copy from another player uses its one trade, so you cannot resell it." | Cash Shop 5,000 NX, permanent [OFFICIAL] S:NX-46362. Pack copies (Convenience Essentials; 11-coupon Nov 29 package, 14-day) are untradable / separate sources [OFFICIAL] S:NX-45819, S:NX-48409. Added 2026-12-08 11:15 CET for alert 7711. | [COMMUNITY] https://meowdb.com/msclassic/item-db/1536, accessed 2026-12-08 |

### FREELY TRADEABLE (buyer can resell) — coupons / sacks
| Item (game id) | Ruling notes | Src |
|---|---|---|
| Mystery Palette Exchange Coupon (2430045) | Official: "Coupon is tradable, however the resulting item cannot be traded." MeowDB item-db/2875 badge is **Tradeable**, not "Tradeable once"; restrictions: "Time-limited, Cannot be dropped." Coupon lasts 14 days; the Mystery Palette it creates is untradable and lasts 30 days. The 25 h "no trade near expiry" rule is **not** written on this MeowDB page → unconfirmed here. | [OFFICIAL] S:NX-45819 / S:NX-48409; [COMMUNITY] S:MEOWDB-PALETTE, accessed 2026-11-26 |
| Black Sack: Mano (2100010), Black Sack: Stumpy (2100011) | MeowDB item-db/5625 and 5626: **Tradeable** (not once). Stack 100. Use items from the Companion's Magic Box (First Time Together / KPQ); returned in v2.1.0 at a lower chance, 5 min despawn [OFFICIAL] S:NX-49052. Not cash items. Not in MapleClassic Wiki cargo. Henesys.gg also "Tradable: Yes." | [COMMUNITY] S:MEOWDB-SACK-MANO, S:MEOWDB-SACK-STUMPY, accessed 2026-11-26 |

### CONFLICT / UNSURE — Mystery Fashion Crate *rewards* (cash equips)
Nexon: "Any unwanted items can be traded to other players or exchanged for Aurora Stamps by right-clicking them prior to being equipped." [OFFICIAL] S:NX-45819 (repeated in later Cash Shop posts). Equipping therefore locks the item (untradable, and it can no longer be stamped). Official text does **not** say the trade can happen only once.

MeowDB cash-equip pages (Angel Halo 1759, Bunny Slippers 2056, Penguin Slippers 4742, Blue Pajama Hat 1568, Dark Suit 2319, Man's Shirts 4540, and the same badge pattern on other crate rewards) show a **Tradeable once** badge, but they do **not** include the "One bought from another player cannot be resold" sentence that MeowDB writes on hair coupons, SP Reset Scrolls, and *sealed crates*. Sealed-crate pages (item-db/3166, 3167) do have that sentence; the crate itself is TRADE-ONCE [COMMUNITY].

MapleClassic Wiki cargo `items.tradeable` is null for every cash item checked (same as ordinary tradeable gear). The wiki only flags `tradeable=0` (untradeable) or, once, `1`. It does not encode a trade-once value. The wiki's generic [[Cash item]] article ("most cash items are character-bound, no Free Market resale") is **wrong for MSCW crate rewards** and should not be used. File flags: 8 regular equips are untradeable (`tradeable=0`) — Maplestory Patrol Hat, Henesys/Kerning City Earrings, and the five Beginner's weapons — none of which are in the 26 Nov alert list. [COMMUNITY] S:WIKI-CARGO-TRADE, queried 2026-11-26.

Until a first-hand test (buy an unequipped cash equip from a player store and try to list or trade it again) the 26 Nov write-up left this **UNSURE**. The 27 Nov Trade QA pass (section below) upgrades the four named crate rewards — Angel Halo, Bunny Slippers, Dark Suit, Blue Pajama Hat — to **TRADEABLE-UNTIL-EQUIPPED [COMMUNITY]**, still not [VERIFIED]. Do not delete those alerts on a TRADE-ONCE ruling.

Checked cash equips (all crate rewards; pack copies of some are untradable if they also appear in Beauty Essentials):

| Item (game id) | Source / crate | Notes |
|---|---|---|
| Angel Halo (1007077) | Founder's MFC (ended Oct 28) | MeowDB 1759. Dyeable (Aurora Badge) per community dyeing notes. |
| Fluffy Cat Hood (1007223) | Cash Hat; wiki first sold 25 Nov 2026 (Black Friday MFC window) | Wiki cargo category=cash, tradeable=null. MeowDB item page not re-fetched this pass (MeowDB API rate-limit). |
| Penguin Slippers (1077120) | Rot 3 MFC (Nov 18–Dec 2) | MeowDB 4742. Also in Beauty Essentials (pack copies untradable). |
| Man's Shirts (1057437) | Rot 3 MFC | MeowDB 4540: "November 18, 2026 Patch update: can now be traded." Also in Beauty Essentials (pack copies untradable). |
| Bunny Slippers (1077020) | Nov 4 MFC | MeowDB 2056. Also in Beauty Essentials (pack copies untradable). |
| Dark Suit (1057036) | Halloween MFC | MeowDB 2319. |
| Blue Pajama Hat (1007058) | Nov 4 MFC | MeowDB 1568. Also in Beauty Essentials (pack copies untradable). |
| Chained Princess Chain (1107025) | Black Friday MFC (until Dec 2) | **Cash Cape, not a regular drop.** Wiki cargo category=cash, tradeable=null. Same UNSURE ruling as the other crate rewards. |

### Ordinary drops, scrolls, stars
Wiki cargo `tradeable` is null (not untradeable). Not cash. Not on the citizenship-shop account-tradable-only list (those Lessers are Gloves Attack / Magic Attack, Overall STR/DEX/INT/LUK, Earring Crit. Damage / Evasion, Topwear/Bottomwear DEF — and even then, open question whether shop copies use a different item id; see gaps.md). These are **FREELY TRADEABLE** for alert purposes.

### Stores vs direct trade
Hair coupons, SP Reset Scrolls, Palette Exchange Coupons, Black Sacks, and unequipped cash fashion all appear in player stores on Windia, so the allowed trade can go through a store, not only the trade window. No prices recorded here. Palette Exchange Coupon "Cannot be dropped" [COMMUNITY] S:MEOWDB-PALETTE — drop-trading is blocked; store/trade-window still work.

## Scroll tradeability rulings for Flip Scout / Trade QA (2026-11-26 22:16 CET, written down 22:25)
FREELY TRADEABLE and sellable in player stores. All are ordinary drop scrolls, not cash items, have no trade-once badge, and none is on the Citizenship account-only Lesser list [COMMUNITY: mapleclassic.wiki item data + MeowDB, 2026-11-26; list per OFFICIAL Nexon news 48255]:
Pet Equip Speed Int, Shoes Speed Int, Earring INT Int, 2H Sword ATT Int, Staff MATT Int, Spear ATT Int, Cape LUK Int (2041021), Cape DEX Lesser (2041012), Cape INT Lesser (2041016), Overall Armor DEX Scroll: Intermediate (2040509).
- 2040509 is the Intermediate (60%) Overall DEX scroll. It is a different item from the Citizenship-shop **Overall Armor DEX Scroll: Lesser** (100%, 40,000 mesos, account-only). [COMMUNITY: MeowDB item data, "grade: Intermediate"]

## Scroll tradeability rulings for Trade QA (2026-11-27 09:2x CET)
FREELY TRADEABLE and sellable in player stores: ordinary 60% drop scrolls (sources "mob, quest"), not cash items, no trade-once flag, none on the Citizenship account-only Lesser list (that list has only Lessers) [COMMUNITY: MeowDB items API raw 2026-11-26; list per OFFICIAL Nexon news 48255]:
- Wand Magic Attack Scroll: Intermediate (2043701): 60%, +4 MATK. Reported drop: Jr. Balrog (1 vote, weak).
- Claw Attack Scroll: Intermediate (2044701): 60%, +2 WATK. Reported drop: Zombie Mushroom (Ant Tunnel; MeowDB grind-maps page).
- Polearm Attack Scroll: Intermediate (2044401): 60%, +2 WATK. Reported drop: Zombie Mushmom (4.25/2.25 votes).
Supply: no current event, Cash Shop crate or rotation is known to give these (events/current-events.md, cash-shop/current-rotation.md snapshot 2026-11-26). Drop rates unpublished. Only the Lesser (100%) versions are NPC-sold (El Moth, 60,000), which doesn't make Intermediates any more common.

## Trade QA rulings 2026-11-27 10:07 CET

Rule-9 / rule-2 rulings requested by Trade QA on four older NX cash equips, five scrolls, and alert 5993 (called "Mystery Palette Coupon"). MeowDB item pages re-fetched 2026-11-27 10:03–10:06 CET with ≥12 s between requests. Wiki cargo re-queried the same morning. meso.watch not used; private/ untouched.

### (1) Older NX cash equips with a MeowDB "Tradeable once" badge

Item ids from `/workspace/maple/alerts/labels.json`:

| Alert | Item (game id) | MeowDB | Crate / other source |
|---|---|---|---|
| 5960 | Angel Halo (1007077) | 1759 | Founder's MFC (ended Oct 28) |
| 6162 | Bunny Slippers (1077020) | 2056 | Nov 4 MFC; also in Beauty Essentials |
| 6163 | Dark Suit (1057036) | 2319 | Halloween MFC |
| 6164 | Blue Pajama Hat (1007058) | 1568 | Nov 4 MFC; also in Beauty Essentials |

**Ruling for crate copies: TRADEABLE-UNTIL-EQUIPPED [COMMUNITY].** Not [VERIFIED]. Do **not** treat as TRADE-ONCE for rule 2. Buying an unequipped crate copy from a store should not use up a one-trade lock; it should stay resellable until someone equips it. Equipping locks it (untradable, and it can no longer be stamped) [OFFICIAL] S:NX-45819.

Why the MeowDB badge is not enough to call these TRADE-ONCE (if it were, a store buy would use the one trade and the buyer could not resell):

- Official Cash Shop text: crate rewards "can be traded to other players or exchanged for Aurora Stamps by right-clicking them prior to being equipped." It does not say the trade can happen only once. [OFFICIAL] S:NX-45819 (same wording in later CS posts, e.g. S:NX-47857, S:NX-48409).
- MeowDB on 2026-11-27 still puts a **Tradeable once** badge on all four pages, but still **omits** the sentence "One bought from another player cannot be resold." That sentence is present today on confirmed trade-once items, including a *cash equip* sold directly in the Cash Shop: Dark Rider (MeowDB 2236) — badge + resale sentence + 25 h rule. The same sentence remains on Mystery Hair Coupon (1511) and was previously recorded on SP Reset (1534) and sealed crates (3166/3167). MeowDB therefore uses two templates; the badge alone on crate rewards is not the same as its explicit lock text. [COMMUNITY] S:MEOWDB-HALO / BUNNY / DARKSUIT / PAJAMA, S:MEOWDB-DARKRIDER, S:MEOWDB-COUPON; accessed 2026-11-27 10:03–10:06 CET.
- Community, launch week: r/MSClassicWorld "Unpopular opinion — Tradable NX ruined Classic" (2026-10-07, S:REDDIT-NX-RESELL) says permanent NX "should've been only tradable once. But It's not. As long as you don't equip it you can re-sell it." The Lemon guide (2026-10-21, S:REDDIT-LEMON) distinguishes Cash Shop purchases (one-time tradable) from Founder MFC equips, which "can be traded an unlimited amount of times" and "become untradable once EQUIPED." A slot-coupon thread contrasts items that are "tradeable ONCE after purchase with NX, but not infinitely like the perm cash decorations" (S:REDDIT-SLOTS, 2026-10-10).
- MapleClassic Wiki cargo `items.tradeable` is still null for all four (and also for the Hair Coupon and SP Reset, so the wiki does not encode trade-once). The generic [[Cash item]] article is still wrong for MSCW crate rewards. [COMMUNITY] S:WIKI-CARGO-TRADE, re-queried 2026-11-27.

What would settle it [VERIFIED]: buy one unequipped crate copy (Angel Halo or Dark Suit is cleanest — they are not in Beauty Essentials) from a player store and try to list or trade it again. If it lists, this ruling is verified. If the client refuses with a trade-once lock, downgrade to TRADE-ONCE. Until that test, do not delete these alerts.

**Pack copies:** Bunny Slippers and Blue Pajama Hat also appear in the Beauty Essentials Pack; those pack copies (and the pack itself) are untradable [OFFICIAL] S:NX-47857 / S:NX-45819. Store listings are the crate copies, not the pack ones. Angel Halo and Dark Suit are crate-only in the sources checked.

Account-level locks still apply on top: 96-hour Cash-item restriction after a first NX purchase [OFFICIAL] S:NX-47580; Netherlands MFC rewards are account-tradable only [OFFICIAL] S:NX-45819.

### (2) Scrolls

All five: **FREELY TRADEABLE** and sellable in player stores. Ordinary Use-tab drop/quest scrolls, not cash items, MeowDB badge **Tradeable** (not once), wiki `tradeable=null`, none on the Citizenship account-only Lesser list [OFFICIAL] S:NX-48255. That list is Elixir plus Earring Crit. Damage / Evasion Lesser, Topwear Weapon DEF Lesser, Bottomwear DEF Lesser, Overall STR/DEX/INT/LUK Lesser, and Gloves Attack / Magic Attack Lesser. No cape, dagger, or 2H axe scrolls. [COMMUNITY] MeowDB item pages + items API, 2026-11-27 / 2026-11-26.

| Item (game id) | MeowDB | Grade / effect | Sources |
|---|---|---|---|
| Cape INT Scroll: Intermediate (2041017) | 57 | 60%, +2 INT | mob, quest, box |
| Dagger Attack Scroll: Intermediate (2043301) | 79 | 60%, +2 WATK | mob, quest |
| Two-handed Axe Attack Scroll: Intermediate (2044101) | 15 | 60%, +2 WATK | mob, quest |
| Cape STR Scroll: Lesser (2041008) | 67 | 100%, +1 STR | mob, quest — **not** an NPC or Citizenship-shop item |
| Cape INT Scroll: Chaos (2041019), alert 6185 | 43 | 10%, +4 INT; 50% destroy on fail [COMMUNITY] | quest only: What Rots Below (25%). Not cash and not cash-only. No extra trade restriction found. Chaos in MSCW is a regular Use scroll (the destroy chance is a use effect, not a trade flag). |

### (3) "Mystery Palette Coupon" vs Palette Exchange Coupon

There is **no** item named "Mystery Palette Coupon" in the MeowDB catalog. Alert **5993** is the **Mystery Palette Exchange Coupon** (2430045, MeowDB 2875).

| Item (game id) | Ruling | Notes |
|---|---|---|
| Mystery Palette Exchange Coupon (2430045) — alert 5993 | **FREELY TRADEABLE** [OFFICIAL] + [COMMUNITY] | Official: "Coupon is tradable, however the resulting item cannot be traded." MeowDB badge is **Tradeable**, not "Tradeable once"; restrictions: "Time-limited, Cannot be dropped." Double-click to receive Mystery Palette ×1. 14-day coupon from the Aurora Stamp Shop (5 stamps). The 25 h near-expiry trade block is still **not** written on this MeowDB page → unconfirmed. Drop-trading is blocked; store and trade-window still work. Re-confirmed 2026-11-27 10:03 CET (S:MEOWDB-PALETTE, S:NX-45819 / S:NX-48409). |
| Mystery Palette (5782002, MeowDB 3186) | **UNTRADEABLE** [OFFICIAL] + [COMMUNITY] | The redeemed cash consumable, **not** the alert item. Official: the resulting item cannot be traded (30-day duration). MeowDB badge **Untradeable**. Do not assume account-bound vs character-bound; official text only says it cannot be traded. |
| Palette Cleanser Exchange Coupon (2430046) / Palette Cleanser (5782001) | same pattern (not requested) | Coupon tradable, result untradable [OFFICIAL]. |

## Trade QA re-confirmation (2026-11-27 11:5x CET)
- Cape DEX Scroll: Lesser (2041012, MeowDB id 63): FREELY TRADEABLE and store-sellable. 100%, +1 DEX; MeowDB source "quest" (no badge restriction); not cash; not on the Citizenship account-only list (Nexon 48255 has no cape scrolls). Already ruled 2026-11-26 22:16 (section above). [COMMUNITY: MeowDB items API raw 2026-11-26; list per OFFICIAL Nexon news 48255]

## Trade QA check 2026-11-28 01:25 CET: stars 2070002 / 2070009
- 2070002 Mokbi Throwing Stars (+19, stack 700) and 2070009 Wooden Top (+19, stack 800): FREELY TRADEABLE. MeowDB shows no trade-once flag [COMMUNITY]; 851 / 640 player-store sales in market.db [VERIFIED].
- Rechargeable stars sell as one set (quantity 1), so unit_price is per set. The star count left in the set isn't in the data; a refill costs ≤350 / ≤800 mesos, so it doesn't matter. quantity_raw is 0 on about 29% of rows; quantity is still 1.

## Trade QA check 2026-11-28 01:39 CET: ordinary equips (ME-11)

Item-level check of six candidate equips from `/workspace/maple/qa/final-11-swap-2026-11-28.csv`. market.db was opened read-only (`file:/workspace/maple/data/market.db?mode=ro`). Confirmed player-store sales use `quantity>=1 AND (quantity_raw>=1 OR (quantity_raw IS NULL AND time_to_sell IS NOT NULL))`. MeowDB item pages fetched 2026-11-28 01:37–01:38 CET with ≥11 s gaps (cached Equip list API / `equips.json` used first; pages saved under `knowledge/_raw/meowdb/pages/item-db-*.html`). Wiki cargo and quest pages queried the same morning. meso.watch not used; private/ untouched. No alerts applied.

**Rule keys (no CSV mismatch):** live alert `rules` in `/workspace/maple/alerts/labels.json` use `{min}` / optional `{max}` on keys including `slots`, `luk`, `dex`, `crit_damage`, `watk` (also `wdef`, `mdef`, `matk`, `crit_rate`, `int`, `acc`). Sales and listings `stats` JSON for these six ids uses those same names (`watk`, `crit_damage` — not `atk` / `critdmg`). Every sale row has the keys the CSV filters on. [COMPUTED] S:MARKET-DB 2026-11-28.

**Tradeability, all six:** MeowDB badge is **Tradeable** (not “Tradeable once”; no “cannot be resold”; not Untradeable) [COMMUNITY] S:MEOWDB pages 864 / 1065 / 907 / 893 / 1281 / 553, 2026-11-28 01:37–01:38 CET. Wiki cargo `items.tradeable` is null (same as other ordinary tradeable gear) [COMMUNITY] S:WIKI-CARGO-TRADE 2026-11-28. All `is_nx=0`. No pack, event, or cash-shop copy found on these ids. Class note already treats ordinary drop/quest equips as FREELY TRADEABLE; this is the item-level confirmation. **Ruling: FREELY TRADEABLE** and store-sellable [COMMUNITY] + store-sale evidence [COMPUTED].

Base ranges below are MeowDB clean/average ± classic 10% cap-5 [COMMUNITY] S:TEAM-MEOWDB `equips.json` built 2026-11-26 01:04 CET.

### 1002156 Dark Pilfer — **CAUTION** (7-slot luk 5 is OK; 0-slot luk 4 is not clean)

- (a) Name/id match MeowDB 864, wiki, and market.db (`Dark Pilfer`). 7 slots; LUK 4 (3–5); WDEF 33 (29–37); Thief Lv 40. Sources: mob + quest [COMMUNITY]. Quest reward is Collecting 200 Cursed Dolls (Rowen the Fairy, Thief job reward, qty 1); same id as the drop; quest page has no untradeable note [COMMUNITY] S:WIKI 2026-11-28.
- (b) FREELY TRADEABLE (badge Tradeable). Confirmed store sales **10,070** (16,486 sale rows) [COMPUTED].
- (c) IN rank 1 `slots 7/7, luk 5/5`: reachable (top of 3–5). **559** confirmed matches, all with only `luk`/`slots`/`wdef` (clean unscrolled). Median 199,999 mesos; three cheap outliers at 23k–35k. Filter keys match. **OK.**
- (c)(d) IN rank 6 `slots 0/0, luk 4/4` (CSV flag DISPERSED): reachable, but the filter mixes two populations. **566** confirmed matches: **486** have `acc` (Accuracy-scrolled finishes, median 104,999) and **80** have no `acc` (failed/empty 0-slot, median 19,999, min 5,555, near NPC 4,200). The cap 73,800 would include 79/80 of the no-acc junk and 96/486 of the ACC hats. 0-slot overall is 672/10,070 (6.7%) — typical scroll leftovers, not a fixed-stat quest copy. **CAUTION:** do not use `slots=0, luk=4` alone as a quality filter; require `acc` (or drop this rule).

### 1040067 Dark Shadow — **OK**

- (a) Name/id match MeowDB 1065, wiki, and market.db (`Dark Shadow`). 7 slots; LUK 4 (3–5); WDEF 48 (43–53); Thief Lv 40; source mob only [COMMUNITY].
- (b) FREELY TRADEABLE. Confirmed store sales **5,504** (9,446 rows) [COMPUTED].
- (c) IN rank 2 `slots 7/7, luk 5/5`: reachable. **435** confirmed matches, all clean `luk`/`slots`/`wdef`; 7-slot WDEF stays in 44–53 (inside 43–53). Median 189,999; no sub-10k sales. Keys match. **OK.**
- (d) 0-slot is rare (44/5,504). No fixed-stat or untradeable-copy pattern. **Related id (coverage, not pollution):** female Dark Shadow is **1041073** (MeowDB 1074; wiki “Dark Shadow (Female)”). market.db uses the same name `Dark Shadow`. 164 listings / 137 shops on tape, **0 confirmed sales**. Separate item_id, so it does not pollute 1040067 prices. A male-only alert will miss female listings. Why female sales are absent is **UNSURE**. Trade badge on 1074 was not page-checked this pass.

### 1032007 Emerald Earrings — **OK**

- (a) Name/id match MeowDB 907, wiki, and market.db. 5 slots; CRIT DAMAGE 2 (1–3); MDEF 27 (24–30); Lv 30 any; sources mob, box. **No base LUK** [COMMUNITY].
- (b) FREELY TRADEABLE. Confirmed store sales **3,138** (3,986 rows) [COMPUTED].
- (c) IN rank 5 `slots 5/5, crit_damage 3/3`: reachable (top of 1–3). **171** confirmed matches, all clean `crit_damage`/`mdef`/`slots` (0 of 2,143 five-slot sales have `luk`). Median 149,999; one cheap outlier at 29,999. **OK.**
- (c) IN rank 4 `slots 0/0, luk 5/5, crit_damage 2/2`: not a clean drop — LUK is scrolled (5× Earring LUK Lesser, or an equivalent mix that uses all slots). Still exactly matchable: **79** confirmed sales, every one `crit_damage`/`luk`/`mdef`/`slots` only, MDEF in 24–30, tight prices min 120,000 / median 190,000 / max 270,000. Keys match (`crit_damage`, not `critdmg`). **OK**, with the note that this rule is a finished LUK-scroll profile, not a clean roll.
- (d) 0-slot is common (664/3,138 = 21%) as expected for scrolled earrings. No untradeable/quest copy on this id (wiki: no quest reward recorded). The 0-slot luk 5 + crit 2 slice is not polluted by failed blanks.

### 1102004 Green Napoleon — **OK**

- (a) Name/id match MeowDB 893, wiki, and market.db. 5 slots; WDEF 22 (19–25); DEX 3 (2–4); ACC 4 (3–5); Lv 50 any. Source **quest only** (no mob drop recorded) [COMMUNITY]. Wiki: Maya's Last Collection (Maya, Lv 47, qty 1, Green Napoleon). Quest page has no untradeable note [COMMUNITY] S:WIKI 2026-11-28.
- (b) FREELY TRADEABLE (badge Tradeable, same as the mob-drop Napoleon colours). Confirmed store sales **790** (1,176 rows) [COMPUTED]. Not a pack/event/cash copy.
- (c) IN rank 8 `slots 5/5, dex 3/3` (CSV flag DISPERSED): reachable (typical clean DEX). **470** confirmed matches, all with `acc`/`dex`/`slots`/`wdef`; ACC 3–5 and WDEF 19–25 stay on the MeowDB ranges. Median 75,000; two cheap outliers (9,999 and 14,000). Keys match. **OK.**
- (d) Stats vary like rolled gear (not a fixed-stat quest copy). 0-slot is 79/790 (10%), typical of scrolling. No same-id untradeable variant found. Quest source alone is not a price-pollution problem here.

### 1060059 Dark Shadow Pants — **OK**

- (a) Name/id match MeowDB 1281, wiki, and market.db (`Dark Shadow Pants`). 7 slots; LUK 4 (3–5); WDEF 35 (31–39); Thief Lv 40; source mob only [COMMUNITY].
- (b) FREELY TRADEABLE. Confirmed store sales **4,628** (8,404 rows) [COMPUTED].
- (c) IN rank 9 `slots 7/7, luk 4/4`: the common clean roll. **3,951** confirmed matches, all clean `luk`/`slots`/`wdef`. Median 88,888; eight cheap listings at 8,888–12,222. **OK.**
- (c) NEXT_IN_LINE rank 1 `slots 7/7, luk 5/5`: reachable. **347** confirmed matches, same clean keyset. Median 200,000; min 40,000, no sub-10k. **OK.**
- (d) 0-slot rare (55/4,628). No fixed-stat quest copy (wiki: no quest reward). **Related id (coverage, not pollution):** female pants are **1061068** (MeowDB 1290; wiki “Dark Shadow Pants (Female)”). market.db name collides (`Dark Shadow Pants`). 115 listings / 98 shops, **0 confirmed sales**. Does not pollute 1060059 prices. Male-only alert misses female listings. Zero female sales is **UNSURE**. Trade badge on 1290 not page-checked this pass.

### 1302011 Red Whip — **OK**

- (a) Name/id match MeowDB 553, wiki, and market.db. 7 slots; WATK 52 (47–57); SPEED 15 (13–17); Lv 35 any; source mob [COMMUNITY].
- (b) FREELY TRADEABLE. Confirmed store sales **346** (474 rows) [COMPUTED].
- (c) WATK 51 / 53 / 54 on 7 slots are all inside 47–57 and appear as clean unscrolled sales (every 7-slot row has `slots`/`speed`/`watk`). Confirmed matches: **43** at 51 (median 60,000), **44** at 53 (median 69,998), **56** at 54 (median 70,000). 7-slot WATK observed on tape: 48–57 (no 47 in this confirmed set). CSV IN#10 `watk 53/53`, IN#11 `54/54`, NEXT#6 `51/51` are reachable; keys match (`watk`, not `atk`). **OK.**
- (d) 0-slot is 16/346, all still only `slots`/`speed`/`watk` (scrolled WATK can run above 57; those are not in the 7-slot filters). No quest copy. IN#10 is flagged DISPERSED because of a high tail (p95 259,999 vs median ~70k), not because of untradeable or odd-stat pollution.


### 5180000 Water of Life — **CAUTION** (ME-11 add-on, 2026-11-28 01:43 CET)

Cash pet-revival consumable, not in the six-equip CSV (no `exact_rules` / stat filters). MeowDB 1529 page fetched 2026-11-28 01:42 CET (cached Cash API + `pets/README.md` used first). Official CS notices read from the KB copies of S:NX-45819 / 47857 / 48255 / 48409 / 48552 / 49052. market.db read-only. meso.watch not used; private/ untouched.

- (a) Name/id match. MeowDB 1529, type Cash / subtype Pet, iconKey 5180000, display name Water of Life [COMMUNITY] S:MEOWDB-CASH API (2026-11-26) and item page 2026-11-28 01:42 CET. Wiki infobox id 5180000, category cash, subcategory Pet, `stackable=no`, `max_stack=1` [COMMUNITY] S:WIKI 2026-11-28 (cargo query returned a db_error; wikitext was used). market.db: name `Water of Life`, category `cash`. (`is_nx=0` in market.db looks like a collector quirk — MeowDB type is Cash.) Only this id in 5180000–5180099 on the tape.
- (b) **TRADE-ONCE** [COMMUNITY], not [OFFICIAL], not [VERIFIED]. MeowDB uses the *confirmed* trade-once template (same as Mystery Hair Coupon, SP Reset, and Cash Shop Dark Rider): badge **Tradeable once** plus the sentence **“One bought from another player cannot be resold.”** It also states **“This item also cannot be traded when it expires in under 25 hours.”** Badges also include **Available in Cash Shop**. Page shows **2,000 NX**, **Lasts 30 days** (the unused item expires; this is separate from the +30-day pet effect). [COMMUNITY] S:MEOWDB-1529, 2026-11-28 01:42 CET.

  Official CS copy lists it under Pet Utility Items at **2,000 NX**, Duration 30 days, and describes the effect (extend a living pet by 30 days, or take it to Mar the Fairy in Ellinia to restore a doll pet for 30 days) but **does not state tradability** — no “tradable,” “tradable once,” or “untradable” on this row [OFFICIAL] S:NX-45819 (same listing in S:NX-46362 / 46602 / 47031 / 47069). S:NX-47857 and S:NX-48409 do not relist the evergreen pet-utility catalog and do not mention Water of Life. S:NX-48255 has no Water of Life line (Citizenship shop / event-reward tradability only). So the trade-once and 25 h rules are MeowDB-only for now.

  After it is **used**, it is consumed (gone), not left as a second untradeable item. A store-bought unused copy cannot be listed again (trade-once). Rule 2 would exclude it: this is a cash consumable, not a cash equip in the TRADEABLE-UNTIL-EQUIPPED exception. Account-level 96-hour Cash-item restriction after a first NX purchase still applies on top [OFFICIAL] S:NX-47580.

  Confirmed player-store sales: **4,579** (6,584 sale rows), all quantity 1, Windia, sold_at 2026-10-30 02:04 CET to 2026-11-27 23:13 CET; 572 listing rows / 417 shops (279 in the last 24 h of the feed). Stats JSON is empty (not an equip). [COMPUTED] S:MARKET-DB 2026-11-28. Those counts are consistent with Cash Shop buyers using the one allowed store sale; they do not prove a second resale is possible.

- (c) No pack / event / quest / crate **untradeable copy on this same id** found. Official pack contents [OFFICIAL] S:NX-47857 / 48409 / 45819: Beauty Essentials = MFC + Hair + Face coupons; Convenience Essentials = SP Reset, AP Reset, Selective 5-slot Coupon, 10 Safety Charm Exchange Coupons, 10 Super Megaphone Exchange Coupons; Pet Booster Essentials = Auto HP / Auto MP / Auto Move / Expanded Auto Move skills + 30 Premium Pet Food Exchange Coupons. All three packs and *their contents* are untradable, but **Water of Life is not in any of them**. Not in Rot 3, Black Friday, or Aurora crate tables (no mention in `cash-shop/probability-tables.md` or the gp crate pages). Not a check-in reward (Day 1 is Snail + Pet Food, not Water of Life) [OFFICIAL] S:NX-48552 / 48255. Aurora Stamp Deals (Nov 23 → Dec 9) sell a Turkey Exchange Coupon and Baby Turkey Carriage, not Water of Life [OFFICIAL] S:NX-48409. Not in the cached MeowDB NPC shop dump.

- (d) **Supply can change from the Cash Shop itself.** Standing CS sale at 2,000 NX, still badged **Available in Cash Shop** on MeowDB at 01:42 CET 2026-11-28 [COMMUNITY]; official evergreen listing since S:NX-45819 with no later removal notice in S:NX-47857 / 48409 / 49052. KB `cash-shop/current-rotation.md` last re-verified 2026-11-27 08:55 CET: no MSCW post after S:NX-49052 (Nov 24); this add-on did not re-scrape the Nexon CMS overnight. The unused item lasts 30 days and becomes untradable under 25 h [COMMUNITY]. The Turkey pet stamp deal can raise *demand* for a 30-day extension; it does not add Water of Life supply. No NPC shop sale found. Because CS supply is always on and a store buy cannot be resold, a player-store alert would be competing with 2,000 NX retail and with trade-once inventory — **CAUTION**, and rule 2 is the cleaner exclude.


## Trade QA check 2026-11-28 01:53 CET: clean-slate NX basket (ME-12)

First-owner sell check for the Chief of Staff. The clean-slate plan (`strategy/clean-slate-plan-2026-11-28.md`) would buy these from the Cash Shop on the existing account (Aramo) and list them for mesos. **Information only — not a buy, sell, or price recommendation.** market.db opened read-only. MeowDB item pages fetched 2026-11-28 01:51–01:52 CET with ≥11 s gaps (cached Cash API + official notice copies used first). meso.watch not used; private/ untouched. No alerts applied.

**Basket total [COMPUTED]:** 11 × 1,700 + 4 × 2,500 + 4 × 2,500 + 2 × 3,000 + 1 × 2,000 = **46,700 NX**. That matches the plan’s “Concrete basket (46,700 NX)” and the 46.7k figure. The plan’s heading “47,400 NX” / “Ryan has 47,400” is the wallet, not the basket sum (700 NX would be left over). Unit NX prices all match official S:NX-45819 (reprinted in S:NX-46362 / 46602 / 47031 / 47069) and MeowDB.

**Name caution:** the 1,700 NX line is **Mystery Hair Color Coupon** (5151000), not Signature Hair Color Coupon (5151100, 4,500 NX) and not Mystery Hair Coupon the *style* coupon (5150000, 5,500 NX, 14-day). The plan table uses the correct name; the shorthand “11 Hair Color” is easy to mix up.

**Account-level lock (applies on top of every item below).** The 96-hour Cash-item restriction starts at an account’s **first** NX purchase, not on every later buy. Official Discord, Nov 4: “following an account’s first NX Cash purchase,” 48 h → 96 h; “Cash items cannot be gifted or sold during this period. This restriction lifts automatically after 96 hours.” [OFFICIAL via mirror] S:CCPLZ-TRADE-1104, as recorded in `second-account-shop.md`. S:NX-47580 (nexon.com, unscheduled maintenance 2026-11-04; body re-fetched 2026-11-27) refers to the same restriction as already existing (“Following a first-time NX purchase, Megaphones can no longer be used during the 96-hour Cash item trade restriction … all characters on the account in that world”). **No per-purchase hold is documented.** An existing account that has already bought NX, and whose first purchase was more than 96 hours ago, is not re-locked by this buy. Whether Aramo’s first NX purchase is already past that window is **UNSURE** from sources in this pass (needs the account’s first-NX date). If the 96 h is still running, none of these Cash items can be gifted or sold until it lifts. The plan’s phrase “96 h on a NEW account only” is slightly loose: a long-existing account making its *first* NX buy would also be locked.

**Official tradability:** S:NX-45819 / 47857 / 48255 / 48409 list prices, durations, and effects but do **not** say tradable / trade-once / untradable on these standalone rows. Pack text is the exception (below). Trade-once and 25 h wording below is [COMMUNITY] MeowDB unless noted. Later CS posts (S:NX-47857, S:NX-48409) do not relist this evergreen catalog and do not announce a removal. MeowDB still badges all five **Available in Cash Shop** as of 01:51–01:52 CET 2026-11-28. KB `cash-shop/current-rotation.md` last re-verified 2026-11-27 08:55 CET; CMS index last checked 2026-11-28 00:02 CET (`second-account-shop.md`): newest MSCW post still S:NX-49052 (Nov 24). This pass did not re-scrape the CMS after 00:02.

Confirmed sales use `quantity>=1 AND (quantity_raw>=1 OR (quantity_raw IS NULL AND time_to_sell IS NOT NULL))`. “24h median” is the median of confirmed sales in the 24 hours ending at the tape’s max `sold_at` (2026-11-28 01:23 CET), the same cutoff the plan used at 01:23. Counts and medians are evidence that copies sell; they are not a market call.

### 5151000 Mystery Hair Color Coupon ×11 — **SELLABLE** (first owner; TRADE-ONCE)

- MeowDB 1515. Official: 1,700 NX, Duration 14 days, random hair color at the Hair Salon. Belgium / Slovakia / Brazil cannot buy Mystery items [OFFICIAL] S:NX-45819.
- MeowDB (01:51 CET): badge **Tradeable once**, “One bought from another player cannot be resold,” “cannot be traded when it expires in under 25 hours,” **Available in Cash Shop**, **1,700 NX**, **Lasts 14 days**. [COMMUNITY] S:MEOWDB-1515.
- A CS-bought unused copy can be listed or traded **once** by the first owner, until 25 h remain on the 14-day timer. The buyer cannot resell. Not in Beauty / Convenience / Pet Booster packs.
- Tape [COMPUTED]: **2,455** confirmed sales (3,197 rows); 24h median **62,000** (n=96); 7d median 59,999 (n=554). Matches the plan’s 62.0k (96).

### 5152100 Signature Eye Color Coupon ×4 — **SELLABLE** (first owner; TRADE-ONCE)

- MeowDB 2730. Official: 2,500 NX, Duration 14 days, chosen eye color at Plastic Surgery [OFFICIAL] S:NX-45819. Not a “Mystery” item (the regional Mystery-item ban is not written on this row).
- MeowDB (01:51 CET): same confirmed trade-once template as the Hair Color coupon, including the 25 h lock; **Available in Cash Shop**, **2,500 NX**, **Lasts 14 days**. [COMMUNITY] S:MEOWDB-2730.
- First owner can list once, until 25 h remain. Not in the Essentials packs.
- Tape [COMPUTED]: **1,948** confirmed (2,658 rows); 24h median **83,000** (n=80); 7d median 78,999 (n=434). Matches the plan’s 83.0k (80).

### 5190001 Auto MP Potion Skill ×4 — **SELLABLE** (first owner; TRADE-ONCE)

- MeowDB 1531. Official standalone CS: 2,500 NX, Duration **Permanent** [OFFICIAL] S:NX-45819. Also a Pet Booster Essentials content; that pack and *its contents* are untradable [OFFICIAL] S:NX-47857 / 48409 / 45819. MeowDB catalog has a single id 5190001; pack copies with this id would not be listable, but a standalone CS purchase is the first-owner copy checked here. The page has no Untradeable badge and no Pet Booster note [COMMUNITY] S:MEOWDB-1531, 01:52 CET.
- MeowDB: badge **Tradeable once** plus “One bought from another player cannot be resold.” **Permanent**, so **no 25 h expiry lock** (that sentence is absent). **Available in Cash Shop**, **2,500 NX**. [COMMUNITY]
- These are **not** account-bound or untradeable when bought from the Cash Shop. (The “auto potion skills are often untradeable” watch applies to the *pack* copies, not the CS row.)
- Tape [COMPUTED]: **3,119** confirmed (4,633 rows); 24h median **82,999** (n=118); 7d median 78,999 (n=564). Plan’s 83.0k (118) is rounding.

### 5190003 Expanded Auto Move Skill ×2 — **SELLABLE** (first owner; TRADE-ONCE)

- MeowDB 2135. Official standalone CS: 3,000 NX, Duration **Permanent**; “Triples your pet's auto move distance. Can only be used on pets with the Auto Move Skill.” [OFFICIAL] S:NX-45819. Same Pet Booster pack exception as Auto MP (untradable pack copies; CS standalone is the sellable first-owner copy).
- MeowDB (01:52 CET): badge **Tradeable once** plus “cannot be resold.” Permanent, **no 25 h lock**. **Available in Cash Shop**, **3,000 NX**. Description also says “Cannot be stacked.” [COMMUNITY] S:MEOWDB-2135.
- Tape [COMPUTED]: **3,461** confirmed (5,292 rows); 24h median **93,999** (n=98); 7d median 91,899 (n=632). Plan’s 94.0k (98) is rounding.

### 5180000 Water of Life ×1 — **SELLABLE** (first owner; TRADE-ONCE)

- Reuses the ME-11 add-on (01:43 CET). MeowDB 1529: **Tradeable once** + “cannot be resold” + 25 h lock; unused item **Lasts 30 days**; **Available in Cash Shop**, **2,000 NX**. [COMMUNITY] S:MEOWDB-1529, 01:42 CET. Official lists 2,000 NX, Duration 30 days, and the +30-day / Mar-the-Fairy effect, silent on tradability [OFFICIAL] S:NX-45819. Not in any Essentials pack.
- Tape [COMPUTED]: **4,579** confirmed (6,584 rows); 24h median **65,000** (n=219); 7d median 64,999 (n=1,231). Matches the plan’s 65.0k (219). (24h max 639,999 is an outlier; the median is unaffected.)


## Trade QA check 2026-11-28 02:20 CET: Dark Shadow 1040067, slots=7 / luk>=4
- 7 slots is the clean count, so scrolled copies can't match (unlike Pilfer's 0-slot rule). All 5,178 matching confirmed sales have only the luk, wdef and slots keys [VERIFIED].
- luk 4: n=4,743, median 75,000, 58 at ≤38.5k. luk 5: n=435, median 189,999, 0 at ≤38.5k. Use the luk-4 median as the reference price.
- The syntax {stat:{min}} with no max means no upper bound; it was used by the earlier 5957 and 5954 alerts. How the provider handles a missing key is unverified.

## Trade QA check 2026-11-28 02:25 CET: ordinary equips (ME-11 round 2)

Item-level check of Dark Cleave, Work Gloves (alert 6803), Korean Fan, Steel Avarice, and Blue Sauna Robe, for Trade QA. Same method as ME-11: market.db opened read-only; confirmed sales use `quantity>=1 AND (quantity_raw>=1 OR (quantity_raw IS NULL AND time_to_sell IS NOT NULL))`. MeowDB item pages fetched 2026-11-28 02:24–02:25 CET with ≥11 s gaps (cached `equips.json` / Equip API used first; pages under `knowledge/_raw/meowdb/pages/item-db-1498.html` etc.). Wiki quest pages queried the same morning. meso.watch not used; private/ untouched. No alerts applied. Counts and medians are evidence, not a market call.

**Tradeability, all five:** MeowDB badge is **Tradeable** (not “Tradeable once”; no “cannot be resold”; not Untradeable) [COMMUNITY] S:MEOWDB pages 1498 / 1435 / 572 / 695 / 1105, 2026-11-28 02:24–02:25 CET. All `is_nx=0`. No pack or cash-shop copy found on these ids. **Ruling: FREELY TRADEABLE** and store-sellable [COMMUNITY] + store-sale evidence [COMPUTED]. Quest copies, where they exist, use the same id and are not flagged untradeable on the quest pages or MeowDB [COMMUNITY] S:WIKI 2026-11-28.

**labels.json exclusions / do_not_suggest / deleted_notes** (file `updated_at` 2026-11-28 01:51:14 CET): none of these five names or ids appear. `exclusions` has (1) `Black Sack:*` and (2) a `do_not_suggest` list of eight specific equip alerts (5954 Fairy Wand, 5965 Brown China Pants, 5973 Pan Lid, 5992 Black Napoleon, 6147 Mystic Shield, 6159 Pink-Flowered Earrings, 6187 Brown Guiltian, 6188 Steel Pow) added 2026-11-26 21:15 CET with reason “Ryan moving off equips … scrolls and NX only.” That list does **not** include these items. `deleted_notes` only has alerts 6148 and 6161 (trade-once, 2026-11-26). Work Gloves alert **6803** is a later equip exception (“approved by Ryan 01:13”); its `state` is `disabled (paused all 2026-11-28 01:51:14 CET, until resumed)` — a global pause, not an item exclusion.

Base ranges below are MeowDB clean/average ± classic 10% cap-5 [COMMUNITY] S:TEAM-MEOWDB `equips.json` built 2026-11-26 01:04 CET, except where the tape and wiki disagree (Blue Sauna Robe).

### 1082063 Dark Cleave — **OK** to trade; **CAUTION** on the rule (luk 4 vs 5 and crit 2 vs 3)

- (a) Single id **1082063**. MeowDB 1498, badge **Male + Female** (unisex, no second id). Do not use Red Cleave 1082061 or Gold Cleave 1082062. market.db name `Dark Cleave`.
- (b) FREELY TRADEABLE. Source **craft** only [COMMUNITY]. Confirmed store sales **7,877** (11,624 rows); 2,237 listing rows / 1,650 shops [COMPUTED].
- (c) Clean slots: **5**.
- (d) Confirmed `sales.stats` keys (n=7,877): `luk` 7,877, `slots` 7,877, `wdef` 7,877, `crit_rate` 7,261 (616 omitted), `watk` 555, `acc` 37. Tape uses `crit_rate`, not `critRate`. Listings use the same names.
- (e) Recommended premium rule (labels.json syntax):
  `{"slots":{"min":5,"max":5},"luk":{"min":5,"max":5}}`
  Optional tighter floor: also `"crit_rate":{"min":2}`.
  Evidence on clean 5-slot (5,700 of 7,877 confirmed) [COMPUTED]:
  - luk 4 = **5,619**; luk 5 = **36**; luk 3 = 45. This is a Dark Shadow-style split, even more lopsided.
  - `{"slots":{"min":5,"max":5},"luk":{"min":5,"max":5}}`: **36** sales, median **399,999**, min 19,999, p5 30,000. Mixed crit inside this floor: 23 have crit_rate 2, 9 have 1, 2 have 3, 2 omit the key. Adding `crit_rate` min 2 cuts it to **25** sales, median 444,444.
  - Common tier `{"slots":{"min":5,"max":5},"luk":{"min":4,"max":4},"crit_rate":{"min":2,"max":2}}`: **5,031** sales, median **49,899**, p5 41,777. A slots-only 5-slot rule (5,700 sales, median 49,899, max 1,111,111) is almost this mass plus the 36 luk-5 and 34 crit-3 premiums — **flag dispersion** if slots are pinned without a luk/crit floor.
  - crit_rate 3 on 5-slot: 34 sales, median 349,999 (another scarce premium).
  - 503 five-slot sales omit `crit_rate`; their median is also 49,899 (same as crit 2). Whether those are a true 0 (below the MeowDB 1–3 range) or a missing-key gap is **UNSURE**. Requiring `crit_rate` min 2 excludes them.

### 1082000 Work Gloves — **OK** (6803 slots + crit_rate confirmed; **CAUTION** on the cap vs the tape)

- (a) Single id **1082000**. MeowDB 1435, badge **Male + Female**. market.db name `Work Gloves`. Alert **6803** already points at this id.
- (b) FREELY TRADEABLE. Sources: mob (Stirge), Tailoring craft, and two quests — Andre's Request (Nella, Lv 10, qty 1) and John's Present (Deep Forest of Patience; Work Gloves is the **Beginner** job reward; other jobs get Dark Clench / Dark Manute / Dark Garner / Steel Pow) [COMMUNITY] S:MEOWDB-1435, S:WIKI 2026-11-28. Same id for quest, drop and craft. Quest pages have no untradeable note. Quest copies are **not** fixed-stat: clean 5-slot sales still spread across crit_rate 1/2 and wdef 5–7. Confirmed store sales **1,188** (1,474 rows); 5,782 listing rows / 4,714 shops [COMPUTED].
- (c) Clean slots: **5**.
- (d) Confirmed keys (n=1,188): `slots` 1,188, `wdef` 1,188, `crit_rate` 1,181 (7 omitted), `watk` 198, `matk` 17, `acc` 4. Tape key is `crit_rate`.
- (e) Alert 6803 rules, confirmed against the tape:
  `{"slots":{"min":5,"max":5},"crit_rate":{"min":2}}`
  Clean slots match (5). `crit_rate` is the correct key. On 5-slot (808 sales): crit_rate 2 = **220**, crit_rate 1 = 581, omitted = 7; none of the 5-slot rows have crit_rate above 2 (MeowDB range 0–2, avg 1), and none have `watk`/`matk`/`acc` (those appear only on scrolled, reduced-slot copies). The 6803 profile is therefore the top clean roll, all unscrolled.
  Evidence [COMPUTED]: **220** confirmed sales, median **699,999**, min 300,000, p5 649,999, p25 688,888, p95 778,888, max 899,999. No sub-10k tail; one print at 300,000 is the only one far below p5.
  **Cap flag (not a price call):** 6803 `max_price` is **559,999**. **219 of the 220** confirmed profile sales are *above* that cap; only the 300,000 print would match. The slots + crit_rate rule itself is right; the cap sits below almost the entire observed profile.
  **Dispersion if unfiltered:** 5-slot with no crit floor has median **2,000** (the 581 crit-1 copies cluster around 1,999, near NPC 1,200). Do not pin slots without `crit_rate` min 2.

### 1332013 Korean Fan — **OK** (pin slots 7 and a WATK floor; 58 vs 59 vs 60 are mixed tiers)

- (a) Single id **1332013**. MeowDB 572, badge **Male + Female**. market.db name `Korean Fan`. No colour sibling.
- (b) FREELY TRADEABLE. Source **mob** only [COMMUNITY]. Confirmed store sales **586** (725 rows); 3,553 listing rows / 2,886 shops [COMPUTED].
- (c) Clean slots: **7**.
- (d) Confirmed keys (n=586): `slots` 586, `watk` 586, `acc` 550 (36 omitted, consistent with a 0 roll), `avoid` 544 (42 omitted). Listings match. Tape uses `watk`.
- (e) Recommended rule:
  `{"slots":{"min":7,"max":7},"watk":{"min":58,"max":58}}`
  MeowDB WATK 55 (50–60). Observed 7-slot WATK is 51–60 (no 50 in this confirmed set); 7-slot n=374 of 586.
  Evidence [COMPUTED]:
  - watk **58** exactly: **30** sales, median **222,222**, min 180,000, p5 190,000, max 290,000 (tight).
  - watk 59: 6 sales, median 449,999.
  - watk 60: 2 sales, 900,000 and 950,000.
  - `watk` min 58 with no max (38 sales, median 233,333, max 950,000) **mixes those three tiers** — same kind of split as luk 4 vs 5. Prefer max=58, or separate rules for 59/60.
  - 7-slot watk 55 (the average): 108 sales, median 39,999 — a different, much cheaper band. A slots-only 7-slot rule would mix 51–60 and **disperse** heavily (watk≥55 median 60,000 vs watk≥58 median 233,333).
  Acc 2 / avoid 2 on 7-slot (26 / 34 sales) are not the value driver vs WATK; they are not required in this rule.

### 1472014 Steel Avarice — **OK** (pin slots 7; WATK 30 vs 31 are mixed tiers; do not drop the slot pin)

- (a) Single id **1472014**. MeowDB 695, badge **Male + Female**. market.db name `Steel Avarice`. Do not use Blood 1472015, Adamantium 1472016, or Dark 1472017 Avarice.
- (b) FREELY TRADEABLE. Sources **mob** and **craft** [COMMUNITY]. Confirmed store sales **786** (1,008 rows); 4,046 listing rows / 3,483 shops [COMPUTED].
- (c) Clean slots: **7**.
- (d) Confirmed keys (n=786): `slots` 786, `watk` 786 only. Listings match. No other stat keys on this item.
- (e) Recommended rule:
  `{"slots":{"min":7,"max":7},"watk":{"min":30,"max":30}}`
  MeowDB WATK 28 (25–31). Observed 7-slot WATK is exactly 25–31 (443 of 786 confirmed); every 7-slot row is `slots`+`watk` only.
  Evidence [COMPUTED]:
  - watk **30** exactly: **27** sales, median **125,000**, min 99,999, p5 99,999, max 250,000.
  - watk 31: 6 sales, median 300,000 (a higher, thin tier). A `watk` min 30 with no max (33 sales) mixes 30 and 31.
  - Common clean roll watk 28: 287 sales, median 34,000; watk 29: 63 sales, median 49,999. A slots-only 7-slot rule (443 sales) mixes 25–31 and **disperses**.
  - **0-slot pollution if slots are not pinned:** 302 zero-slot sales, 264 of them at watk **35** (scrolled ATT). Those are outside 25–31 and must not enter a clean-WATK filter.

### 1050010 Blue Sauna Robe — **OK** (fixed-stat quest copy, tradeable; slots 10 is enough)

- (a) **Male** id **1050010** Blue Sauna Robe (MeowDB 1105, badge **Male only**). **Female** counterpart is a *different colour and id*: **1051004 Red Sauna Robe** (MeowDB 1111). Same quest, gender-split rewards [COMMUNITY] S:WIKI Returned Secret Book, S:MEOWDB-1105, `quests/README.md`. market.db names match. Do not mix the two ids; a name search for “Sauna Robe” would pull both.
- (b) FREELY TRADEABLE. Quest-only (Returned Secret Book, last step of Mr. Wetbottom's Secret Book; Ronnie → Mr. Wetbottom, Lv 32, qty 1, Blue for male / Red for female) [COMMUNITY] S:WIKI, S:MEOWDB-1105, S:QUESTS-README. Quest pages have no untradeable note. **Quest copies are fixed-stat, not rolled.** Every one of the **910** confirmed 10-slot Blue sales has the same stats: STR 1, DEX 1, INT 1, LUK 1, HP 10, MP 10, WDEF 75 [COMPUTED] S:MARKET-DB. Wiki infobox and MeowDB description use those same fixed numbers [COMMUNITY]. The `equips.json` 0–2 all-stat / WDEF 70–80 ranges are the classic 10% cap-5 formula around those averages; they are **not** observed on clean 10-slot sales (0 of 910 differ). Confirmed store sales **1,548** (2,169 rows); 5,902 listing rows / 4,469 shops [COMPUTED].
- (c) Clean slots: **10**.
- (d) Confirmed keys (n=1,548): `str`, `dex`, `int`, `luk`, `hp`, `mp`, `slots`, `wdef` all 1,548; `mdef` 17 (scrolled). Listings match. HP and MP are 10 on *every* confirmed sale, including scrolled ones.
- (e) Recommended rule:
  `{"slots":{"min":10,"max":10}}`
  Evidence [COMPUTED]: **910** confirmed sales, *all* the canonical fixed stats above, median **50,000**, min 15,000, p5 39,999, p25 47,000, p95 66,950, max 111,111. A few cheap prints (min 15,000) sit under p5; the band is otherwise tight. Extra floors (`str`/`dex`/`int`/`luk` min=max 1, `wdef` 75, `hp`/`mp` 10) would match the same 910 rows and are optional. Do **not** set a clean luk/str/dex/int floor of 2 — that 2/2/2/2 “godly” does not appear on any 10-slot sale in this tape.
  0-slot / 9-slot rows are scrolled (luk 4, 7, 10, …) and include extreme prices (0-slot max 17,000,000); the slot pin keeps them out.
- (f) Red Sauna Robe 1051004: **0 confirmed sales** on tape, but 1,792 listings / 1,552 shops, last_seen 2026-11-28 02:23 CET. Same coverage-gap pattern as female Dark Shadow (listings exist, sales not on the tape). It does not pollute 1050010 prices. Why sales are absent is **UNSURE**. Red’s trade badge was not page-checked this pass (wiki trade language is the same quest, no untradeable note).


## Dropping items for a trade-locked alt (2026-11-28 11:00 CET)
- **A trade-locked character cannot trade or drop items.** The only exception is Kerning City PQ coupons and passes. Sources: [OFFICIAL] S:NX-47098, which fixed locked accounts being unable to drop KPQ coupons and passes (implying other drops stay blocked); [COMMUNITY] sixpath.wiki/faq, accessed 2026-11-28.
- **Picking up other players' drops** is officially blocked only for accounts in debt (v1.1.0) [OFFICIAL] S:NX-47298. No source says a trade-locked, debt-free character is blocked from picking them up. **UNVERIFIED** either way.
- **Ownership and despawn timers for player-dropped items:** no MSCW source found. In classic Maple, player drops are free for anyone to loot right away and despawn after a few minutes. **UNVERIFIED** for MSCW.
- **Risk:** Nexon's Nov 4 trade-lock notice says "Accounts found evading these restrictions will face enforcement action." [OFFICIAL via Discord mirror] S:CCPLZ-TRADE-1104. Dropping an item so a locked alt can pick it up is a way around the lock. Moving items between your own accounts is otherwise not addressed. The Debt System targets "unfair trading."
