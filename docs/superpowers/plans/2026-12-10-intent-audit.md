# Intent Audit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A line-by-line audit that marks every statement of Ryan's intent against the system as it runs today. It ships as a filterable private page plus a markdown copy.

**Architecture:** The work runs as a small pipeline. Statements are pulled from every intent source into `audit/statements.json`. Read-only live checks are saved as timestamped files in `audit/snapshot/`. Verdicts are added to the statements to produce `audit/rows.json`, and two renderers turn that file into markdown and HTML. A validator enforces the audit's rules: quotes come from the original source, "met" needs live evidence, and UNKNOWN says where Claude looked.

**Tech Stack:** Python 3 stdlib only. Tests use `unittest`, since pytest is not installed. Live checks use ssh alias `aramo`, curl, `sqlite3`, the Cloudflare API connector, and the Notion connector for reads. The page is published with the claude-artifacts server.

**Spec:** `docs/superpowers/specs/2026-12-10-intent-audit-design.md`

## Global Constraints

- Read-only on every system: no POST/PUT/PATCH/DELETE to mesos.watch or the Worker, no `systemctl start|stop|restart`, no writes to D1, ledger or Notion.
- No spending and no in-game actions.
- Verdicts are exactly `met`, `partly`, `not yet`, `UNKNOWN`.
- Themes are exactly `data`, `alerts`, `scrolling plays`, `recovery`, `ledger`, `site`, `cost`, `how-we-work`.
- Quotes come from the original source (transcript or SOP) whenever one says it. Summaries count as the source only when no original does.
- Data freshness is judged by `seen_at`, never `last_seen` (per setup memory).
- The page stays private when published. It is never shared.

## Review Focus

1. **Secrets in the snapshot.** Snapshot output could contain the mesos.watch token, the Discord bot token, the PIN or the ingest secret. These must never reach a row or the page: they are redacted at capture, and the validator rejects token-shaped strings (Task 1 test, Task 3 step).
2. **Statements with nothing to check**, such as "snowball" or "sit down and make money". They get `not yet` or `UNKNOWN` with a reason, never a blank verdict (Task 1 test).
3. **Sources that contradict each other.** Example: the Nov 28 50% bankroll cap in `policy.json` against an interview that never mentions a cap. These become separate rows that link to each other through `conflicts_with`, and they are never merged (Task 1 test).
4. **Odd characters in quotes.** Quotes with `<`, `&` or quote marks must render as text, not HTML (Task 4 test).
5. **"Met" resting on a doc.** A "met" verdict whose only evidence is a doc rather than a snapshot file is rejected (Task 1 test).

---

### Task 1: Row schema and validator

**Files:**
- Create: `audit/audit_rows.py`
- Test: `audit/test_audit_rows.py`

**Interfaces:**
- Produces: `load_rows(path: str) -> list[dict]`, `validate_row(row: dict, stage: str) -> list[str]`, `validate_all(rows: list[dict], stage: str, snapshot_dir: str) -> list[str]`, where stage is `"extract"` or `"final"` and each returns a list of error strings (empty means valid).
- Row fields, as used by later tasks:
  - `id`: str, e.g. `"S001"`
  - `quote`: str
  - `sources`: list of `{doc, locator}`
  - `theme`: str
  - `conflicts_with`: list[str]
  - `today`: str
  - `verdict`: str
  - `evidence`: list of `{ref, checked_at}`
  - `where_looked`: str
  - `drift`: null or `{summary_doc, what_changed}`

- [ ] **Step 1: Write the failing tests** in `audit/test_audit_rows.py` (unittest). Each case below names a test, the row it builds, and the result `validate_row` must give.

  | Test | Row | Result |
  |---|---|---|
  | `test_extract_ok` | id, quote, one source and a valid theme | `[]` with stage `"extract"` |
  | `test_bad_theme` | theme `"misc"` | one error containing `"theme"` |
  | `test_final_needs_verdict` | final stage, verdict missing or empty | error containing `"verdict"` |
  | `test_unknown_needs_where_looked` | verdict `UNKNOWN`, empty `where_looked` | error |
  | `test_met_needs_snapshot_evidence` | verdict `met`, evidence ref `"systems.md"` | error |
  | `test_met_with_snapshot` | verdict `met`, evidence ref `"snapshot/site.txt"` with `checked_at` | `[]` |
  | `test_rejects_secret_like` | `today` contains a 40-character hex or base64 run, or `Bot ` followed by a token | error containing `"secret"` |
  | `test_conflict_ids_exist` | `conflicts_with: ["S999"]` and no such row | `validate_all` reports it |
  | `test_snapshot_ref_exists` | a ref to a missing file in `snapshot_dir` | `validate_all` reports it |

