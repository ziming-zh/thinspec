---
name: thinspec-setup
description: Install ThinSpec in a project, resume after hook approval, verify live tracking, open the native and web views, or guide the first design decision. Supports Codex and Claude Code, including local threads in Claude Projects. Leave implementation to thinspec-rules.
---

# Get started with ThinSpec

Use the user's language. Keep the user in their project. Do the checks yourself and lead with the next action. Explain that the user chooses the design and ThinSpec tracks how much work each check takes.

## 1. Locate the project and choose the path

- Use the user's explicit target, otherwise the initially opened workspace (or initial working directory). State its path before writing. Git is optional. A shell directory change, nested Git repo or README does not select a different target.
- Check the target, ancestors and obvious subprojects for existing ThinSpec roots. If scope is ambiguous, ask once which folder to track. Never create a second ledger to fix a missing panel. Keep the installation source separate. A child project needs a host working in that child for reliable tracking. CLI `--root` only selects the CLI target.
- Identify the actual execution environment. A folder attached to a chat does not establish which process runs tools. Follow the client-specific instructions below.
- Explanation only: answer without side effects. View only: check identity and show the requested view. Recheck, tour or return after approval: skip installation and run section 4. For diagnostics alone skip the tour. Do not start a task or write implementation code during setup.

## 2. Install only what is missing

Check the executable path and `thinspec --version`. Use the requested branch or checkout. For a clean install use Python 3.9+ and `uv tool install git+https://github.com/ziming-zh/thinspec.git` (append `@<branch>` when specified), or use pipx. The MCP client SDK is unnecessary. Explain the impact before replacing an existing shared CLI. Keep hooks and MCP project-local.

Inspect the target's existing integrations before running init. Preserve custom settings, rules, designs and history. Resolve conflicts before replacing files. Run only the relevant command in the chosen root. Skip init if already configured. For mixed projects check each client separately.

## 3. Activate in the user's client

### Codex

Use `thinspec init --no-claude --codex`. Check the ThinSpec server in `.codex/config.toml` and SessionStart, PreToolUse, PostToolUse and Stop in `.codex/hooks.json`.

When hooks are newly installed or changed, immediately show the two steps below. Run section 4 in this chat too, offer both views and repeat unresolved actions in the final handoff. Do not wait for a pop-up or approve on the user's behalf. Skip approvals already confirmed.

> ThinSpec is configured for **<project path>**. Automatic tracking still needs verification.
> 1. Open **Settings → Hooks** or **Review hooks** in Codex Desktop (CLI: `/hooks`). Review this project's pending `thinspec hook --agent codex` entries. Enable only those you trust.
> 2. After approval, start a new chat **in this same project**. Keep the app and project open. Paste the message below.

Give the user a copyable message translated into their language. Include any agreed project goal so they need not repeat it.

```text
$thinspec-setup Continue in this project after approval. Run the live checks, show both views and help me choose the first design decision. No coding yet.
```

This is a first-install handoff. In the new chat, run section 4 immediately. Never repeat the handoff for an already configured project. If delivery is missing after approval, diagnose the specific gap below. Project trust and hook approval are separate.

### Claude Code and Claude Projects

- Stay in the current Project. Use its existing local thread for the chosen folder when possible. Cloud threads do not load repository hooks or project MCP servers. If needed, ask the user to choose **Work locally** or **Work in a local folder** in the same Project and select the target. Do not assume a project conversation is cloud-only. Do not install on a different machine to fix local access.
- From the local target use `thinspec init`. Check `.claude/settings.json`, `.mcp.json` and both skills in `.claude/skills/`. Run `claude mcp get thinspec` there. If pending, point to the actual execution thread's approval prompt or `/mcp` when available. If no approval control is available, explain how to run `claude` from that folder to review the project server. Respect a rejection. Retry the live tools after approval.
- Run `claude plugin list --json` and check only ThinSpec's installation and enabled state. The native pane needs the separate plugin. If missing and installation is authorized, register the requested source checkout with `claude plugin marketplace add --scope local "<checkout>"` from the target and install `claude plugin install --scope local thinspec@thinspec`. Reuse an existing matching marketplace. Keep local marketplace sources available. If needed, suggest `/reload-plugins` in the current thread. Use `/thinspec` for the pane and `/thinspec-setup` for the tour.
- Run section 4 in the same thread. Suggest a new local thread only for a demonstrated loading problem. Give the exact target and a short continuation prompt. Do not apply the Codex handoff by default.

