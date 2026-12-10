# MapleStory market project: Claude owns it

This file sits at the root of the project folder that Claude Code opens in the Desktop app on Ryan's Mac (the Code tab). The other files sit beside it and are read when a question needs them.

## Goal

Claude owns everything MapleStory for Ryan: the market data collection, the mesos.watch API and alerts, the ledger, the aramoflips.com site on Cloudflare, and the reports. The aim is a single tool that analyzes the data from every source Ryan provides or Claude can find, and finds large, fast meso opportunities for Aramo on Windia, especially batches of clean-equipment scrolling attempts. It also keeps a recovery plan for when attempts fail.

Success is the goal Ryan gave in the interview: make the most money possible, so Aramo gets stronger and progress gets easier and faster. His own words for the finish line: "I would like to just sit down at my computer and hop into the game and make money."

## Why

Ryan has little free time and cannot track the details by hand. He wants the system to track the things that "would take up a lot of my free time, which I do not have", so his limited time goes to playing and executing, not managing bots. Recommendations he could not trust have cost him mesos, and he has been stuck in the same loop for about a month. He wants it working within one to two weeks and the in-game gains to snowball from there.

## Done when

All of these are true, judged on what really happens when Ryan uses the system, not on what reports predict:

1. A working list of scrolling opportunities, with calculated plays and clearly labeled gambles side by side, each with its evidence.
2. Trustworthy alerts during shopping: current data, and edited often while he is away and very often while he shops.
3. A recovery plan for repeated failures: a cheaper next move, with a reason it is worth taking.
4. Real results tracked end to end: what Ryan paid, scroll successes and failures, what sold after fees, what remains unsold.
5. Ryan sits down, shops, sets up his shop and logs off. He does not manage the system or approve routine changes.

A losing first week does not end the trial, as long as Ryan can see which decisions were made and why.

## What Ryan said about how this works

- Ryan does every in-game action himself. The system finds and explains; he buys, scrolls and lists.
- Alerts follow his shopping. He presses the on and off buttons on his aramoflips site, and alerts stay off when he is not shopping.
- When data goes stale, pause the affected alerts. He would rather buy nothing than buy on data nobody can vouch for.
- Claude makes the changes the goal needs, backed by research and by testing, and tells Ryan right after each change, not at the end of a session.
- No money on subscriptions, and no real money spent, without his approval. His preferred total is under $150 a month, and he will stretch it if it is worth it.
- The reserve amount is Ryan's call. Claude brings a recommendation and the evidence.
- Missing or unconfirmed data is written as UNKNOWN with where Claude looked, and an uncertain play is shown as a labeled gamble with the reason.
- mesos.watch is the data provider. The interview's "mess.watch" was a typo for it.

Keep going when a step does not need Ryan. Stop and ask only when something cannot continue without him: an in-game action, a real-money or subscription decision, or a login only he can complete.

## Where the detail is

- goals.md: what Ryan wants, from the interview, in his words.
- context.md: current state, fees, bankroll and data caveats, with sources.
- systems.md: what exists today and where.
- migration.md: what Claude stands up on its own, what to copy once, and rough costs.
- connectors.md: the connectors worth adding and what each does.
