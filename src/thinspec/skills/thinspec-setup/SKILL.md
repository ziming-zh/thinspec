---
name: thinspec-setup
description: Install ThinSpec in a project, resume after hook approval, verify live tracking, open the native and web views, or guide the first design decision. Supports Codex and Claude Code, including local threads in Claude Projects. Leave implementation to thinspec-rules.
---

# Get started with ThinSpec

Use the user's language except for the fixed English walkthrough in section 6. Run checks in the background. Follow section 5 for one short next action. No design prompts until ready. Never start tasks or implement during setup.

## 1. Choose the project

- Default to the initially opened folder unless explicitly directed elsewhere. State the path before writing. Check it, ancestors and obvious children for ThinSpec roots. Ask once if ambiguous. Never switch to a nested Git repo automatically or create a second ledger to fix a panel.
- Confirm the host works in that folder. An attachment or CLI `--root` alone cannot change the host's project. Keep installation sources separate.
- Explanation only? Answer without side effects. View only? Verify identity and show that view. For a recheck, tour or return after approval, skip installation. Follow the client's return instructions and section 4.

## 2. Install only what is missing

Check the executable path and `thinspec --version`. Use the requested branch or checkout. For a clean install use Python 3.9+ and `uv tool install git+https://github.com/ziming-zh/thinspec.git` (append `@<branch>` when specified), or use pipx. The MCP client SDK is unnecessary. Explain the impact before replacing an existing shared CLI. Keep hooks and MCP project-local.

Inspect existing settings first. Resolve custom file conflicts and preserve designs and history. Run init in the target only for missing integrations, upgrades or requested refreshes. It updates both skills. Check each selected client separately.

## 3. Activate in the user's client

### Codex

Use `thinspec init --no-claude --codex`. Check the ThinSpec server in `.codex/config.toml` and SessionStart, PreToolUse, PostToolUse and Stop in `.codex/hooks.json`.

Stay in this chat. If hooks await approval, use section 5 immediately. Project trust alone is insufficient. Never approve for the user or edit trust records.

After approval, use a supported current-chat settings and MCP refresh once if available. Never start a separate server or access private sockets to force it. With or without refresh, verify live delivery in section 4. `$thinspec-setup resume` means the fallback has already been taken. Recheck without reinstalling.

### Claude Code and Claude Projects

- Stay in the same Project and local thread. Only if execution is remote, ask for **Work locally** or **Work in a local folder** on the target. Never install elsewhere to fix local access.
- Use `thinspec init`. Check `.claude/settings.json`, `.mcp.json`, both skills in `.claude/skills/` and `claude mcp get thinspec`. For pending approval, point to the local prompt or `/mcp`. If unavailable, run `claude` from that folder for review. Respect rejection. Retry live checks here after approval. Suggest another local thread only for a demonstrated loading failure.
- Check ThinSpec in `claude plugin list --json`. The native pane requires the plugin. If missing and authorized, reuse the matching marketplace or register the persistent requested checkout via `claude plugin marketplace add --scope local "<checkout>"`, then `claude plugin install --scope local thinspec@thinspec`. Use `/reload-plugins` if needed. `/thinspec-setup` resumes the tour.

For Cursor use `thinspec init --no-claude --cursor`. For a client without hooks use `thinspec init --no-claude --agents-md`. Explain manual reporting and the absence of automatic enforcement.

## 4. Run verification now

Run the applicable checks yourself. Reuse local results from this run if unchanged. Respect read-only and browser preferences.

1. **Project and hooks.** Baseline `.thinspec/sessions/*.json`. Run `thinspec --root "<target>" check` and `thinspec --root "<target>" status` as separate calls. Inspect warnings and failures. Skip project tests and `check --rules`.
2. **Delivery.** Confirm fresh `pre` and `post` from this thread via host traces or advancing `last_ts` and `last_kind`. A shell read can overwrite `post` with its own `pre`. If needed, observe the session file concurrently during one read-only call with a short timeout. Ignore stale or unrelated events. Reads may leave the ledger unchanged.
3. **MCP.** In Codex and Claude call `overview` here. Compare project, nodes and tasks with local status. Stop using a mismatched connection. Tool listings, external probes and matching empty templates alone cannot prove identity.
4. **Views.** In Codex call `open_panel` on verified MCP and mention **Open in side panel** if offered. In Claude guide the user to `/thinspec`. Text alone cannot confirm rendering. Also reuse or start the project's live viewer via `thinspec --root "<target>" serve --open`. Keep it alive. Omit `--open` for link only. If busy choose a free `--port`. Match loopback `/api/state` project, nodes and tasks to local `thinspec state` before linking. On failure offer a labeled snapshot (`thinspec view`) or text. Never substitute a demo.
5. **Later, during real work only.** Require actual `patch` and `trial` events matching session, task and file or command, and a real refusal without side effects for enforcement. Flag gaps. Never simulate events or consume trials during setup.

