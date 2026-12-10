"""Adds today / verdict / evidence / where_looked to statements.json -> rows.json.

Verdicts rest on audit/snapshot/*.txt (taken Dec 10, 2026, 20:48-20:55 UTC).
"met" only when a snapshot shows the thing actually happening or present.
"""
import json
import os

HERE = os.path.dirname(__file__)
SNAP = os.path.join(HERE, "snapshot")


def checked_at(name):
    with open(os.path.join(SNAP, name), encoding="utf-8") as f:
        first = f.readline().strip()
    return first.split("checked_at:", 1)[1].strip()


V = {}


def v(i, verdict, today, refs=(), where=""):
    V[f"S{i:03d}"] = (verdict, today, list(refs), where)


MET, PART, NOT, UNK = "met", "partly", "not yet", "UNKNOWN"

# ---- How we work
v(1, MET, "Nothing in the system buys, scrolls or lists in game; every buy/sell path is Ryan's tap or entry (hit-card buttons, + Log, Scroll job form).", ["site_ui.txt", "site.txt"])
v(2, MET, "No NX or RMT play or alert exists: plays.json and the 54 alerts are all meso-market items.", ["plays.txt", "alerts.txt"])
v(3, PART, "Changes are told in the chat session and listed on the Status tab's RECENT CHANGES (date only, no time). When Ryan is not in the chat there is no push for a change, so \"right after\" depends on him opening the site.", ["repo.txt", "site_ui.txt"])
v(4, MET, "Claude changed code, schedules and alert drafts on Dec 10 without asking (site v34-v45, server jobs, 9 lucky-roll alerts), each tied to analysis or Ryan's requests.", ["site.txt", "repo.txt"])
v(5, PART, "Rollback: every site version has a recorded rollback (20 entries). Historical tests: plays re-checked on a 7-day window. Trial without live alerts: alerts have stayed off. Independent review: none run on the new system yet (this audit's final review will be the first).", ["repo.txt", "plays.txt", "alerts.txt"])
v(6, PART, "The Status tab and scroll doc label what is unverified (\"PRE-PATCH REFERENCE\", UNKNOWN items), but the alert switch path with the switch ON has never run, so 'working' claims about it are untested in practice.", ["site_ui.txt", "ops.txt"])
v(7, MET, "Open problems that need Ryan are listed with him as owner (trade-window fee, Ben's shop limit); everything else is owned by Claude or mesos.watch.", ["site_ui.txt"])
v(8, PART, "Shared records exist (repo, Status tab problems with owners, ledger). There is only one agent now, so agent-to-agent coordination doesn't apply; task objective/status/next action is not kept in one shared task record.", ["site_ui.txt", "repo.txt"], "Looked for a task/status record in the repo, Notion audit tree and site Status tab.")
v(9, MET, "Code, docs, ledger copy and data notes are in the private GitHub repo (origin/main = local main); ledger.csv and market.db are on the server Ryan pays for.", ["repo.txt", "server.txt"])
v(10, PART, "Everything now runs on Claude. No provider comparison was recorded, so whether Claude 'progresses the mission better' is a judgment, not a measured result.", ["repo.txt"], "Looked in repo docs and Notion audit tree for a comparison write-up.")
v(11, UNK, "No scoring of opportunities found, mistakes made or maintenance load exists yet; no post-patch trades have happened to score.", ["data.txt", "ledger.txt"], "Repo, site Status/Bank/Ledger tabs, Notion audit tree.")
v(12, NOT, "No fair Grok-vs-Claude comparison on the same task was run or recorded; the project moved to Claude.", ["repo.txt"], "Repo docs, Notion Maplestory Market Audit (23 pages, all Dec 9 bot reports and reviews).")
v(13, PART, "CLAUDE.md plus goals/context/systems/migration act as the brief and plan; no single 'master brief for Lead' or independent review of the bots was delivered as such.", ["repo.txt"], "Repo root docs and Notion audit tree.")
v(14, PART, "This brainstorming session is the first time the system asked Ryan structured questions since the interview; there is no standing practice for it.", ["repo.txt"], "Repo history and this session.")
v(15, PART, "One Claude runs everything and makes routine changes without approval; there is no team of specialist bots. SOP §3 allows that.", ["repo.txt", "site_ui.txt"])
v(16, NOT, "No real use yet: no post-patch purchases, scroll jobs or sales went through the system (0 taps, 0 scroll jobs, no ledger journal).", ["site.txt", "ledger.txt"])
v(17, UNK, "The trial has not started: alerts have been off since Dec 8, and no shopping session has run on the new system.", ["site.txt", "alerts.txt"], "D1 switch state, mesos.watch alert sends, ledger.")
v(18, MET, "Plays carry PRE-PATCH tags, sample sizes and low cases; Status separates listing and sale health; Shop shows UNKNOWN where no post-patch sales exist.", ["site_ui.txt", "plays.txt"])
v(19, PART, "UNKNOWN is used widely (Shop confidence, Alerts profit, open problems). But the Shop shows 'Total profit (model) ESTIMATE 0' while all 4 items have no model price: a zero standing in for an unknown.", ["site_ui.txt"])
v(20, UNK, "No copy-and-paste prompts have been produced for Ryan since the move to Claude, so there is nothing to check.", [], "Repo, Notion, this session.")
v(21, NOT, "Day 1 of the 1-2 week window (interview Dec 9, setup Dec 10). The bot side runs, but it cannot be judged as perfected until mesos.watch has post-patch data.", ["data.txt", "server.txt"])
v(22, NOT, "Ryan can't shop from the system yet: the feed has no post-patch data, so a global hold is on and alerts are off.", ["data.txt", "site_ui.txt"])
v(23, PART, "Changes are logged in git (31 commits) and on the Status tab. Ledger corrections keep a hand-set status file, but ledger_journal.jsonl doesn't exist yet, so the correction trail has never been exercised.", ["repo.txt", "ledger.txt"])
v(24, UNK, "No incident has happened on the new system yet, so the process is untested.", ["ops.txt"], "ops logs, Status tab problems.")
v(25, NOT, "No competitor-strategy work found.", [], "Repo analysis/, Notion audit tree, site Plays tab.")
v(26, PART, "Sources used: mesos.watch sales and listings, equip roll stats (meowdb + wiki), and notes. Game news and other sources are not fed in live.", ["site.txt", "plays.txt"], "D1 kv equip/itemlist sources, analysis scripts.")
v(27, MET, "No secrets in tracked files; the mesos.watch token is read from the Mac keychain at call time; the snapshot scan finds no secret-like strings.", ["repo.txt", "alerts.txt"])
v(28, PART, "The collector paces itself under the shared 18,000 pool (11,021 left today, 8 refused calls). No documented report says whether quota protection is guaranteed or best-effort.", ["data.txt"], "collector README and Status tab.")
v(29, NOT, "Of the four together, none is working yet: plays are pre-patch, alerts are off, the recovery plan is untested, and there is no post-patch profit.", ["plays.txt", "alerts.txt", "recovery.txt", "ledger.txt"])
v(30, NOT, "Ryan has not run a session on the system yet; the market feed is still down.", ["site.txt", "data.txt"])
v(31, MET, "Claude runs the collector, relay, switch, bridge, sync and watcher jobs, deploys the site, and keeps the docs.", ["server.txt", "site.txt"])
v(32, MET, "All market data and alerts come from api.mesos.watch.", ["alerts.txt", "data.txt"])
v(33, PART, "Cloudflare API and D1 reads, GitHub fetch and Notion reads worked during this audit. Google Drive was not exercised.", ["site.txt", "repo.txt"], "Drive not used in this audit.")
v(34, MET, "v45 is live, and the live site carries fixes from the Dec 9 review list (read-only label on every tab, ESTIMATE badge, sync ages).", ["site.txt", "site_ui.txt"])

