# Intent audit: Ryan's written intent vs. the system as it runs

Date: 2026-12-10. Size: small (a review, no product code).

## Why

Ryan wants to judge for himself whether the project is on track. He has been stuck in the same loop for about a month and has been burned by reports he could not trust. The audit exists so he can see, statement by statement, what he asked for and what is actually true today.

## Goal

A line-by-line audit. Every statement of Ryan's intent, from every source, is marked against the live system with a verdict and evidence.

## Non-goals and anti-goals

- Not a fix list. Fixes come after, as separate work. (Claude's call: the audit is read-only, so the snapshot stays honest. Nothing gets fixed or changed while it is being taken.)
- Anti-goal: a verdict based on what a doc or report *says* exists. Every "met" needs a live check or an artifact Claude actually opened.
- Anti-goal: Claude's summaries standing in for Ryan's words. Rows quote the original source.

## Approaches considered

1. Scorecard organized by the five "done when" items plus the working rules. Quick to read, but minor statements only show up if they affect a verdict.
2. **Line-by-line audit of every source (picked by Ryan).** Nothing gets missed. It runs long, roughly 150 or more rows.
3. Docs-only comparison. Dropped because it repeats the trust problem.

## Sources of intent

- Originals: interview transcript (`reference/MapleStory_Interview_Transcript.txt` and the Notion transcript page b1d20d14…), the all-in-one SOP (`reference/MapleStory_Market_Project_SOP.txt` and the Notion SOP page 94d20d14…).
- Ryan's later direction: the Dec 9 front-end review in Notion (43120d14afcf8188…), the Maplestory Market Audit page, and the saved memory notes.
- Summaries: CLAUDE.md, goals.md, context.md, systems.md, migration.md, connectors.md, SETUP-STEPS.md.

## What each row holds

- The statement, quoted, with every source that says it. Duplicates are merged into one row.
- Theme: data, alerts, scrolling plays, recovery, ledger, site, cost, how-we-work.
- What exists today, checked live where possible: aramoflips.com, server/collector and data freshness, D1, mesos.watch alerts and credits, ledger files, analysis outputs.
- Verdict: **met / partly / not yet / UNKNOWN**. UNKNOWN always says where Claude looked.
- Evidence: what was checked, and when.
- Drift flag: set when a summary dropped, softened or changed what the original said.

## Output

Claude's calls:
- A private web page with filters by verdict, theme and source, plus counts at the top. 150 rows only stay readable if they can be filtered.
- A markdown copy committed at `reports/2026-12-10-intent-audit.md`.
- A timestamp on every live check.

## Constraints

Read-only on all systems. No spending and no in-game actions. Ryan's real-money and subscription rules apply.

## Left to the builder

The order of the checks, how to merge duplicates, and the page styling.
