# ThinSpec first-run experience

**Status** — Implemented for evaluation on `feat/scripted-setup`. Ship and evaluate Codex first, then Claude Code, then Cursor. Each client has its own acceptance criteria. Live client acceptance is still pending.

## What the user should experience

A new user pastes the existing README request into their project chat. They learn why ThinSpec needs permission, see their own project and make one design decision. They never need to interpret a diagnostic report.

1. **Welcome.** Name the target and explain the benefit in one sentence. “I’ll set up ThinSpec in `<project>` so you can review the design and follow my work in the project view.”
2. **Install quietly.** Ask about scope only if the target is ambiguous. Keep the agent in the current project and chat whenever possible.
3. **Ask only for a needed action.** Explain the benefit, where to click and how to continue. “To track edits and test runs in this project, review ThinSpec in **Settings → Hooks**. Approve only the hooks you trust, then reply **Done** here.”
4. **Verify and show the project.** Recheck in the same chat. Provide a verified viewer link. In Codex and Claude Code, use the verified link immediately when panel visibility is unknown. Keep the user’s goal across any handoff.
5. **Introduce the design tree.** After all applicable checks pass, show the introduction once in the user’s language. Use a real node if one exists. For an empty Codex project, explain Core, Design, Components and automatic tracking, then ask what the user wants to build. Skip sample projects. If the goal is known, ask about success instead. Wait for confirmation before writing a design.

No tasks, implementation, synthetic events or trial consumption during setup. Keep project-level hooks, existing budgets, ledger semantics and approval boundaries. No new public `doctor` command. Keep the README prompt unchanged.

## Patterns worth borrowing