# ---- Cost
v(35, PART, "No subscription started by Claude was found. Cloudflare billing (HTTP 403), the DigitalOcean invoice, droplet backups and the domain renewal price are UNKNOWN, so this can't be fully confirmed.", ["cost.txt"], "Cloudflare zone/registrar/subscriptions API, mesos.watch credits; no DigitalOcean access.")
v(36, PART, "The project's own costs come to about $121/mo (Claude 20 + Notion 24 + mesos.watch 65 + DO 12), under $150. If Grok's $200 is still paid, the total is about $321. Grok status: UNKNOWN.", ["cost.txt"], "Interview, migration.md; Grok billing not visible to Claude.")
v(37, MET, "Nothing was cut to save resources: the collector uses about 5-10k calls a day of the pool.", ["data.txt"])
v(38, UNK, "Claude's own usage per month and whether this setup costs less AI spend than before is not measured.", ["cost.txt"], "connectors.md L7 (plan headroom UNKNOWN); no usage log.")
v(39, NOT, "No cutback review was done: Grok's $200/month is left as Ryan's decision with no recommendation.", ["cost.txt"], "migration.md L9, repo docs.")
v(40, MET, "One token is in use on the 18,000 pool; no key or pool change was made without Ryan.", ["data.txt", "alerts.txt"])
v(41, NOT, "No per-service cost and contribution tracking exists.", ["cost.txt"], "repo, Status/Bank tabs.")

