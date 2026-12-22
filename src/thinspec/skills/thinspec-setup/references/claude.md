# Claude Code

Use `--client claude` and stay in this local Code thread. Check the actual working folder. In Projects, suggest **Work locally** for the target only if this thread cannot run there. Never install in a remote environment to fix a local connection.

## Connect in this thread

- The setup script runs `thinspec init` when needed. Let Claude Code pick up the project hooks in `.claude/settings.json`. Do not ask for Codex-style hook approval or a restart by default.
- For a pending `.mcp.json` prompt, stop with “To see your design in Claude, review the ThinSpec connection for **<project>**. If you trust it, approve it and reply **Done** here.” Respect refusal. After approval or `/thinspec-setup resume`, skip installation and recheck here.
- Require ThinSpec `overview` for this project in this thread. A separate CLI probe cannot confirm that connection. If the tool is missing despite valid project settings, follow the matching path once.
  - **Claude Desktop (Code tab)** — Even if `thinspec` is absent from the list, offer this step before suggesting a new thread. Use the user's language and wait for their reply.
    > Send `/mcp` by itself in this chat. Click **Reload servers** if shown. If prompted, approve `thinspec` only if you trust it. If it’s still disconnected, select `thinspec` → **Reconnect**. Click **Done** and reply here so I can check the connection.
  - **Terminal only** — For a listed, approved but disconnected server, try `/mcp reconnect thinspec` where supported.
- After reload or reconnect, retry `overview` here without reinstalling. Recheck the web viewer after live checks, since reloading can stop it.
- Verify fresh pre and post events for this session. For the observer, run the same script with `--watch` in a background Bash call. Once watching, run `pwd` in a separate foreground Bash call here and collect the observer result. Never use a subagent for this probe. If missing, check `/hooks` where available, disabled hooks and the host PATH. A missing SessionStart alone is expected after mid-session installation.

Only for a persistent loading problem after these checks, ask once for a new local Code thread in the same folder with `/thinspec-setup resume`. If still blocked, explain the specific issue and stop. Never loop or start teaching while tracking or MCP is unverified.

## Show the tree and teach

After live checks pass, verify the web viewer. Check `claude plugin list --json` for the optional pane. If missing and authorized for installation, reuse the matching marketplace or add a persistent checkout of the requested revision with `claude plugin marketplace add --scope local "<checkout>"`, then `claude plugin install --scope local thinspec@thinspec`. Keep existing plugin choices on resume. Never register a temporary checkout or replace another marketplace.

Open the enabled pane with `/thinspec` if supported. If only the user can invoke it, mention the shortcut alongside the viewer link. Suggest `/reload-plugins` only for a pending plugin change. Never claim the pane rendered without evidence.

For setup or resume, immediately give the [walkthrough in the user’s language](walkthrough.md) using the verified project tree. A missing plugin or uncertain pane visibility never needs a confirmation round. End with one design question.
