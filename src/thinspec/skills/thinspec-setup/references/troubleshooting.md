# When a check fails

Diagnose only failed checks. Give one actionable remedy. Retest before advancing.

- Wrong CLI revision or edited guide: preserve local changes. Explain the shared impact and get approval before replacing the CLI. After an authorized upgrade run the client’s init command to refresh both skills, then recheck.
- Missing MCP tools: check `codex mcp get thinspec` or `claude mcp get thinspec` in the target. Check approval, executable, working directory and the actual error. If only rendering fails, keep the viewer available. Avoid inferring Desktop behavior from CLI flags.
- No hook events: check approval, enabled handlers, matchers, the host's PATH and recent relevant `.thinspec/hook-errors.log` entries. Missing executables can silently skip hooks. If still unknown, report the gap without reinstalling or repeatedly asking for new chats.

**Codex fallback.** Offer one handoff only if checks after approval indicate that this chat has not loaded the integration. A missing pane alone is never a reason. If already resuming, report the specific remaining blocker and stop.

- CLI: if the current thread can be resumed, suggest exiting the CLI and running `codex resume <thread-id> '$thinspec-setup resume'` in the same folder, using the actual ID. Otherwise use the manual fallback below.
- Desktop: if a supported new-chat tool is available and the exact local project is known, offer “Your project is configured, but tracking hasn’t started in this chat. Would you like me to continue in a new chat in <project>?” Only on explicit request, start one local chat in that project with the prompt below and any user-stated goal. Never create a worktree or run setup twice.
- Manual fallback: ask the user to open one new chat in the same project and send the prompt below. End with it.

```text
$thinspec-setup resume
```
