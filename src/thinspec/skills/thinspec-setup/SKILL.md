---
name: thinspec-setup
description: Set up ThinSpec, give a first-use walkthrough, show both the Codex MCP panel and live web viewer, or diagnose missing views and unverified tracking. Leave implementation to thinspec-rules.
---

# Get started with ThinSpec

Work in the user's language. Explain the visible outcome in one sentence. People choose the design and decide what to do when work stalls. ThinSpec shows the design, the check for each task and the effort spent.

## Find the right project

Use the directory the user names. Otherwise, “here” means the folder opened in the agent at the start of the conversation. Use the initial working directory if no workspace root is available. A later shell `cd` does not change this choice. ThinSpec works without Git. Never switch to a child just because it contains the only Git repository, README or source files.

Before installing or writing, state the target path. Check for a local `.thinspec/config.json`, an enclosing ThinSpec project and obvious nested projects. When the scope is unspecified and multiple projects or an existing nested setup make it ambiguous, ask one question listing the workspace and relevant subfolders. Do not create a second ledger, move files or reinitialize the parent to make a missing panel work.

Keep the CLI, viewer, MCP and hooks on the chosen root. If the user chooses a child while Codex is open at its parent, explain that the parent session may miss the child's tools and automatic tracking. Use `thinspec --root "<target>" status` and `thinspec --root "<target>" serve --open` for that child. For native integration, direct the user to open the chosen folder itself in a fresh session. Changing a shell directory or passing `--root` to a CLI command cannot reconfigure a running host. Keep the ThinSpec source checkout separate from the target.

For a tour or a tracking diagnosis, run **Verify the current session** without reinstalling. For a view-only request, go straight to **Show the graph**. For an explanation alone, answer without installing anything. Setup alone does not authorize implementing a feature or consuming a trial.

## Set up when requested

1. Check `thinspec --version` and the executable path. Use the user's specified checkout or version if given. If missing, use Python 3.9+ and `uv tool install git+https://github.com/ziming-zh/thinspec.git` (or `pipx install git+https://github.com/ziming-zh/thinspec.git`). For a local checkout use its absolute path instead of the Git URL. Respect installation permissions. Verify the command is on the agent's PATH. The Python MCP SDK is only needed for client tests.
2. Inspect existing project setup. Skip initialization when the requested integration is already present. Preserve existing design files and custom client configuration. If a conflicting MCP entry or customized ThinSpec skill would be replaced, explain the conflict before changing it.
3. From the target root run only the applicable command. Codex uses `thinspec init --no-claude --codex`. Claude Code uses `thinspec init`. Cursor hooks use `thinspec init --no-claude --cursor`. For a client without hooks use `thinspec init --no-claude --agents-md` and explain that work must be reported manually. The default init includes Claude Code.
4. For Codex, give the **Hook review** notice below immediately after installing hooks. Automatically run **Verify the current session** after both new and existing setups. Then **Show the graph** unless the request is diagnostic only.

## Hook review

After Codex setup or when automatic delivery is uncertain, put this action first in the user-facing update and repeat it in the final handoff if unresolved. Do not rely on a pop-up. Use the user's language.

> **Action needed: check ThinSpec hook approval.** In Codex Desktop open **Settings → Hooks** or select **Review hooks** near the chat input. In Codex CLI use `/hooks`. Find this project's `.codex/hooks.json`. Review each pending `thinspec hook --agent codex` entry and enable it only if you trust it. Project trust alone does not approve hooks. Let me know when you are ready for a read-only recheck.

Include the actual project path. Never approve for the user. If the user confirms pending entries, mark automatic tracking as pending approval. Otherwise do not guess approval status. If already approved, skip the approval request and investigate delivery. Continue the independent MCP check while waiting. On confirmation, repeat the live checks before reporting success.

## Verify the current session

Check the live host even if installation succeeded. Report each result as verified, failed, unverified or not applicable. For any gap, give the observed symptom, known cause or explicitly labeled hypothesis, a concrete fix and a way to retest. Lead with a warning if automatic supervision is missing or uncertain.

