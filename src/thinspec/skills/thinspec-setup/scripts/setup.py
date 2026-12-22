"""Run from the setup skill with Python 3.9+. Only --init may change the project."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import time

SKILL = Path(__file__).resolve().parents[1]
SOURCE = "git+https://github.com/ziming-zh/thinspec.git"


def run(*args, timeout=15):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise ValueError((result.stderr or result.stdout).strip()[:1200] or "Command failed: " + str(args[0]))
    return result.stdout.strip()


def cli_path(args):
    exe = shutil.which("thinspec")
    if not exe and args.init:
        source = SOURCE + ("@" + args.commit if args.commit else "")
        run("uv", "tool", "install", source, timeout=120)
        exe = shutil.which("thinspec")
    if not exe:
        raise ValueError("ThinSpec CLI missing from PATH. Check the tool installation and shell PATH.")
    if args.commit:
        # uv and pipx put the entry point under the tool environment's bin or Scripts.
        env = Path(exe).resolve().parent.parent
        metadata = list(env.glob("lib/python*/site-packages/thinspec-*.dist-info/direct_url.json"))
        metadata += list(env.glob("Lib/site-packages/thinspec-*.dist-info/direct_url.json"))
        commit = None
        if len(metadata) == 1:
            commit = json.loads(metadata[0].read_text()).get("vcs_info", {}).get("commit_id")
        if commit != args.commit:
            raise ValueError(f"Expected {args.commit}, found {commit or 'unknown revision'} at {exe}. "
                             "Verify the requested source before replacing a shared CLI.")
    return exe


def check_scope(root, confirmed):
    if not root.is_dir():
        raise ValueError("Choose an existing project folder.")
    if confirmed or (root / ".thinspec/config.json").is_file():
        return
    others = [str(p) for p in (*root.parents, *root.iterdir())
              if (p / ".thinspec/config.json").is_file()]
    if others:
        raise ValueError(f"Confirm project scope before initializing. Other ThinSpec roots: {others}")


def read_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return data


def check_mcp(root, client):
    if client == "claude":
        cfg = root / ".mcp.json"
        server = read_json(cfg).get("mcpServers", {}).get("thinspec") if cfg.exists() else None
        if server is None:
            return False
        if server != {"command": "thinspec", "args": ["mcp"]}:
            raise ValueError(f"Review custom MCP configuration in {cfg}")
        return True
    cfg = root / ".codex/config.toml"
    if not cfg.exists():
        return False
    text = cfg.read_text(encoding="utf-8")
    try:
        import tomllib
    except ImportError:  # Python 3.9 and 3.10: recognize the generated block only.
        if "[mcp_servers.thinspec]" not in text:
            return False
        block = text.split("[mcp_servers.thinspec]", 1)[1].split("# thinspec:end", 1)[0]
        valid = block.strip() == 'command = "thinspec"\nargs = ["mcp"]\nenv = { THINSPEC_AGENT = "codex" }'
    else:
        server = tomllib.loads(text).get("mcp_servers", {}).get("thinspec")
        if server is None:
            return False
        valid = (server.get("command") == "thinspec" and server.get("args") == ["mcp"]
                 and server.get("enabled", True) and server.get("env", {}).get("THINSPEC_AGENT") == "codex")
    if not valid:
        raise ValueError(f"Review MCP configuration in {cfg}")
    return True


def check_hooks(path, client):
    settings = read_json(path) if path.exists() else {}
    if settings.get("disableAllHooks"):
        raise ValueError(f"Hooks disabled in {path}")
    groups = settings.get("hooks", {})
    cursor = client == "cursor"
    if cursor:
        events = ["sessionStart", "preToolUse", "afterFileEdit", "afterShellExecution", "stop"]
        pre = "Shell|StrReplace|Write|Delete"
    else:
        events = ["SessionStart", "PreToolUse", "PostToolUse", "Stop"]
        pre = "^(Bash|apply_patch|mcp__.*thinspec.*)$"
        if client == "claude":
            events.append("PostToolUseFailure")
            pre = "^(Edit|Write|MultiEdit|NotebookEdit|Bash|mcp__.*thinspec.*)$"
    expected = "thinspec hook" + ("" if client == "claude" else " --agent " + client)
    command = f"if command -v thinspec >/dev/null 2>&1; then {expected}; fi"
    missing = []
    for event in events:
        handlers = [(g, h) for g in groups.get(event, []) for h in ([g] if cursor else g.get("hooks", []))
                    if "thinspec hook" in h.get("command", "")]
        if not handlers:
            missing.append(event)
            continue
        group, hook = handlers[0]
        matcher = pre if event.lower() == "pretooluse" else "*"
        actual = hook["command"]
        if cursor and actual != command:
            exe = shlex.quote(shutil.which("thinspec") or "")
            command_ok = actual == command.removesuffix("fi") + f"elif [ -x {exe} ]; then {exe} hook --agent cursor; fi"
        else:
            command_ok = actual == command
        if (len(handlers) != 1 or not command_ok or group.get("matcher", "*") != matcher
                or (not cursor and (hook.get("type") != "command" or len(group["hooks"]) != 1))):
            raise ValueError(f"Review custom or duplicate {event} in {path}")
    return missing


def integration(root, client):
    folder = root / ("." + client)
    hooks = folder / ("settings.json" if client == "claude" else "hooks.json")
    missing = check_hooks(hooks, client)
    if client != "cursor":
        if not check_mcp(root, client):
            missing.append("MCP")
        if not (folder / "skills/thinspec-rules/SKILL.md").is_file():
            missing.append("thinspec-rules")
    guide = (root / ".agents" if client == "codex" else folder) / "skills/thinspec-setup"
    files = [Path("SKILL.md"), Path("scripts/setup.py")]
    files.extend(Path("references") / (name + ".md") for name in (client, "walkthrough", "troubleshooting"))
    for name in files:
        file = guide / name
        if not file.is_file():
            missing.append(str(file.relative_to(root)))
        elif file.read_bytes() != (SKILL / name).read_bytes():
            raise ValueError(f"Project and source differ at {file}. Review local edits before refreshing skills.")
    return missing


def observe(root, sid):
    """Sample only the named host thread. Wait for a separate, real tool call."""
    if not sid or sid == "unknown" or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,80}", sid):
        raise ValueError("Need the actual current session ID to observe hooks. Use host traces otherwise.")
    path = root / ".thinspec/sessions" / (sid + ".json")
    since = time.time()
    deadline = time.monotonic() + 15
    phases = []
    print(json.dumps({"watching": sid, "next": "Run pwd in a separate host tool call now"}), flush=True)
    while time.monotonic() < deadline:
        try:
            event = read_json(path)
            ts = event.get("last_ts", 0)
            if since < ts <= time.time() and event.get("last_kind") == ("post" if phases else "pre"):
                phases.append(event["last_kind"])
                since = ts
                if len(phases) == 2:
                    break
        except (FileNotFoundError, json.JSONDecodeError):
            pass  # The host may be creating or updating the file.
        time.sleep(0.02)
    return phases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--client", choices=["codex", "claude", "cursor"], required=True)
    parser.add_argument("--commit", help="Expected full Git SHA for a requested Git installation")
    parser.add_argument("--confirmed-root", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true", help="Install a missing CLI and initialize missing integrations")
    mode.add_argument("--watch", action="store_true", help="Observe a concurrent read-only tool call")
    parser.add_argument("--session")
    args = parser.parse_args()
    root = args.root.resolve()
    client = args.client
    report = dict(root=str(root), client=args.client, local_ok=False, live_mcp="not_applicable" if client == "cursor" else "unverified",
                  observed_hooks=[], initialized=False)
    try:
        if args.commit and not re.fullmatch("[0-9a-f]{40}", args.commit):
            raise ValueError("Use a full Git commit SHA")
        check_scope(root, args.confirmed_root)
        exists = (root / ".thinspec/config.json").is_file()
        if not exists and not args.init:
            raise ValueError("No ThinSpec configuration in the exact target folder")
        missing = integration(root, client)
        exe = cli_path(args)
        report.update(cli=exe, version=run(exe, "--version"))
        if args.commit:
            report["commit"] = args.commit
        if client == "codex":
            home = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
            candidates = [home / "hooks.json", *(p / ".codex/hooks.json" for p in root.parents)]
            for path in candidates:
                if path.is_file() and path.resolve() != (root / ".codex/hooks.json").resolve():
                    if "thinspec hook" in path.read_text(encoding="utf-8"):
                        report.setdefault("possible_extra_hooks", []).append(str(path))
        cli = [exe, "--root", str(root)]
        if args.init and (not exists or missing):
            run(*cli, "init", *([] if client == "claude" else ["--no-claude", "--" + client]))
            report["initialized"] = True
            missing = integration(root, client)
        if missing:
            raise ValueError("Missing: " + ", ".join(missing))
        report["check"] = run(*cli, "check")
        report["status"] = run(*cli, "status")[:2000]
        report["local_ok"] = True
        if args.watch:
            session_var = {"claude": "CLAUDE_CODE_SESSION_ID", "codex": "CODEX_THREAD_ID"}.get(client)
            sid = args.session or (os.getenv(session_var) if session_var else None)
            report["observed_hooks"] = observe(root, sid)
            if report["observed_hooks"] != ["pre", "post"]:
                raise ValueError("Incomplete hook evidence. Check host traces and approval.")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, re.error, subprocess.TimeoutExpired) as exc:
        report["error"] = str(exc)
    print(json.dumps(report, ensure_ascii=False))
    return int("error" in report)


if __name__ == "__main__":
    sys.exit(main())
