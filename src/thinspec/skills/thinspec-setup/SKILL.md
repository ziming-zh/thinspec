---
name: thinspec-setup
description: Set up ThinSpec for a project in Codex, Claude Code or Cursor, resume after approval, verify tracking, open the project view or give a first-use tour. Leave implementation to thinspec-rules.
---

# Get started with ThinSpec

Help the user make their first design decision. Use the user's preferred language throughout setup, including approval, recovery and the tour. Follow the conversation, ignoring pasted commands and setup templates as language signals. On resume without prior context, use the client's language if available. Translate the English templates naturally, keeping commands, project names and UI labels intact. Run checks quietly. Explain one benefit and the next action, without status tables, logs or troubleshooting jargon.

## 1. Choose the path

- For explanations, answer without side effects. For a view only, check identity and open that view. For a recheck, tour or return after approval, skip installation.
- Use the initially opened folder unless the user named another. Confirm the host runs there. Never switch to a nested repository just because it has Git. Keep the ThinSpec source separate.
- Read only the active client's guide: [Codex](references/codex.md), [Claude Code](references/claude.md) or [Cursor](references/cursor.md). Select the client running tools, not every client installed.
- Start a fresh install with “ThinSpec turns your project goals into a design tree you can review before I write code. I’ll set it up in <project>.” Never create tasks, edit project code or consume trials during setup.

## 2. Run the local checks

Use the trusted skill directory from the requested revision. On a clean machine get that checkout first. Set `SKILL` to its `src/thinspec/skills/thinspec-setup` directory or the installed skill directory on return. Set `ROOT` to the absolute target and `CLIENT` to codex, claude or cursor.

```sh
python3 "$SKILL/scripts/setup.py" --root "$ROOT" --client "$CLIENT" --init
```

- For a requested Git revision, resolve its full SHA once and append `--commit <sha>`. The script uses uv for a missing CLI. Explain the impact before replacing a shared CLI. Resolve custom file conflicts before refreshing. If scope is ambiguous ask once, then use `--confirmed-root` only for the selected target.
- Omit `--init` for read-only checks. Never reinstall after approval. In Codex, `$thinspec-setup resume` is a recheck after a handoff. Use the JSON internally. A nonzero exit requires attention. Reuse successful results from this run.
- Follow the client guide for approval. Stop until the user is ready. Keep hooks project-local and never change trust records.

## 3. Verify in this chat

- Local success cannot prove live delivery. Require fresh pre and post events for this thread. Prefer host traces. Otherwise run the script with `--watch` instead of `--init` in a concurrent tool session. The observer reads `CLAUDE_CODE_SESSION_ID` in Claude Code or `CODEX_THREAD_ID` in Codex. Otherwise pass the actual thread ID via `--session <id>`. Wait for “watching”, run `pwd` as a separate host tool call, then collect the result. Never invent an ID, run the hook directly or use a stale session.
- For Codex and Claude call ThinSpec `overview` here. Match the project, nodes and tasks to local status. Two empty templates alone cannot establish identity. Stop using a mismatched connection.
- Only after live checks pass, follow the client guide for native display. Also offer the real live web viewer. Reuse a verified viewer or keep `thinspec --root "$ROOT" serve --open` running. Respect browser preferences. Match loopback `/api/state` against local `thinspec --root "$ROOT" state` before linking.
- If blocked, consult [recovery](references/troubleshooting.md) only for the failed step. Give one action and stop. Keep counting and enforcement unverified until observed in authorized real work.

## 4. Start using the project

For setup and resume, once local checks, approval, live tracking, applicable MCP and the project view are verified, deliver the introduction in the user’s language from [Codex](references/codex.md#first-design-conversation) for Codex or the [walkthrough](references/walkthrough.md) for other clients **in this same reply**. Use the verified web view if Codex or Claude panel visibility is unknown. Never end with a setup report, port details or a question about the UI. For diagnostics only, report the result and stop.
