# Where Claude works, and the connectors worth adding

Ranked by money impact. Costs are beyond what Ryan already pays. Sources and dates are at the end. Status Dec 10, 2026: Cloudflare API connector, GitHub (deploy key, private repo prpnll/aramo-market), Notion and Google Drive are all connected.

## Where Claude works

Claude Code in the Claude Desktop app on Ryan's Mac (the Code tab), opened on this project folder. It reads CLAUDE.md, runs scripts, edits files, uses git, tests Worker code locally, and builds exports and reports. It is not a connector. It can run long jobs, and its usage counts against Ryan's Claude plan (tier and headroom for daily operation: UNKNOWN; $20 a month is listed in the interview).

## Connectors, ranked

1. Cloudflare MCP (https://mcp.cloudflare.com/mcp)
   - Does: reads Worker logs and D1 and deploys the Worker. This is the route for site changes and for a live view of hits.
   - Cost: none on the free tier in use.
   - Setup notes: connect with OAuth. The optional-scopes screen lets you choose which permissions to grant (Cloudflare changelog, Aug 22, 2026). An API token with an Editor role on the one Worker is the alternative for deploys; resource-level scoping for D1 is UNKNOWN.

2. GitHub (a private repository for the Worker, scripts and these files)
   - Does: history and undo for everything Claude builds. Claude Code uses git directly; the claude.ai GitHub connector only reads file contents.
   - Cost: none expected on a free private repository (plan not checked, UNKNOWN).
   - Setup notes: add a .gitignore for env files and databases before the first commit, so secrets and market.db never get pushed.

3. Notion
   - Does: reads and writes the Maplestory Market Audit pages, where Ryan reads reports and the scroll-path table.
   - Cost: none extra ($24 a month is already paid).
   - Setup notes: whether the connector can be limited to chosen pages is UNKNOWN.

4. Google Drive
   - Does: an exchange folder for exports and reports Ryan opens on his phone. In a claude.ai Project it can also sync Docs, Sheets and PDFs as knowledge.
   - Cost: none extra; storage UNKNOWN.
   - Setup notes: The connector shares, moves or trashes only files it created.

## Local extension

A small SQLite extension (.mcpb) on the Mac, pointed at a copy of market.db, gives fast questions for backtests. It is local code that runs with Ryan's user access, so build it small or use a well-known one. Cost: none; someone has to write or review the code. Claude can also query the copy directly with Python or sqlite3 from Claude Code, which makes the extension optional.

## Sources (fetched Dec 10, 2026)

- Claude Code Docs, Desktop application: https://code.claude.com/docs/en/desktop (no publish date)
- Claude Help Center, local MCP servers and desktop extensions: https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop (shows "Updated this week")
- Claude docs, build a desktop extension (MCPB): https://claude.com/docs/connectors/building/mcpb (no publish date)
- Claude docs, Google Drive and GitHub connectors: https://claude.com/docs/connectors/google/drive, https://claude.com/docs/connectors/github (no publish date)
- Cloudflare Agents docs, Cloudflare's MCP servers: https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/ (no publish date)
- Cloudflare changelog, optional OAuth scopes for the API MCP server: https://developers.cloudflare.com/changelog/post/2026-08-22-wrangler-mcp-optional-oauth-scopes/ (Aug 22, 2026)
- Cloudflare Workers docs, roles and permissions: https://developers.cloudflare.com/workers/authorization/workers/ (no publish date)
- claude.dev, Unhobbling agent harnesses (Dec 8, 2026) and The new rules of context engineering (Jul 24, 2026), which shaped how these files are written.

## Plugins
- Superpowers (obra/superpowers, Anthropic Directory): added by Ryan Dec 10, 2026. Skills for TDD, debugging, planning, brainstorming, code review. Loads only in sessions started after it was added.