# ---- Data
v(42, PART, "The automatic global hold is ON because there is no post-patch data, and Status says so. But the switch has been OFF since Dec 8, so all 54 alerts are paused as 'user'; the stale-data hold has never been the thing stopping a live alert.", ["site_ui.txt", "ops.txt", "alerts.txt", "site.txt"])
v(43, NOT, "No alert has been tuned on post-patch prices: all 54 caps are pre-patch, and profit at cap is UNKNOWN.", ["site_ui.txt", "alerts.txt"])
v(44, MET, "The DB keeps seen_at/sold_at (source) apart from first_seen/last_seen/fetched_at (ours), and freshness is judged by seen_at.", ["data.txt"])
v(45, MET, "Plays price results from sales only; the Shop gives no price without 3 post-patch sales.", ["site_ui.txt", "plays.txt"])
v(46, MET, "Each play names the roll to buy at and a max price for the clean copy.", ["site_ui.txt"])
v(47, MET, "Every play is tagged PRE-PATCH, Status shows 'Not usable for alerts right now', and the Shop shows UNKNOWN.", ["site_ui.txt"])
v(48, MET, "Status lists the listings feed, sales feed and collector separately, with the SOP caveats written out.", ["site_ui.txt"])
v(49, MET, "The plays banner reads 'History, not current prices', with the window dates.", ["site_ui.txt", "plays.txt"])
v(50, PART, "The watcher checks hourly and rebuilds plays when sales return. Game news is not monitored, and no alert has been edited from trends yet.", ["ops.txt"], "server/ops, site Status.")
v(51, PART, "The collector has run since Dec 10 08:50 UTC. The outage since the Dec 9 patch shows on Status ('never (before the patch)'), but no gap log covers the old box's downtime.", ["server.txt", "site_ui.txt"], "Status tab, collector tables.")
v(52, NOT, "No backup job, backups folder or cron exists on the server, and none on the Mac either.", ["server.txt"], "Server systemd timers, crontab, /workspace/maple; Mac ~/Library/LaunchAgents and crontab.")
v(53, UNK, "No backtest was quoted after the move; plays use sales medians, not fill backtests.", ["plays.txt"], "analysis/, Plays tab.")

# ---- Alerts
v(54, PART, "The switch exists and the server acknowledges it (last ack: applied). It was last pressed Dec 8, before the new switch job existed, so the button-to-alerts-on path has never been used.", ["site.txt", "ops.txt"])
v(55, MET, "The switch is OFF and 0 of 54 alerts are active on mesos.watch.", ["alerts.txt", "site.txt"])
v(56, NOT, "No alert has been edited on a schedule; caps are frozen at pre-patch values while data is down.", ["alerts.txt"], "ops logs, Status changes.")
v(57, UNK, "Untested: there has been no shopping session with edits.", ["ops.txt"], "switch.log.")
v(58, PART, "Hit cards show 'You already hold N · cost'. No automatic adjust or pause of an alert on exposure was found in the switch job's logged policy.", ["site_ui.txt", "ops.txt"], "server/ops switch policy per systems.md; switch.log.")
v(59, PART, "Hold ON is shown on Hits, Alerts and Status and logged ('switch off, hold on'). With the switch OFF, nothing has shown the hold overriding an ON switch; that rests on switch.py code.", ["site_ui.txt", "ops.txt"])
v(60, UNK, "No queue has been released yet; untested.", ["ops.txt"], "ops logs.")
v(61, PART, "2 phones are subscribed and the relay is connected, but no alert has been forwarded since the move ('last alert forwarded never').", ["site.txt", "site_ui.txt"])
v(62, MET, "Hit cards lead with CH/room, price, cap and margin; each play is a short card with profit, low case and cash needed.", ["site_ui.txt"])
v(63, PART, "Plays require profit at the low case in both the 14-day and 7-day windows, but there is no live trend guard yet because there is no post-patch data.", ["site_ui.txt", "plays.txt"])
v(64, UNK, "Not visible as a setting on the site; lucky-roll alerts exist but are switched off.", ["site_ui.txt", "site.txt"], "Alerts and Status tabs.")
v(65, MET, "The Alerts tab lists all 54 with on/off, runner count and hold reason; profit is UNKNOWN with the reason given.", ["site_ui.txt"])
v(66, UNK, "The policy can't fire while the global hold covers everything.", ["ops.txt"], "switch.log.")

