"""Builds audit/statements.json: every statement of Ryan's intent, merged across sources.

Source keys:
  transcript   reference/MapleStory_Interview_Transcript.txt (= Notion transcript page PDF)
  SOP          reference/MapleStory_Market_Project_SOP.txt (= Notion SOP page attachment)
  notion-strategy  Notion Memories / "MapleStory market strategy" (bullet n)
  notion-audit-mem Notion Memories / "MapleStory market audit" (bullet n)
  notion-prompts   Notion Memories / "Copy-and-paste prompts"
  notion-site-review  Notion "aramoflips.com review — 2026-12-09", Combined top 5
  memory:site-is-a-goal, memory:setup-state  Claude's saved memory notes
  CLAUDE.md goals.md context.md systems.md migration.md connectors.md SETUP-STEPS.md
"""
import json
import os

ROWS = []


def R(theme, quote, sources, drift=None, conflicts=()):
    src = []
    for s in sources.split(";"):
        doc, loc = s.strip().split("@", 1)
        src.append({"doc": doc.strip(), "locator": loc.strip()})
    ROWS.append({
        "id": f"S{len(ROWS) + 1:03d}", "theme": theme, "quote": quote,
        "sources": src, "conflicts_with": list(conflicts),
        "drift": ({"summary_doc": drift[0], "what_changed": drift[1]} if drift else None),
    })


H, C_, D, A, P, RC, L, S = ("how-we-work", "cost", "data", "alerts",
                            "scrolling plays", "recovery", "ledger", "site")

# ---- How we work --------------------------------------------------------
R(H, "Ryan's role: Make all in-game purchases, scrolling decisions, listings and sales.",
  "SOP@L13; transcript@L286 (assistant summary, confirmed by Ryan L294); CLAUDE.md@L29; notion-strategy@bullet 2; notion-strategy@bullet 29")
R(H, "Ryan will not purchase NX or participate in real-money trading.",
  "notion-audit-mem@bullet 7; notion-strategy@bullet 2",
  drift=("CLAUDE.md, goals.md", "The no-NX / no-RMT rule appears in neither summary."))
R(H, "make the change and tell me afterward. not after the shopping session, but right after the change was made",
  "transcript@L278; SOP@§2.5 L25; CLAUDE.md@L28; goals.md@L39; notion-strategy@bullet 29")
R(H, "If there is research backed reasoning behind the change then by all means, the whole point is to get to a point where I can trust them.",
  "transcript@L128-129; goals.md@L38; CLAUDE.md@L28; notion-strategy@bullet 13")
R(H, "What builds trust: testing on historical data, a trial without affecting live alerts, the ability to roll back, an independent review — \"All of the above\".",
  "transcript@L141-143 (assistant question); transcript@L152 (Ryan: All of the above); SOP@§11 L259-266; goals.md@L40; notion-strategy@bullet 15")
R(H, "Do not claim a fix is working solely because code was written. Report what was tested and what remains unverified.",
  "SOP@L274")
R(H, "Escalate to Ryan only when his decision, in-game action or spending approval is actually needed.",
  "SOP@L40; CLAUDE.md@L36")
R(H, "Agents should coordinate through shared project records rather than relying on Ryan to relay messages; each task records objective, status, evidence and next action.",
  "SOP@L26; SOP@L36-39")
R(H, "The project's data, ledger, documentation, instructions and history should remain accessible to Ryan and transferable between providers.",
  "SOP@L42")
R(H, "Ideally one provider, but always going to go the way that progresses the mission better, faster, and further.",
  "transcript@L227-228; SOP@§2.8 L28; SOP@L307; goals.md@L63; notion-strategy@bullet 23")
R(H, "Provider priorities: \"finding the money is the greatest\", \"making fewer mistakes is greater\", maintenance independence \"is great\".",
  "transcript@L251-252; SOP@L301-305; goals.md@L56; notion-strategy@bullet 27")
R(H, "I want to know who would perform this best. If its grok, then lets keep pushing with grok. If Claude could do it better, then lets direct the funding there.",
  "transcript@L205-207; transcript@L290-291; notion-strategy@bullet 21; notion-audit-mem@bullet 6",
  drift=("CLAUDE.md", "Recast as \"Claude owns everything\"; the fair Grok-vs-Claude comparison Ryan asked for is not mentioned."))
R(H, "After the interview: a master brief for Lead, a practical improvement plan, and an independent review — \"All 3\".",
  "transcript@L195-196; transcript@L205; notion-strategy@bullet 21",
  drift=("CLAUDE.md, goals.md", "The three requested deliverables are not listed in either summary."))