### When a check fails

Diagnose only failed checks. Give one actionable remedy. Retest before advancing.

- Missing MCP tools: check `codex mcp get thinspec` or `claude mcp get thinspec` in the target. Check approval, executable, working directory and the actual error. If only rendering fails, keep the viewer available. Avoid inferring Desktop behavior from CLI flags.
- No hook events: check approval, enabled handlers, matchers, the host's PATH and recent relevant `.thinspec/hook-errors.log` entries. Missing executables can silently skip hooks. If still unknown, report the gap without reinstalling or repeatedly asking for new chats.

## 5. Choose exactly one reply

Except for the ready walkthrough in section 6, use a bold status and one next action, at most four short lines plus a copyable message. No installation recap, tables, glossary, budget tutorial or generic closing offer. Show technical details only when requested. Put any verified viewer link before the final action.

**Codex approval pending.** Use `/hooks` in the CLI. In Desktop say:

> **Review hooks for <project>.** In **Settings → Hooks**, review this project's ThinSpec hooks and approve only those you trust. Reply “Done” here and I'll check them.

Stop here. Respect refusal. Never request another approval for unchanged, trusted hooks.

**Codex fallback.** Offer one handoff only if checks after approval indicate that this chat has not loaded the integration. A missing pane alone is never a reason. If already resuming, report the specific remaining blocker and stop.

- CLI: if the current thread can be resumed, suggest exiting the CLI and running `codex resume <thread-id> '$thinspec-setup resume'` in the same folder, using the actual ID. Otherwise use the manual fallback below.
- Desktop: if a supported new-chat tool is available and the exact local project is known, offer “Want me to continue in a new chat in <project>?” Only on explicit request, start one local chat in that project with the prompt below and any user-stated goal. Never create a worktree or run setup twice.
- Manual fallback: ask the user to open one new chat in the same project and send the prompt below. End with it.

```text
$thinspec-setup resume
```

**Readiness.** Before inviting design work, require correct root and configuration, successful local checks, all applicable live checks above and no pending approvals. For Codex and Claude require both hook phases and matching live MCP. Check SessionStart and Stop configuration without forcing a restart. For clients without hooks explicitly report manual mode. Counting and enforcement remain unverified until real work.

If only rendering is uncertain, ask whether the pane appeared. If unavailable, offer the verified web viewer and wait for explicit acceptance of web-only mode. This never waives tracking checks. Otherwise give only the next actionable blocker and stop.

**Ready.** For diagnostics or view-only requests, report the result and stop. For onboarding, send section 6 in the first reply after all applicable checks pass, including when the user confirms the pane or accepts web-only mode. Do not wait for another prompt.

## 6. Fixed first-use walkthrough

Show this walkthrough once after setup passes or when the user requests a tour. Use the English wording below verbatim, including the closing line. Render the Markdown without code fences, substitute the verified viewer URL and append exactly one closing line.

```markdown
### ✅ ThinSpec is ready

You decide what to build and which rules must hold. I’ll organize those decisions into a design tree, implement the plan you approve and report progress.

**[Open your project](<verified-url>)** and select **Core** at the root of the Abstraction Tree.

| Term | What it means |
|---|---|
| Core | The main goal of your project |
| Design | A key decision about how to reach that goal |
| Component | A part of the system that puts a design into practice |
| Invariant | A rule that must always hold |
| Task | A specific piece of work for me to complete |

**Your role**

1. Review the design tree with me and confirm the decisions.
2. Agree on how to check each task and how many trials to budget. Each run of the agreed check counts as one trial.
3. Track progress in the panel. When a task needs your decision, you can extend the budget, step back to rethink the design or rule out an approach.
```

Choose the closing line from the project state and the user's brief. Replace placeholders with actual project details.

- Empty core, goal unknown: “What would you like to build? A sentence or two is enough. I’ll draft the tree and wait for your approval before saving it.”
- Empty core, goal known: “You want to <goal>. How will you know it works?” If success is already defined, use “I can draft the tree using your goal and acceptance criteria. Would you like to see it?”
- Existing design: “Select **<actual node title>** to read the design. Would you like to discuss the decision or see how to verify it?”

For manual mode, state that the user must report work manually and enforcement is unavailable. After the reply, propose a core sentence, one design choice with an alternative and a measurable first check. Wait for confirmation before writing. For existing work, follow the user's selected node instead.

Explain budgets when relevant. A trial is a run of the designated check. Reaching the estimate prompts review. At the default twofold threshold, the next covered edit or check can be refused. Extend, Step back and Ban draft decisions for the user. Record a choice only after the user sends it. Step back revises the design and leaves code in place.
