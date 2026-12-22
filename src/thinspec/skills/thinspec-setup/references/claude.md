# Claude Code

Use `--client claude` in the current local thread. If execution is remote, ask the user to select **Work locally** in this Project and choose the same folder. Do not install on another machine.

The installer uses `thinspec init`. For pending approval, point to the local server prompt or `/mcp`. “To show your design here, review the ThinSpec connection in this project. Tell me when you’re ready.” Respect refusal. Retry in this thread. A successful `claude mcp get thinspec` alone cannot confirm live access.

Check ThinSpec in `claude plugin list --json`. For the native pane, use `/thinspec` with the enabled plugin. If missing and authorized, reuse the matching marketplace or register the persistent checkout with `claude plugin marketplace add --scope local "<checkout>"`, then `claude plugin install --scope local thinspec@thinspec`. Use `/reload-plugins` if needed. Confirm rendering or get explicit acceptance of the verified web view. Still require live tracking and MCP.

Suggest another local thread only for a demonstrated loading problem. Resume with `/thinspec-setup` in that folder.