R(H, "Learning to use AI well is a goal in itself, and the AI should ask the right questions to help him get his thoughts out.",
  "transcript@L29-30; transcript@L101-103; goals.md@L55; notion-strategy@bullet 4; notion-strategy@bullet 10")
R(H, "All of my bots work in a cohesive unit, every bot knows their specific job extremely well ... through the main lead bot, changes become something I no longer need to approve.",
  "transcript@L23-25; goals.md@L7; notion-strategy@bullet 3; CLAUDE.md@L5",
  drift=("CLAUDE.md", "A lead-plus-specialists team became a single Claude owner; SOP §3 allows that (delegation optional), so the change is in form, not intent."))
R(H, "Judge the system by what actually happens when Ryan uses it, not by what the bots predict in reports.",
  "transcript@L256-260 (assistant, Ryan agreed L270); SOP@§13 L290; CLAUDE.md@L17")
R(H, "A losing first week does not end the trial, as long as Ryan is made aware of the decisions and why.",
  "transcript@L267-268 (assistant question); transcript@L270 (Ryan); CLAUDE.md@L25; goals.md@L41; notion-strategy@bullet 28")
R(H, "Be accurate about evidence. Separate observed facts, estimates, assumptions and unknowns.",
  "SOP@§2.2 L22; context.md@L3")
R(H, "Missing or unconfirmed data is written as UNKNOWN with where Claude looked; never substitute zero.",
  "CLAUDE.md@L34; SOP@L232; SOP@L147")
R(H, "Copy-and-paste prompts should include all necessary instructions for the recipient.",
  "notion-prompts@bullet 1",
  drift=("CLAUDE.md, goals.md", "Not carried into any summary."))
R(H, "Bot side of things perfected in the next week or two, and in-game success should snowball from there.",
  "transcript@L57-59; CLAUDE.md@L13; goals.md@L9; notion-strategy@bullet 5")
R(H, "I would like to just sit down at my computer and hop into the game and make money.",
  "transcript@L60; CLAUDE.md@L9")
R(H, "Corrections should be visible and attributable, not silently rewritten; log changes.",
  "SOP@L255; SOP@L219; SOP@L260")
R(H, "If a change causes a problem: pause the affected function, correct or roll back, notify Ryan immediately, record cause and prevention.",
  "SOP@L268-272")
R(H, "Explore competitors' likely strategies.",
  "notion-audit-mem@bullet 7",
  drift=("CLAUDE.md, goals.md", "Not carried into any summary."))
R(H, "An all in one tool that analyzes the data coming from every source I can provide it or it can find on its own.",
  "transcript@L26-28; goals.md@L8; CLAUDE.md@L5; notion-strategy@bullet 3")
R(H, "Keep credentials out of chats, shared documents and source repositories; give each component the access it needs and no more.",
  "SOP@L278-279; migration.md@L3")
R(H, "Enforce read-only access and call budgets in the system, protect the collector's share of the API pool, and report when quota protection is best-effort.",
  "SOP@L280-282")
R(H, "Progress means all of it together: opportunity list, trustworthy alerts, recovery plan, real profit. \"Otherwise we are in the same loop.\"",
  "transcript@L220-230; goals.md@L62; notion-strategy@bullet 25; CLAUDE.md@L15")
R(H, "Ryan sits down, shops, sets up his shop and logs off; he does not manage the system or approve routine changes.",
  "CLAUDE.md@L23; transcript@L60-65")
R(H, "Claude owns everything MapleStory: data collection, the mesos.watch API and alerts, the ledger, aramoflips.com and the reports.",
  "CLAUDE.md@L5")
R(H, "mesos.watch is the data provider (\"mess.watch\" was a typo).",
  "CLAUDE.md@L38; context.md@L31")
R(H, "All setup connectors are connected: Cloudflare API, GitHub (private repo), Notion, Google Drive.",
  "connectors.md@L3; memory:setup-state@bullet 6")
R(H, "Improving aramoflips.com is part of the job in its own right, alongside finding profitable plays.",
  "memory:site-is-a-goal@body; SOP@L118-122")

# ---- Cost ----------------------------------------------------------------
R(C_, "Certainly not spending money on subscriptions.",
  "transcript@L66; SOP@§2.7 L27; SOP@L283; CLAUDE.md@L30; notion-strategy@bullet 7")
R(C_, "Preferably under $150 a month, willing to stretch that if it is worth it — a longer-term target, not an immediate cut.",
  "transcript@L182; transcript@L249; SOP@L286; goals.md@L45; goals.md@L57; CLAUDE.md@L30; notion-strategy@bullet 17; notion-strategy@bullet 26; migration.md@L7-8")