- [ ] **Step 2: Run the tests and confirm they fail.** Run `cd /Users/ryan/claude-sop && python3 -m unittest audit.test_audit_rows -v`. Expected: ImportError or FAIL.
- [ ] **Step 3: Implement the three functions in `audit/audit_rows.py`.** For secrets, use a regex for runs of 32 or more characters from `[A-Za-z0-9_\-\.]` that contain both letters and digits.
- [ ] **Step 4: Run the tests again.** Expected: all pass.
- [ ] **Step 5: Commit.** `git add audit/audit_rows.py audit/test_audit_rows.py && git commit -m "Intent audit: row schema and validator"`

### Task 2: Extract every statement of intent

**Files:**
- Create: `audit/statements.json`, `audit/coverage.py`

**Interfaces:**
- Consumes: `validate_all(rows, "extract", ...)` from Task 1.
- Produces: `audit/statements.json`, which holds rows in the extract stage.

**Sources to read in full,** in this order so originals come first:
1. `reference/MapleStory_Interview_Transcript.txt`
2. `reference/MapleStory_Market_Project_SOP.txt`
3. Notion transcript page `b1d20d14afcf828d827001937c6f0e0e`, Notion SOP page `94d20d14afcf82658d8f0125e1432e6d`. Record any difference from the local copies as its own row.
4. Notion front-end review `43120d14afcf8188a965d2a9925383e4` and the Maplestory Market Audit page `43120d14-afcf-80a0-8833-db49ce779970`, top level plus child pages that state direction from Ryan.
5. The memory notes in `/Users/ryan/.claude/projects/-Users-ryan-claude-sop/memory/`.
6. Summaries: CLAUDE.md, goals.md, context.md, systems.md, migration.md, connectors.md, SETUP-STEPS.md.

- [ ] **Step 1: Read sources 1 to 4.** Write one row for each distinct want, rule, preference or limit. The locator is a line number for files and a heading for Notion pages.
- [ ] **Step 2: Read sources 5 and 6.** When a statement matches an existing row, add the source to that row. When the summary changed the meaning, set `drift` and say what changed. A statement that appears only in a summary gets a new row.
- [ ] **Step 3: Handle contradictions.** Statements that contradict each other stay as separate rows and link to each other through `conflicts_with`.
- [ ] **Step 4: Write the coverage script.** `audit/coverage.py` prints the row count for each source doc, and its exit code is 1 when any listed source has 0 rows.
- [ ] **Step 5: Verify.** Run `python3 audit/coverage.py && python3 -c "import audit.audit_rows as a; e=a.validate_all(a.load_rows('audit/statements.json'),'extract','audit/snapshot'); print(e); assert not e"`. Expected: every source shows 1 or more rows, `[]`, and roughly 150 rows or more.
- [ ] **Step 6: Commit.** `git commit -m "Intent audit: extracted statements"`

### Task 3: Live snapshot (read-only)

**Files:**
- Create: `audit/snapshot/<area>.txt`. Each file starts with a `checked_at: <UTC ISO>` line, followed by the command or tool call and its redacted output.

**Interfaces:**
- Produces: the snapshot files that rows cite in `evidence[].ref` as `snapshot/<area>.txt`.

| File | Read-only check |
|---|---|
| `server.txt` | `ssh aramo 'systemctl is-active aramo-collector aramo-relay aramo-switch aramo-bridge aramo-sync; systemctl list-timers --all \| grep aramo; uptime; df -h /'` |
| `data.txt` | `ssh aramo` running `sqlite3 -readonly` on market.db: max `seen_at` in listings, max sale time, post-patch sales in the last 24 h, and the age of the newest row |
| `alerts.txt` | GET `/v1/alerts` and GET `/v1/credits`, with the token from the keychain and User-Agent `windia-market-collector/1`. Output is the count, active count and credits only; tokens are never printed |
| `site.txt` | `curl -sI https://aramoflips.com`; the live Worker version, last deploy and recent errors through the Cloudflare API connector; D1 `maple-hits` read-only SELECT counts for hits, taps, push subs, switch state and kv bankroll |
| `ledger.txt` | `ssh aramo`: row count, latest entry date, status counts, and counts of unsold and sold-after-fees rows in `ledger.csv` |
| `plays.txt` | Age and row count of `site-feeds/plays.json` on the Mac and on the server, and the head of `analysis/scroll-opportunities.md` |
| `recovery.txt` | Every file, tab or doc that holds a recovery plan, or `none found` plus where Claude looked |
| `cost.txt` | Recurring costs that can be confirmed: DO $12 a month, mesos.watch plan price, domain, Cloudflare plan. Anything that cannot be confirmed is UNKNOWN with where Claude looked |
| `ops.txt` | `ssh aramo`: the last 50 lines of each ops log, to find whether the switch, holds and stale-data pauses really fired |

