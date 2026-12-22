# When a check fails

Diagnose only failed checks. Give one actionable remedy. Retest before advancing.

- Wrong CLI revision or edited guide: preserve local changes. Explain the shared impact and get approval before replacing the CLI. After an authorized upgrade run the client’s init command to refresh both skills, then recheck.
- Missing MCP tools: check `codex mcp get thinspec` or `claude mcp get thinspec` in the target. Check approval, executable, working directory and the actual error. If only rendering fails, keep the viewer available. Avoid inferring Desktop behavior from CLI flags.
- No hook events: check approval, enabled handlers, matchers, the host's PATH and recent relevant `.thinspec/hook-errors.log` entries. Missing executables can silently skip hooks. If still unknown, report the gap without reinstalling or repeatedly asking for new chats.

**Codex only.** After approval and a real check in this chat, use the message below once if the project configuration is correct but hooks or MCP still appear unloaded. Address known errors directly. A missing panel alone does not warrant a new chat. On resume, never repeat this step.

Show both options together in the user's language. Substitute the actual folder name (full path if ambiguous). If only MCP is missing, replace “automatic tracking” with “the ThinSpec connection”. Never create a chat or worktree for the user. End with the command and wait for successful verification before the walkthrough.

> ThinSpec is installed in **<folder>**. I couldn’t verify automatic tracking in this chat yet. Please choose either option to continue.
>
> 1. **Start a new chat** in the same project folder, **<folder>**.
> 2. **Keep this chat** by fully quitting Codex, reopening it and returning to this conversation.
>
> No reinstall needed. After either step, send this line so I can check again and continue setup.

```text
$thinspec-setup resume
```
