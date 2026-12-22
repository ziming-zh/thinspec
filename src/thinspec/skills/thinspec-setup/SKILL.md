---
name: thinspec-setup
description: Set up ThinSpec, give a first-use walkthrough, show both the Codex MCP panel and live web viewer, or diagnose missing views and unverified tracking. Leave implementation to thinspec-rules.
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
4. Run `thinspec check` and `thinspec status`. Report any warnings, then continue to **Show the graph**. Never grant trust on the user's behalf.

## Show the graph

For Codex setup, tours and general requests to open ThinSpec, present **both views** for the same project. Attempt each independently, even when the other succeeds or fails. Honor requests for just one view or for no browser launch.

1. **Codex MCP panel** — Compare MCP `overview` with the target's local `thinspec status`. If they disagree, report the mismatch and avoid opening another project's panel. Otherwise call `open_panel` in the user's conversation. If shown inline, point out **Open in side panel** when available. Distinguish a requested panel from confirmed rendering. A CLI test, text response or browser tab cannot establish native display.
2. **Live web viewer** — Reuse a viewer only if verified for this target. Otherwise run `thinspec serve --open` from the project root and keep it running. Use `--port` with a free port if 8765 is busy. Omit `--open` for a link-only request. Check the actual loopback URL and compare `/api/state` with local `thinspec state` (project, nodes and tasks). Share a clickable link even when the native panel opened. If serving fails, label `thinspec view` as a snapshot or `thinspec status` as text.

If Codex lacks ThinSpec tools after setup, still provide the web viewer. Tell the user to reopen the target project, review trust and hooks when prompted, and ask “Open the ThinSpec MCP panel” in a fresh conversation. If the client returns only text, report that limitation. In Claude Code, use the plugin's `/thinspec` command for the native pane alongside the viewer.

## Guide one interaction

For a fresh template, read the project brief or README. Propose one sentence for the core, one design choice with its alternative and one measurable check. Ask only for missing decisions. Let the user review the proposal before writing it. Keep existing designs intact during a tour.

Invite the user to select a real node and inspect a rule or task. If none exists, explain the placeholder and propose the first task without starting it. A trial is a run of the designated check. Reaching the estimate prompts a review. At the default twofold threshold the next covered edit or check can be refused. In the Codex panel, Extend, Step back and Ban prepare drafts for a paused task. The user sends their choice and the agent records it. Step back revises the design and leaves code in place.

End with the project path and separate results for the native panel, web viewer (include the verified link) and hooks. Explain that the panel lets the user draft decisions in chat and the web viewer follows the graph as work changes. Distinguish configured hooks from observed automatic counting. Verify the latter on the first authorized edit by checking its task and session in the ledger. If no such event exists, say tracking is unverified. Leave one concrete next action for the user.