1. **Target.** Run `thinspec --root "<target>" check` and `thinspec --root "<target>" status`. Report design warnings separately. Confirm the active workspace and target path. Inspect only relevant MCP and hook entries for the chosen host. For Codex check the ThinSpec server in `.codex/config.toml` and ThinSpec handlers in `.codex/hooks.json` for SessionStart, PreToolUse, PostToolUse and Stop. Check executable resolution. A shell PATH can differ from the host's.
2. **Live hooks.** Note a baseline of the target's `.thinspec/sessions/*.json` timestamps and `last_kind`. Use ordinary, separate host tool calls for the checks below. Inspect the session again after a read-only call (for example, reading the project's core node). Look for fresh `last_ts` and `last_kind` values attributable to this conversation. A subsequent shell call may already show its own `pre`. Report only the phases actually observed. Prefer host hook traces when available. If session identity is ambiguous, other sessions are active or evidence is stale, mark unverified unless the event can be correlated. A ledger session row can come from MCP alone. Never invoke a synthetic hook as proof.
3. **Live MCP.** Discover ThinSpec tools in this conversation and call `overview` here. Compare project, nodes and tasks against the local result. Separate tool availability, successful response and target match. Identical empty graphs alone cannot establish identity. If the graph differs, stop using that MCP connection and give the correct folder to reopen. A separately launched server or SDK probe cannot verify this conversation.
4. **Automatic counting.** Report event delivery separately from edit counting, trial counting and enforcement. At the first authorized implementation edit or designated check, look for a new matching `patch` or `trial` in the target ledger with the correct session, task and file or command. Flag missing or misattributed events immediately. Until observed, leave those checks pending. Never create a task, edit a file, run a trial, trigger a denial or write monitoring data just to test setup.

### Troubleshoot only observed gaps

- **Wrong root or missing tools:** give the exact target path. If integration files are absent, use the appropriate setup command when authorized. If present, reopen that folder, review trust and hooks (Codex `/hooks`) and start a fresh conversation. Ask to “Recheck ThinSpec MCP and hooks without changing files.” Avoid reinstalling for a stale session.
- **No fresh hook evidence:** check host hook enablement, event matchers, host PATH and recent relevant errors in `.thinspec/hook-errors.log`. A missing executable can make the hook silently skip. Correct the identified issue, reload and repeat the read-only check. If logs are inconclusive, say so. For clients without hooks explain manual reporting and the lack of automatic enforcement.
- **MCP tools missing:** check `codex mcp get thinspec` in the target root. If enabled, report only that the CLI sees the config. Retry `overview` in a fresh project conversation. If it fails, quote the relevant error without secrets and check the server command, PATH and working directory. Hook approval does not establish MCP connectivity.
- **MCP responds but no native UI:** try `open_panel` in the same conversation. Report a missing tool, call error, text-only result or unconfirmed rendering separately. Keep the live viewer available. Do not diagnose Desktop from CLI feature flags alone.

## Show the graph

For Codex setup, tours and general requests to open ThinSpec, present **both views** for the same project. Attempt each independently, even when the other succeeds or fails. Honor requests for just one view or for no browser launch.

1. **Codex MCP panel** — Reuse the live MCP result or check `overview` against local `thinspec status` now. Only for a matching project, call `open_panel` in the user's conversation. If shown inline, point out **Open in side panel** when available. Distinguish a requested panel from confirmed rendering. A CLI test, text response or browser tab cannot establish native display.
2. **Live web viewer** — Reuse a viewer only if verified for this target. Otherwise run `thinspec serve --open` from the project root and keep it running. Use `--port` with a free port if 8765 is busy. Omit `--open` for a link-only request. Check the actual loopback URL and compare `/api/state` with local `thinspec state` (project, nodes and tasks). Share a clickable link even when the native panel opened. If serving fails, label `thinspec view` as a snapshot or `thinspec status` as text.

If Codex lacks ThinSpec tools after setup, still provide the web viewer. Tell the user to reopen the target project, review trust and hooks when prompted, and ask “Open the ThinSpec MCP panel” in a fresh conversation. If the client returns only text, report that limitation. In Claude Code, use the plugin's `/thinspec` command for the native pane alongside the viewer.

## Guide one interaction

For a fresh template, read the project brief or README. Propose one sentence for the core, one design choice with its alternative and one measurable check. Ask only for missing decisions. Let the user review the proposal before writing it. Keep existing designs intact during a tour.

Invite the user to select a real node and inspect a rule or task. If none exists, explain the placeholder and propose the first task without starting it. A trial is a run of the designated check. Reaching the estimate prompts a review. At the default twofold threshold the next covered edit or check can be refused. In the Codex panel, Extend, Step back and Ban prepare drafts for a paused task. The user sends their choice and the agent records it. Step back revises the design and leaves code in place.

Summarize the target, live MCP, native display, verified web link, hook delivery and pending checks separately. Explain that the panel lets the user draft decisions in chat and the web viewer follows the graph as work changes. Leave one concrete next action for the user.