R(C_, "For choosing a provider: \"Definitely not using fewer resources. More resources can only help refine.\"",
  "transcript@L251; goals.md@L56")
R(C_, "Learn AI to get things working with minimal usage, to decrease overall AI spending without sacrificing performance.",
  "transcript@L66-67; notion-audit-mem@bullet 3; notion-audit-mem@bullet 4; notion-strategy@bullet 6",
  drift=("goals.md", "goals.md says \"Saving resources is not a goal\", but L251 answered what decides a provider comparison; the aim to cut AI spend without losing performance (L66-67, SOP L305) was dropped."))
R(C_, "Evaluate potential subscription cutbacks (Grok $200, Claude $20, Notion $24, market API $65).",
  "notion-audit-mem@bullet 7; transcript@L231; migration.md@L9; notion-strategy@bullet 24")
R(C_, "More mesos.watch API keys can share the 18,000-call pool, and the pool can be raised — extra spending needs Ryan's approval.",
  "transcript@L205; goals.md@L46; notion-strategy@bullet 22; migration.md@L20-21")
R(C_, "Track the cost and contribution of each service.",
  "SOP@L284; SOP@L299")

# ---- Data ------------------------------------------------------------------
R(D, "Pause affected alerts. I'd rather buy nothing than buy something that no one within the workforce has any idea how its currently performing in the market.",
  "transcript@L173-174; SOP@L151; SOP@L213; CLAUDE.md@L27; goals.md@L30; notion-strategy@bullet 16")
R(D, "Alerts always up to date so that I don't even have to second guess what I am being told.",
  "transcript@L61-62; CLAUDE.md@L20")
R(D, "Preserve the source's own observation or sale timestamp separately from fetch time; judge freshness by seen_at.",
  "SOP@L137; context.md@L20; memory:setup-state@bullet 1")
R(D, "Treat asking prices as asking prices — not proof of completed sales.",
  "SOP@L139; SOP@L166")
R(D, "Compare equipment using the relevant exact stats, slots and critical rolls.",
  "SOP@L140")
R(D, "Clearly label stale, missing or incomplete information.",
  "SOP@L141; SOP@L175")
R(D, "Track listing and sales health separately; a collector running does not prove upstream data is fresh.",
  "SOP@L144-148")
R(D, "Pre-patch data may be used as clearly labelled history, not as a current post-patch price.",
  "SOP@L153")
R(D, "Monitoring trends and market data and news, and editing alerts based off of that as well as educated projections.",
  "transcript@L67-69; SOP@L161")
R(D, "A collector that runs all day, with a gap on the record for any hours the feed was down.",
  "migration.md@L14-16; migration.md@L59")
R(D, "Claude will also keep its own nightly copy (of the server data).",
  "SETUP-STEPS.md@L17")
R(D, "Quote the realistic-fill backtest number first, with its window, fill, slice and sample size.",
  "context.md@L27")

# ---- Alerts ----------------------------------------------------------------
R(A, "Ideally, it would know from me pressing on the turn on alerts button on my aramoflips website, and the same for me turning the alerts off.",
  "transcript@L126-127; SOP@§8 L208; CLAUDE.md@L26; goals.md@L27; notion-strategy@bullet 13")
R(A, "If I am not shopping then I obviously wouldn't want alerts to be turned on.",
  "transcript@L99-100; SOP@L210; CLAUDE.md@L26; goals.md@L59; notion-strategy@bullet 9")
R(A, "Alerts adjusted somewhat frequently throughout the day while I'm not playing, and then very often while I am playing.",
  "transcript@L96-98; CLAUDE.md@L20; goals.md@L26; notion-strategy@bullet 9")
R(A, "Turning alerts back on would be fine if they edited one while I was actively shopping with other alerts on.",
  "transcript@L98-99; goals.md@L59; notion-strategy@bullet 9")
R(A, "If an alert fires repeatedly for the same item, adjust or pause it as exposure grows — \"Yes absolutely.\"",
  "transcript@L244-253; SOP@L188; SOP@L214; goals.md@L28; notion-strategy@bullet 28")
R(A, "Global hold overrides the switch. Nothing sends while the hold is active.",
  "SOP@L212")
R(A, "Queued alerts are rechecked or discarded, never released blindly; controls are checked at the point of sending, including retries.",
  "SOP@L215-217")
R(A, "Alerts reach Ryan's phone.",
  "migration.md@L59; systems.md@Alert relay")
R(A, "Good deals go quick ... I don't want to have to read an entire report because by the time I am done, the deal is gone.",
  "transcript@L149-151; SOP@§2.3 L23; goals.md@L20; notion-strategy@bullet 14")
