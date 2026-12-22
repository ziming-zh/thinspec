# Codex

Use `--client codex`. Keep the project and chat open. The installer uses `thinspec init --no-claude --codex`. Review only this project's ThinSpec entries. If `possible_extra_hooks` appears, check the effective registrations for duplicates before continuing. Leave other scopes untouched. Project trust alone does not approve hooks.

If approval is pending, use this message and stop. In the CLI substitute `/hooks` for Settings.

> To track edits and test runs in <project>, open **Settings → Hooks** and review the ThinSpec entries. Approve only those you trust, then reply **Done** here.

On return, refresh settings and MCP once only if this host exposes a supported current-chat refresh. Do not use a second server or private sockets. Whether or not refresh is available, verify live hooks and MCP in this chat first. If both pass, continue here. Never repeat approval for unchanged trusted hooks.

If activation still fails, show both options in the [one-time recovery message](troubleshooting.md). On `$thinspec-setup resume`, skip installation, verify in this chat and continue the walkthrough on success. If still blocked, explain the remaining issue without another handoff.

After live hooks and MCP pass, call `open_panel` and verify the web viewer for this project. Never claim a panel rendered from a text response. If the panel is unavailable or visibility is unknown, use the verified viewer link immediately. Do not ask for panel confirmation.

## First design conversation

For setup and resume, use this introduction in the user’s language (verbatim for English) in the same reply. Substitute the verified project link. Skip examples, setup reports and requests to click or confirm.

> ThinSpec turns your decisions into a [design tree for <project>](<verified-url>). The **Core** defines what you want to achieve. Each **Design** explains how you’ll achieve it. **Components** are the parts that carry out those decisions.
>
> As I work, ThinSpec automatically tracks code changes and test runs so you can follow progress and see when a task needs your input.
>
> **What would you like to build?** One sentence is enough. I’ll draft your first design for review before saving anything.

If the goal is already known, replace only the last paragraph with one question about success or an unresolved decision. For an existing tree, ask which part of a real, named node to improve. After the reply, draft the goal, a design choice and a measurable check. Wait for approval before saving.
