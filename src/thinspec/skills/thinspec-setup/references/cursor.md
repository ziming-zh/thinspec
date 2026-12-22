# Cursor

Use `--client cursor`. The installer uses `thinspec init --no-claude --cursor` and checks the project’s five Cursor hook registrations. This integration uses the web viewer. Skip native panel and MCP checks.

If review is needed, explain that the project hooks let ThinSpec follow edits and test runs. Respect the user's choice. Verify a real Shell call in this workspace through `preToolUse` and `afterShellExecution` using host traces or the observer with this conversation's actual ID. Leave `afterFileEdit` verification for the first authorized edit.

Open the verified project viewer and give the walkthrough. If the workspace has not loaded the entries, review `.cursor/hooks.json` and reopen the same workspace once. Do not install a second client's integrations.