R(A, "Not sending me to buy nonsense that's spiraling down.",
  "transcript@L152; goals.md@L22; notion-strategy@bullet 15")
R(A, "Whether a gamble can generate an alert is a separate policy setting.",
  "SOP@L179")
R(A, "Alert controls show which alerts are active, paused or suppressed, with a concise reason for each hold.",
  "SOP@L67-71")
R(A, "The switch policy holds pre-patch-cap lucky-roll alerts and alerts with < 3 post-patch item sales in 24 h, each with a reason.",
  "systems.md@Server jobs, aramo-switch")

# ---- Scrolling plays -------------------------------------------------------
R(P, "Clean equipment and scrolling first — \"Key being higher profit, not higher chance.\"",
  "transcript@L86-93; SOP@L11; goals.md@L13; notion-strategy@bullet 8; notion-audit-mem@bullet 8; CLAUDE.md@L5")
R(P, "Spend a few hundred thousand on a handful of the same equip and 1-2m on scrolls for multiple attempts — not one all-or-nothing item.",
  "transcript@L198-201; SOP@L190; goals.md@L14; notion-strategy@bullet 20")
R(P, "Amount of profit and % profit are the main ones; patience is fine if the price is right.",
  "transcript@L202-204; SOP@L168; goals.md@L15; notion-strategy@bullet 20")
R(P, "Show it as a clearly labeled gamble, and also show why. If its 0 sales, tell me; if very few sales, show what it sold for.",
  "transcript@L124-125; SOP@L174; SOP@L177; goals.md@L21; notion-strategy@bullet 12")
R(P, "Show calculated plays and labeled gambles side by side, each with its evidence.",
  "CLAUDE.md@L19; SOP@L234; transcript@L149")
R(P, "A working scrolling-opportunity list within one to two weeks.",
  "transcript@L220-229; CLAUDE.md@L19")
R(P, "Each opportunity: exact variant, total cost, fees, competition, time to sell, whether a modest price move erases profit, exposure.",
  "SOP@L163-170")
R(P, "Scroll paths show per-attempt and per-batch cost, labeled probabilities, outcomes including destroyed and unsold, and real downside and upside.",
  "SOP@L223-231")
R(P, "Straightforward flips when their expected return justifies the capital and time.",
  "SOP@L160")
R(P, "Never claim a win is \"due\" because previous attempts failed.",
  "SOP@L204; goals.md@L34")
R(P, "Find large, fast meso opportunities — \"finding the money is the greatest.\"",
  "transcript@L252; SOP@§2.1 L21; CLAUDE.md@L5")
R(P, "Before recommending: use latest confirmed cash, subtract reserve and commitments, show cost and remaining cash.",
  "SOP@L183-186")
R(P, "Not buying secure profits that are so incredibly small from a large investment.",
  "transcript@L153; transcript@L179; goals.md@L22; notion-strategy@bullet 19")

# ---- Recovery ----------------------------------------------------------------
R(RC, "I'd like for the bots to be actively creating a fixed plan for any deviations that need to be made after repeated fails.",
  "transcript@L147-148; CLAUDE.md@L21; goals.md@L34; notion-strategy@bullet 15")
R(RC, "Like a hey, if this next one fails we can try this other cheaper item with cheaper scrolls to at least try to get back even.",
  "transcript@L171-172; CLAUDE.md@L21; notion-strategy@bullet 16")
R(RC, "The recovery plan covers when to change strategy, how much capital to reserve, and how to rebuild — \"Pretty much specifically those things.\"",
  "transcript@L161-171; notion-strategy@bullet 16")
R(RC, "After losses: show remaining confirmed cash and commitments, reassess the strategy, offer a cheaper play with evidence, explain upside, downside and unknowns.",
  "SOP@L198-202")
R(RC, "Still okay: enough to restock stars and potions a few times, and a little money to play with on the market.",
  "transcript@L94-95; goals.md@L16; notion-strategy@bullet 8")
R(RC, "The reserve amount is Ryan's call; Claude brings a recommendation and the evidence.",
  "CLAUDE.md@L31; context.md@L14",
  drift=("CLAUDE.md, context.md", "Asked \"fixed reserve, or have the bots recommend one?\" (L137-138), Ryan answered with a request for a recovery plan (L147); he later set a provisional 2.5M, but \"Ryan's call\" is not something he stated."))
R(RC, "The 2.5M reserve is provisional; never treat an old cash snapshot as the current balance.",
  "SOP@L192; context.md@L14")