- [ ] **Step 1: Run each check above and save it with the time.** Pipe all output through `sed -E 's/[A-Za-z0-9_.-]{32,}/[REDACTED]/g'` before writing.
- [ ] **Step 2: Verify there are no secrets.** Run `grep -RInE '[A-Za-z0-9_.-]{32,}' audit/snapshot`. Expected: no matches.
- [ ] **Step 3: Commit.** `git commit -m "Intent audit: live snapshot"`

### Task 4: Verdicts

**Files:**
- Create: `audit/rows.json`, which is `statements.json` plus `today`, `verdict`, `evidence` and `where_looked`.

**Interfaces:**
- Consumes: Task 2 statements and Task 3 snapshot files.
- Produces: `audit/rows.json` in the final stage.

- [ ] **Step 1: Mark each row.** For each row, write `today` in one or two plain sentences, choose a verdict, and cite the snapshot files. A row is `met` only when the snapshot shows it happening, not just that it exists. For example, "alerts follow shopping" is met only if `ops.txt` shows the switch actually reacting.
- [ ] **Step 2: Verify.** Run `python3 -c "import audit.audit_rows as a; e=a.validate_all(a.load_rows('audit/rows.json'),'final','audit/snapshot'); print(len(e), e[:10]); assert not e"`. Expected: `0 []`.
- [ ] **Step 3: Commit.** `git commit -m "Intent audit: verdicts"`

### Task 5: Render markdown and page

**Files:**
- Create: `audit/render.py`, `audit/test_render.py`, `reports/2026-12-10-intent-audit.md`, `audit/out/index.html`

**Interfaces:**
- Consumes: `load_rows`.
- Produces: `render_markdown(rows: list[dict], snapshot_time: str) -> str` and `render_html(rows: list[dict], snapshot_time: str) -> str`. CLI: `python3 audit/render.py audit/rows.json`, which writes both files.

- [ ] **Step 1: Write the failing tests** in `audit/test_render.py`.

  | Test | Check |
  |---|---|
  | `test_md_counts` | For three rows (met, partly, UNKNOWN), the header contains `met 1 · partly 1 · not yet 0 · UNKNOWN 1` |
  | `test_md_groups_by_theme` | One `## <theme>` heading for each theme present |
  | `test_html_escapes` | The quote `a <b> & "c"` shows up as `a &lt;b&gt; &amp; &quot;c&quot;` and never as a raw `<b>` |
  | `test_html_filter_attrs` | Each row element carries `data-verdict`, `data-theme` and `data-source` |
  | `test_drift_marked` | A row with drift shows the text `drift:` in both outputs |
  | `test_conflict_links` | `conflicts_with` renders as an anchor to `#S00x` |

- [ ] **Step 2: Run the tests and confirm they fail.** Run `python3 -m unittest audit.test_render -v`. Expected: FAIL.
- [ ] **Step 3: Implement `audit/render.py`.** Before writing the HTML, read the claude-artifacts `guide` topics `pages` and `design`, and follow them: color tokens on `:root` with dark mode, phone width with a 16px gutter, and no external scripts. The page has counts at the top, three filter selects (verdict, theme, source), and rows with the quote, sources, today, verdict, evidence with time, and drift. The snapshot time goes in the header. Use `html.escape` for all text.
- [ ] **Step 4: Run the tests again, then build the outputs.** Run `python3 -m unittest audit.test_render -v && python3 audit/render.py audit/rows.json`. Expected: tests pass and both output files are written.
- [ ] **Step 5: Check the page in the browser pane.** Open `audit/out/index.html` at desktop size and at the mobile preset, light and dark. Each filter must narrow the rows, and there must be no horizontal scroll.
- [ ] **Step 6: Commit.** `git commit -m "Intent audit: report and page"`

### Task 6: Publish and hand over

- [ ] **Step 1: Publish.** Publish `audit/out/index.html` as a new private artifact with `publish_files`, title "Intent Audit", icon `checklist`. Do not share it.
- [ ] **Step 2: Verify the published page.** `read_artifact` it and confirm the row count and counts match the markdown.
- [ ] **Step 3: Tell Ryan.** Send the link, the counts, and the three biggest gaps by impact on the "done when" list. Do not include fixes. Fixes are proposed separately afterwards.