# ---- Scrolling plays
v(67, PART, "The Plays tab is scroll-first: 20 plays + 9 lucky rolls. But the largest playable average is +218k, and the big shop-scroll play (~2.76M each) is locked behind Lv 52 / grade 9.", ["site_ui.txt", "plays.txt"])
v(68, PART, "Plays show per-copy cash; no batch plan (N copies + scrolls) is built.", ["site_ui.txt"], "Plays tab cards.")
v(69, MET, "Each card shows profit avg, return % and low case; sorts by profit, return and cash.", ["site_ui.txt"])
v(70, MET, "GAMBLE plays carry the reason and the sample sizes; filtered separately.", ["site_ui.txt", "plays.txt"])
v(71, MET, "Recommend, Gambles and Lucky rolls sit on one tab with filters, each with evidence lines.", ["site_ui.txt"])
v(72, PART, "The list exists and works, but every number is pre-patch and the tab itself says it's not current.", ["site_ui.txt", "plays.txt"])
v(73, PART, "Variant, cost, fee, sell rate and low case are shown. Competition (live listings) and current exposure are not on the play card.", ["site_ui.txt"])
v(74, PART, "Per-attempt cost, odds and low case are shown; destroy/unsold outcomes are covered in the doc; the per-batch view is missing.", ["site_ui.txt", "plays.txt"])
v(75, UNK, "No flip plays are listed; the old flip alerts are off.", ["site_ui.txt"], "Plays tab filters.")
v(76, MET, "The recovery rules step down to cheaper plays and say stop chasing; no 'due' language found.", ["recovery.txt"])
v(77, NOT, "No post-patch opportunity has been found because there is no post-patch data; the pre-patch best is +218k.", ["data.txt", "site_ui.txt"])
v(78, PART, "Plays and Bank show deployable 7.99M = cash 10.49M − reserve 2.5M, with cash age, and each play shows cash needed. The cash left after a play, and commitments other than scroll jobs, are not shown.", ["site_ui.txt"])
v(79, NOT, "Cromi is marked RECOMMEND: 3.33M cash for +213k avg (6% return). That is the large-investment, small-return pattern Ryan named.", ["site_ui.txt"])

# ---- Recovery
v(80, PART, "A written plan exists (scroll-opportunities.md L67-81) with a Scroll-tab hint. It is pre-patch and has never been triggered.", ["recovery.txt"])
v(81, PART, "The step-down rule (after 2 losses, switch to the cheapest calculated play) is written in scroll-opportunities.md, which itself says 'buy nothing on this list' until post-patch prices exist. It has never been used.", ["recovery.txt"])
v(82, PART, "Covers when to switch and how to cut losses; capital reserve is referenced (2.5M), but there's no rebuild schedule.", ["recovery.txt"])
v(83, PART, "Bank shows cash and commitments; the recovery plan is not tied to live cash at the time of a loss and is not on the site as a view.", ["recovery.txt", "site_ui.txt"])
v(84, PART, "Bank deducts a 2.5M reserve. Whether that covers 'restock stars and potions a few times plus a little money to play with' rests on context.md, and no recommendation exists yet (S085).", ["site_ui.txt"])
v(85, PART, "Bank says 'Your call; my recommendation comes with post-patch prices' — no recommendation yet.", ["site_ui.txt"])
v(86, MET, "Reserve is labeled provisional; cash shows its age and asks for a fresh in-game check.", ["site_ui.txt"])
v(87, MET, "Bank: 'No position limit is set; one would need testing first.'", ["site_ui.txt"])
v(88, UNK, "The Nov 28 policy.json is from the old box and not used by the new switch job.", ["server.txt"], "server ops/ (switch.py reads site switch + hold, not policy.json).")

# ---- Ledger
v(89, PART, "+ Log and hit-card 'bought' paths exist and the bridge runs, but 0 taps and no buy entries yet; only 7 hand-set status changes went through.", ["site.txt", "ops.txt"])
v(90, PART, "Held rows show a list price (e.g. 'list 280k'), but the Shop tab has no post-patch model price for any held item.", ["site_ui.txt"])
v(91, PART, "Paid and sold-after-fee are tracked, but the counts don't reconcile: ledger.csv has 583 rows and 180 with a sale date; the site shows All 228, Sold 180, and realized +601.4k over 127 sold, with no explanation. Scroll attempts aren't in the ledger (no scroll columns; scroll_steps is empty).", ["ledger.txt", "site_ui.txt", "site.txt"])
v(92, MET, "Ledger hero = realized profit; Shop's model total is badged ESTIMATE; open stock shown 'at cost, not cash'.", ["site_ui.txt"])
v(93, NOT, "No outcome review comparing recommendations with results exists.", [], "Repo, Ledger tab, Notion.")
v(94, PART, "By item yes; by strategy and by session no.", ["site_ui.txt"])
v(95, PART, "The bridge reads site taps, but there are 0 taps in D1 so far.", ["site.txt", "ops.txt"])