R(RC, "Do not adopt an arbitrary position cap without testing it.",
  "SOP@L194", conflicts=("S088",))
R(RC, "policy.json carries a Nov 28 bankroll cap of 50%.",
  "systems.md@Alerts", conflicts=("S087",))

# ---- Ledger ------------------------------------------------------------------
R(L, "A way for me to annotate what I've purchased, at what price.",
  "transcript@L63-64; SOP@L86-90; goals.md@L29; notion-strategy@bullet 6")
R(L, "I'll be fed what to list it at.",
  "transcript@L64; SOP@L104; goals.md@L29")
R(L, "Track what Ryan paid, scroll successes and failures, what sold after fees, and what remains unsold.",
  "transcript@L258-259 (assistant, Ryan agreed L270); CLAUDE.md@L22; SOP@L240-246")
R(L, "An estimated value for an unsold item is not realized profit.",
  "SOP@L248")
R(L, "Compare recommendations with outcomes: bad luck vs. plausible market move vs. avoidable system error.",
  "SOP@L250-253; transcript@L263-265 (assistant, Ryan agreed L270)")
R(L, "Performance by item, strategy and shopping session.",
  "SOP@L107")
R(L, "The ledger takes his taps from the site.",
  "migration.md@L29; migration.md@L59; systems.md@aramo-bridge")

# ---- Site ----------------------------------------------------------------------
R(S, "Aramoflips is the intended all-in-one control center for Ryan's market activity.",
  "SOP@L46; memory:site-is-a-goal@body")
R(S, "The first view answers: What can I buy? How much can I spend? What could I make? What is the risk? What do I do next?",
  "SOP@L60-61")
R(S, "Dashboard shows exact variant, max buy price and quantity, profit after costs, risk, evidence strength, data freshness and a GAMBLE label.",
  "SOP@L52-58")
R(S, "Bankroll panel: latest confirmed cash and when, reserve, committed funds, deployable cash, exposure.",
  "SOP@L73-82")
R(S, "Do not present an old balance as current.",
  "SOP@L84")
R(S, "Scrolling workspace: suggested path, costs, outcomes, assumptions, and a simple way to record actual attempts.",
  "SOP@L92-99")
R(S, "Recovery and system status: practical alternatives, feed health, data age, recent changes and unresolved problems.",
  "SOP@L109-114")
R(S, "Regularly improve aramoflips: identify the benefit, test, keep an undo, notify Ryan.",
  "SOP@L118-129; memory:site-is-a-goal@body")
R(S, "Support phone use where practical, especially for checking status.",
  "SOP@L131")
R(S, "When Ryan opens aramoflips he can see whether data and alerts are usable, start a session, find plays, record buys and scrolls, see what to list, and later see results.",
  "SOP@L313-320")
R(S, "Make the read-only state obvious on every tab.",
  "notion-site-review@Combined top 5 #1")
R(S, "Label estimates apart from realized profit; keep \"after 3% fee\" beside profit figures.",
  "notion-site-review@Combined top 5 #2")
R(S, "Show exact values without hovering; no truncated money figures.",
  "notion-site-review@Combined top 5 #3")
R(S, "One consistent \"synced … ago\" / stale indicator next to each tab's headline numbers.",
  "notion-site-review@Combined top 5 #4")
R(S, "Touch targets ≥ 44px, ledger sort headers as real buttons, +/− signs beside green/red.",
  "notion-site-review@Combined top 5 #5")
R(S, "At the end of shopping, set up a shop and go to sleep and wake up with a bunch of profitted meso.",
  "transcript@L64-65; goals.md@L58; CLAUDE.md@L23")
R(S, "The site loads on aramoflips.com with Ryan's on and off buttons working.",
  "migration.md@L59; systems.md@New home")

# ---- Added after the final review (kept at the end so earlier ids stay stable)
R(H, "I am willing to give it whatever access it needs for a fair chance in any competition.",
  "transcript@L225-226; goals.md@L47; notion-strategy@bullet 23")
R(H, "It should just make the necessary corrections, and let me know after. If its in my best interest and in the interest of the goal, it shouldn't wait.",
  "transcript@L154-155; goals.md@L60; notion-strategy@bullet 15")
R(D, "A separate API connection to the same upstream source can check the collection pipeline, but is not independent confirmation that the upstream source is correct.",
  "SOP@L149")
R(H, "Track how much time and coordination Ryan must provide.",
  "SOP@L298")
R(L, "Show the suggested listing price and supporting evidence; track listing price and time.",
  "SOP@L104; SOP@L243")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "statements.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(ROWS, f, ensure_ascii=False, indent=1)
    print(len(ROWS), "rows ->", out)