| Reference | What ThinSpec should adopt |
|---|---|
| [Context Mode agent guide](https://github.com/mksglu/context-mode/blob/main/install.md) and [Codex instructions](https://github.com/mksglu/context-mode/blob/main/docs/install/codex.md) | One entry point that selects a single client guide. Keep the user's approval step and avoid global registration. |
| [Mengram quick start](https://github.com/alibaizhanov/mengram#readme) and [agent guide](https://mengram.io/agent-install.txt) | Point the agent to one authoritative installation source. Prefer automation and reserve manual instructions for failures. |
| [Claude-Mem quick start](https://github.com/thedotmack/claude-mem#quick-start) | Separate unattended preparation from decisions only the user can make. |
| [GitNexus quick start](https://github.com/abhigyanpatwari/GitNexus#quick-start) and [installer](https://github.com/abhigyanpatwari/GitNexus/blob/main/gitnexus/src/cli/setup.ts) | Put repeatable configuration in code. Finish with a useful action on the user's own project. |

## One entry point, three client guides

Layout under `src/thinspec/skills/thinspec-setup/`:

```text
SKILL.md                       # intent, project scope, client selection, readiness
scripts/setup.py               # shared installation and local checks
references/codex.md            # approval, live checks, panel, recovery
references/claude.md      # local execution, MCP approval, plugin pane
references/cursor.md           # Cursor events and browser viewer
references/walkthrough.md      # first-use copy for Claude Code and Cursor
references/troubleshooting.md  # only on a failed check
```

Keep the entry point around 40–60 lines. Read only the selected client's guide, then the walkthrough on success or the relevant recovery instructions on failure. A diagnostic request ends with its result. A view-only request never initiates installation. Do not maintain three copies of shared policy.

### Script responsibilities

- [ ] **Bootstrap.** A clean machine has no installed skill. Let the agent locate the guide and helper in the requested repository revision before project init. Ship the same resources in the wheel and installed skills. Test the original README prompt without a preinstalled CLI, checkout or global skill.
- [ ] **Source identity.** Resolve an explicitly requested latest branch to a commit once. Compare the installed CLI source and bundled guide with that revision. A matching version string or branch name is insufficient. Handle unknown provenance explicitly and explain the impact before replacing a shared installation.
- [ ] **Scope.** Use the initial folder or explicit target. Inspect ancestor and immediate child roots before writing. Stop for ambiguity. Never redirect into a nested Git repository or create another ledger as a repair.
- [ ] **Run once.** Default to a read-only check. Allow initialization only on an explicit install path. Reuse ThinSpec's existing init, configuration and check logic. Preserve custom settings, linked files, unrelated hooks, design and history. Refresh official skill resources together on an authorized upgrade.
- [ ] **Report evidence.** Return compact JSON with root, client, source, changes, local checks, missing prerequisites and suggested next action. Separate configuration, observed events, live MCP identity and rendered views. Unknown stays unknown.
- [ ] **Observe real events.** Use host traces or a bounded read-only observer for the current thread during a separate ordinary tool call. Reject stale, unrelated and parent-project evidence. A later pre-event can overwrite post. A timeout means unverified. Avoid rerunning successful checks unless the inputs changed.

### Agent responsibilities

Select the client actually running tools. Handle user approvals and live tool calls in that conversation. Check the viewer's project identity against local state before sharing it. Show the next useful action in plain language. Keep raw JSON, command logs and technical diagnostics out of the normal reply. Never infer runtime success from files or a separate process.

## Client rollout

### P0 — Codex

- [ ] Use `thinspec init --no-claude --codex`. Inspect project MCP, all four project hook registrations and both installed skills. Detect duplicate registrations without modifying user-level settings.
- [ ] Ask for review only when needed via Desktop Settings → Hooks or CLI `/hooks`. Never approve for the user. On “Done”, stay in the same thread. Use supported host refresh only when exposed. Do not promise automatic reload.
- [ ] Require fresh PreToolUse and PostToolUse evidence in this thread plus a real `overview` matching the intended project. Two identical templates alone do not establish identity. Request `open_panel` and provide the verified live web viewer.
- [ ] For both initial setup and resume, verify that the same reply links the project, teaches from the actual Core and ends with one design question. Unconfirmed rendering alone must never interrupt the tour.
- [ ] If activation still fails after approval and a live check, show both options together once. Start a new chat in the same project folder or fully quit Codex and return to the original chat. Both paths use `$thinspec-setup resume`. Recheck without reinstalling, repeating approval or requesting another handoff.

**Release test:** Start in a standalone empty folder with no ThinSpec ancestor. Repeat with an existing installation and with a nested folder. The earlier test6 run had a configured parent and cannot establish clean first-run behavior. Record same-chat success separately from fallback success.

### P1 — Claude Code

- [ ] Use `thinspec init`. Verify the actual local execution folder, project settings, MCP registration and skills. Keep the user in their existing local thread when possible.
- [ ] Guide pending server approval in the execution thread. Require matching live `overview` and current-thread pre/post events. A CLI connection check alone is insufficient.
- [ ] Check the optional plugin separately. Show the native pane via `/thinspec` when available, plus the verified web viewer. Use the verified web view immediately when the pane is unavailable. Keep MCP approval and live tracking mandatory.

**Release test:** Verify that the observer uses the current Claude session even when a Codex thread ID is present. Cover local CLI, Desktop local execution, a remote project needing local selection, pending MCP approval and missing plugin. Verify the agent never starts design while blocked.

### P2 — Cursor

- [ ] Use `thinspec init --no-claude --cursor`. Verify the five Cursor events in `.cursor/hooks.json`. Confirm discovery of the installed `.cursor/skills/thinspec-setup` in Cursor.
- [ ] Verify shell delivery using Cursor's own pre-tool and after-shell events. Leave edit counting until an authorized real edit. Show the verified web viewer. The Cursor installer configures hooks and the setup skill, so do not require a Codex MCP panel or Claude plugin.

**Release test:** Check a fresh workspace, existing user hooks, nested roots and an unrelated workspace. Verify no Codex or Claude files are added.

## First-use example for Claude Code and Cursor

Present the walkthrough in the user's language. The example below illustrates the same teaching pattern. Never create demo nodes in a user's project.

> **[Open your project](<verified-url>)** and select **Core**. This is where you decide what the project must achieve.
>
> For example, a spending tracker could have this design:
>
>     Track monthly spending       Core
>     └── Record expenses          Design
>         └── Expense entry form   Component
>
> A rule that must always hold (an **Invariant**) is that the monthly total equals the sum of recorded expenses. A first **Task** could be to add two expenses and check the total.
>
> What would you like to build? I’ll draft your tree for review before saving anything.

## Local evaluation

The isolated wheel ran three initializations and three read-only checks per client. These are median milliseconds with the CLI already available. The baseline ran version, init, check and status separately from `01fb945`, omitting init on return. The script also checks client configuration and packaged files.

| Client | Baseline init / return | Script init / return |
|---|---|---|
| Codex | 257 / 181 | 339 / 267 |
| Claude Code | 240 / 179 | 315 / 240 |
| Cursor | 274 / 250 | 291 / 234 |

The script groups commands into one agent call. These numbers exclude downloads, agent reasoning, approval and viewing. They cannot establish a faster chat experience.

In a temporary Codex App Server fixture with a local model stub, approval alone left the current thread without hooks. After the test host refreshed MCP configuration, a real shell call produced fresh pre and post events in the same thread and MCP overview matched the project. The skill cannot assume that the host exposes this refresh. Desktop interaction and live Claude Code and Cursor delivery still need testing.

## Acceptance and measurement

- [ ] Capture the current branch baseline before optimizing. Run at least three comparable first installs and three warm rechecks per client. Record client version, model, revision, cache state and project layout.
- [ ] Measure time to first useful prompt and time from approval to usable project view separately. Record user wait and network download time separately. Compare median and range, tool calls, user actions and handoffs. Count host calls and internal subprocesses separately.
- [ ] Aim for one setup invocation, one approval round if required, no duplicate init and no status tables on the normal path. Treat 3–6 host tool calls as an exploratory target, never a reason to skip evidence.
- [ ] Test missing CLI, stale same-version commit, conflicting settings, wrong MCP project, stale or pre-only events, declined approval, viewer port collision and repeated resume. Require a specific next action and no false success.
- [ ] Verify the wheel and project-installed resources, run the full regression suite and inspect actual chat transcripts for first-use clarity. A passing script test cannot establish that the agent followed the interaction design.
- [ ] After onboarding, use a separately authorized sample task to verify one edit, one trial and a budget refusal without side effects. Do not include this in first-run time.

Review the shared script and Codex path first. Keep Claude and Cursor changes in separate reviews. Do not merge a client on the strength of another client's tests.
