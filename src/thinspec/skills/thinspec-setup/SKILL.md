---
name: thinspec-setup
description: Set up ThinSpec in a new or existing project, give a first-use walkthrough, open the ThinSpec graph or diagnose a missing panel and unverified tracking. Use for onboarding or viewing ThinSpec. Leave implementation to thinspec-rules.
---

# Get started with ThinSpec

Work in the user's language. Explain the visible outcome in one sentence. People choose the design and decide what to do when work stalls. ThinSpec shows the design, the check for each task and the effort spent.

## Find the right project

Identify the target from the request and working directory. Check for a local `.thinspec/config.json` and any enclosing ThinSpec project. An ancestor can supply a convincing but unrelated graph. Resolve ambiguous targets before writing. Keep the ThinSpec source checkout separate from the project being set up.

For a tour or a request to open an existing panel, go straight to **Show the graph**. For an explanation alone, answer without installing anything. Setup alone does not authorize implementing a feature or consuming a trial.

## Set up when requested

1. Check `thinspec --version` and the executable path. Use the user's specified checkout or version if given. If missing, use Python 3.9+ and `uv tool install git+https://github.com/ziming-zh/thinspec.git` (or `pipx install git+https://github.com/ziming-zh/thinspec.git`). For a local checkout use its absolute path instead of the Git URL. Respect installation permissions. Verify the command is on the agent's PATH. The Python MCP SDK is only needed for client tests.
2. Inspect existing project setup. Skip initialization when the requested integration is already present. Preserve existing design files and custom client configuration. If a conflicting MCP entry or customized ThinSpec skill would be replaced, explain the conflict before changing it.
3. From the target root run only the applicable command. Codex uses `thinspec init --no-claude --codex`. Claude Code uses `thinspec init`. Cursor hooks use `thinspec init --no-claude --cursor`. For a client without hooks use `thinspec init --no-claude --agents-md` and explain that work must be reported manually. The default init includes Claude Code.
4. Run `thinspec check` and `thinspec status`. Report any warnings. If the current session lacks new tools, offer the live viewer now. Explain which project to reopen, what hook or trust prompt to review and what to ask in the new session. Never grant trust on the user's behalf.

## Show the graph

- Compare the local graph with MCP `overview` when available. If project identities disagree, use the target's local viewer and report the mismatch.
- In Codex with ThinSpec MCP, call `open_panel`. If shown inline, point out **Open in side panel** when available. A tool response alone cannot confirm that the host displayed it.
- In Claude Code with the ThinSpec plugin, invite the user to run `/thinspec`. The plugin is separate from the CLI.
- If the native panel is unavailable or returns text only, run `thinspec serve` in the target root, keep the process alive during the tour, verify the local URL and share it. If port 8765 is busy, select a free port with `--port`. Never link to an unverified existing server. If serving is unavailable, use `thinspec view` for a snapshot or `thinspec status` for text. Label the display the user actually has.

## Guide one interaction

For a fresh template, read the project brief or README. Propose one sentence for the core, one design choice with its alternative and one measurable check. Ask only for missing decisions. Let the user review the proposal before writing it. Keep existing designs intact during a tour.

Invite the user to select a real node and inspect a rule or task. If none exists, explain the placeholder and propose the first task without starting it. A trial is a run of the designated check. Reaching the estimate prompts a review. At the default twofold threshold the next covered edit or check can be refused. In the Codex panel, Extend, Step back and Ban prepare drafts for a paused task. The user sends their choice and the agent records it. Step back revises the design and leaves code in place.

End with the project path, actual display or link, MCP availability and hook evidence. Distinguish configured hooks from observed automatic counting. Verify the latter on the first authorized edit by checking its task and session in the ledger. If no such event exists, say tracking is unverified. Leave one concrete next action for the user.