# ---- Site
v(96, PART, "Eight tabs cover hits, plays, scroll, bank, ledger, shop, alerts and status — most of the hub. Recovery and performance views are missing.", ["site_ui.txt"])
v(97, PART, "The Plays tab opens with What can I buy / How much can I spend / best profit; risk and next step are per card, not in the first view. The site opens on Hits, not Plays.", ["site_ui.txt"])
v(98, PART, "Plays show variant, max buy price, profit, risk, evidence and the GAMBLE label; quantity is missing.", ["site_ui.txt"])
v(99, PART, "Cash with time, reserve, scroll-job set-aside, deployable and per-item exposure are shown; committed funds for planned attempts are only scroll jobs.", ["site_ui.txt"])
v(100, MET, "Cash shows '1d ago' and a prompt to re-confirm.", ["site_ui.txt"])
v(101, PART, "The Scroll tab can record a job (needs PIN); 0 jobs recorded. Path, costs and assumptions live on Plays.", ["site_ui.txt", "site.txt"])
v(102, PART, "Status covers feed health, data age, changes and problems; no recovery alternatives view.", ["site_ui.txt"])
v(103, PART, "v45 is live with a recorded rollback (site.txt, repo.txt), and Status lists 10 changes (date only). Testing per change isn't shown, and notifying Ryan has the same gap as S003.", ["site.txt", "repo.txt", "site_ui.txt"])
v(104, UNK, "Phone layout not checked in this audit.", [], "Not tested at phone width.")
v(105, PART, "Usability, start, plays and status are there; recording buys and scrolls is untested in real use; results after the session are pre-patch only.", ["site_ui.txt", "site.txt"])
v(106, MET, "Every tab shows '🔒 Read-only · Unlock' in the header.", ["site_ui.txt"])
v(107, MET, "Ledger shows 'after 3% fee'; Shop total is badged ESTIMATE.", ["site_ui.txt"])
v(108, NOT, ".lc .v still uses nowrap + ellipsis on ledger headline numbers.", ["site_ui.txt"])
v(109, MET, "Ledger, Alerts and Shop show synced/as-of ages; the header shows the newest hit age.", ["site_ui.txt"])
v(110, PART, "Many 44px targets were added, but .chips buttons are still 38px; aria-sort is present.", ["site_ui.txt"])
v(111, NOT, "No post-patch session has run.", ["ledger.txt"])
v(112, PART, "The site loads (GET 200) and the switch is wired, but it has not been pressed since the new server job started.", ["site.txt", "ops.txt"])

v(113, MET, "Claude has server SSH, the Cloudflare API, GitHub and Notion, all used in this audit.", ["server.txt", "site.txt", "repo.txt"])
v(114, PART, "Same as S003: changes are made without waiting and noted in chat and on Status (date only); no push when Ryan isn't in the chat.", ["repo.txt", "site_ui.txt"])
v(115, UNK, "Nothing claims independent confirmation; there is no second source to compare against, so the rule has not been tested.", ["alerts.txt"], "Status tab wording; this audit's own upstream GET is the same source.")
v(116, NOT, "Nothing records how much of Ryan's time or coordination the system needs.", [], "Repo, site tabs, Notion.")
v(117, PART, "Held rows show a list price (e.g. 'list 280k') with no evidence or time beside it; the Shop has no post-patch price for any held item.", ["site_ui.txt"])


def main():
    rows = json.load(open(os.path.join(HERE, "statements.json"), encoding="utf-8"))
    missing = [r["id"] for r in rows if r["id"] not in V]
    assert not missing, missing
    for r in rows:
        verdict, today, refs, where = V[r["id"]]
        r["verdict"] = verdict
        r["today"] = today
        r["evidence"] = [{"ref": f"snapshot/{x}", "checked_at": checked_at(x)} for x in refs]
        r["where_looked"] = where
    with open(os.path.join(HERE, "rows.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(rows), "rows", dict(Counter(r["verdict"] for r in rows)))


if __name__ == "__main__":
    main()