For Cursor use `thinspec init --no-claude --cursor`. For a client without hooks use `thinspec init --no-claude --agents-md`. Explain manual reporting and the absence of automatic enforcement.

## 4. Run verification now

Run these checks on first setup and on return. Do not delegate them to the user. Follow explicit read-only, view and browser preferences.

1. **Project.** Record a baseline of the target's `.thinspec/sessions/*.json` timestamps and `last_kind`. Run `thinspec --root "<target>" check` and `thinspec --root "<target>" status` in separate tool calls. Inspect warnings even on nonzero exit. Distinguish design issues from integration failures. Do not execute project tests or `check --rules` during onboarding.
2. **Live MCP.** Call ThinSpec `overview` in this conversation. Compare project name, nodes and tasks with the local result. Two identical empty templates alone cannot establish identity. On mismatch stop using that connection. A CLI listing or external SDK probe cannot establish live access.
3. **Hook delivery.** Compare session data again after separate ordinary read-only calls. Look for advancing `last_ts` and phases attributable to this thread, or use host traces. Ignore stale or unrelated sessions. The next inspection may overwrite `post` with its own `pre`. Report only observed phases. A ledger session alone proves no hook phase. Ordinary reads need not append ledger events.
4. **Both views.** In Codex call `open_panel` on the verified connection. Mention **Open in side panel** if offered. In Claude Code guide the user to `/thinspec` in the local thread. Distinguish plugin availability, request, text-only response and confirmed rendering. Independently provide the real project's live web viewer even if the native pane works. Reuse a verified viewer or run `thinspec --root "<target>" serve --open` locally, keeping it alive. Omit `--open` for link-only requests. If busy, use a free `--port`. Compare the loopback `/api/state` project, nodes and tasks with `thinspec --root "<target>" state` before sharing a clickable link. If serving fails, offer a labeled snapshot (`thinspec view`) or text (`thinspec status`). Never substitute demo data.
5. **First real work.** Leave edit counting, trial counting and enforcement pending until each is observed. During authorized work, match new `patch` and `trial` events to the correct session, task, file or command. Flag missing or misattributed events. For enforcement require an actual refusal with no side effect. Never create probe edits, run trials, forge events or force a denial to make setup pass.

### When a check fails

Lead with any missing supervision. Give the observed symptom, evidence, known cause or labeled hypothesis, one specific remedy and a retest. Keep working on independent checks.

- Missing MCP tools: check `codex mcp get thinspec` or `claude mcp get thinspec` in the target. Check approval, executable, working directory and the actual error. If only rendering fails, keep the viewer available. Avoid inferring Desktop behavior from CLI flags.
- No hook events: check approval, enabled handlers, matchers, the host's PATH and recent relevant `.thinspec/hook-errors.log` entries. Missing executables can silently skip hooks. If still unknown, report the gap without reinstalling or repeatedly asking for new chats.

## 5. Hand control back

Keep the summary short. Name the project, MCP result, observed hook phases, native view and verified web link. Separate pending checks from failures. During a handoff end with the continuation message. Otherwise guide one action in this project.

For existing work, invite the user to select a node and inspect a rule or task. For an empty core, read the brief first. Ask only what is missing about the goal and success criterion. Propose a core sentence, one design choice with an alternative and a measurable first check. Wait for confirmation before writing the proposal.

Explain budgets when relevant. A trial is a run of the designated check. Reaching the estimate prompts review. At the default twofold threshold, the next covered edit or check can be refused. Extend, Step back and Ban draft decisions for the user. Record a choice only after the user sends it. Step back revises the design and leaves code in place.
