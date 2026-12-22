# Codex

Use `--client codex`. Keep the project and chat open. The installer uses `thinspec init --no-claude --codex`. Review only this project's ThinSpec entries. If `possible_extra_hooks` appears, check the effective registrations for duplicates before continuing. Leave other scopes untouched. Project trust alone does not approve hooks.

If approval is pending, use this message and stop. In the CLI substitute `/hooks` for Settings.

> To track edits and test runs in <project>, open **Settings → Hooks** and review the ThinSpec entries. Approve only those you trust, then reply **Done** here.

On return, refresh settings and MCP once only if this host exposes a supported current-chat refresh. Do not use a second server or private sockets. Whether or not refresh is available, verify live hooks and MCP in this chat first. If both pass, continue here. Never repeat approval for unchanged trusted hooks.

If activation still fails, show both options in the [one-time recovery message](troubleshooting.md). On `$thinspec-setup resume`, skip installation, verify in this chat and continue the walkthrough on success. If still blocked, explain the remaining issue without another handoff.

On verified MCP call `open_panel`. If offered, mention **Open in side panel**. A text response cannot confirm rendering. If necessary ask only “Can you see your design tree in the side panel?” On confirmation continue straight to the walkthrough. If unavailable, offer the verified browser view and wait for explicit acceptance. This never waives tracking checks.
