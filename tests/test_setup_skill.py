"""Exercise the standalone skill as installed, using this checkout's real CLI."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

import pytest

from thinspec.install import ASSETS

GUIDE = ASSETS.parent / "skills/thinspec-setup"
SCRIPT = GUIDE / "scripts/setup.py"


@pytest.fixture
def project(tmp_path, monkeypatch):
    # The user's installed CLI and home configuration must not affect these tests.
    bin_dir = tmp_path / "tool bin"
    bin_dir.mkdir()
    cli = bin_dir / "thinspec"
    cli.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -m thinspec "$@"\n')
    cli.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("PYTHONPATH", str(ASSETS.parents[1]))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "home"))
    root = tmp_path / "new project"
    root.mkdir()
    return root


def invoke(root, *flags, client="codex", script=SCRIPT, success=True):
    result = subprocess.run([sys.executable, str(script), "--root", str(root), "--client", client, *flags],
                            capture_output=True, text=True, timeout=25)
    assert result.returncode == (0 if success else 1), (result.stdout, result.stderr)
    return json.loads(result.stdout.splitlines()[-1])


@pytest.mark.parametrize("client,folder", [("codex", ".agents"), ("claude", ".claude"), ("cursor", ".cursor")])
def test_install_and_read_only_return(project, client, folder):
    result = invoke(project, "--init", client=client)
    assert result["initialized"] and result["local_ok"] and not result["observed_hooks"]
    assert result["live_mcp"] == ("not_applicable" if client == "cursor" else "unverified")
    assert (project / ".claude").exists() == (client == "claude")
    assert (project / ".codex").exists() == (client == "codex")
    assert (project / ".cursor").exists() == (client == "cursor")
    guide = project / folder / "skills/thinspec-setup"
    for file in [GUIDE / "SKILL.md", SCRIPT, *GUIDE.glob("references/*.md")]:
        assert (guide / file.relative_to(GUIDE)).read_bytes() == file.read_bytes()
    def snapshot():
        return {f: f.stat().st_mtime_ns for f in project.rglob("*") if f.is_file()}
    before = snapshot()
    assert invoke(project, script=guide / "scripts/setup.py", client=client)["local_ok"]
    assert not invoke(project, "--init", client=client)["initialized"]
    assert snapshot() == before
    assert (project / ".thinspec/ledger.jsonl").read_bytes() == b""


def test_wrong_revision_and_ambiguous_roots_do_not_write(project):
    assert "Expected" in invoke(project, "--init", "--commit", "a"*40, success=False)["error"]
    assert not list(project.iterdir())
    invoke(project, "--init")
    child = project / "child"
    child.mkdir()
    for flags in ([], ["--init"]):
        assert "scope" in invoke(child, *flags, success=False)["error"]
    assert not list(child.iterdir())
    assert invoke(child, "--init", "--confirmed-root")["local_ok"]


def test_invalid_hooks_and_missing_mcp_fail_without_repair(project):
    invoke(project, "--init")
    config = project / ".codex/config.toml"
    config.write_text("")
    assert "MCP" in invoke(project, success=False)["error"]
    assert config.read_text() == ""
    hooks = project / ".codex/hooks.json"
    data = json.loads(hooks.read_text())
    data["hooks"]["PreToolUse"] *= 2
    hooks.write_text(json.dumps(data))
    assert "duplicate" in invoke(project, "--init", success=False)["error"]
    assert json.loads(hooks.read_text()) == data


@pytest.mark.parametrize("client,override", [("codex", False), ("claude", False), ("claude", True)])
def test_observer_ignores_other_threads_and_stale_phases(project, monkeypatch, client, override):
    invoke(project, "--init", client=client)
    monkeypatch.setenv("CODEX_THREAD_ID", "current" if client == "codex" else "other")
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "current" if client == "claude" and not override else "other")
    folder_name = ".claude" if client == "claude" else ".agents"
    script = project / folder_name / "skills/thinspec-setup/scripts/setup.py"
    flags = ["--session", "current"] if override else []
    folder = project / ".thinspec/sessions"
    folder.mkdir(exist_ok=True)
    current = folder / "current.json"
    current.write_text(json.dumps(dict(last_kind="pre", last_ts=time.time()-30)))
    with subprocess.Popen([sys.executable, str(script), "--root", str(project), "--client", client,
                           "--watch", *flags], text=True, stdout=subprocess.PIPE) as proc:
        assert json.loads(proc.stdout.readline())["watching"] == "current"
        for name, kind in [("other", "pre"), ("current", "post"), ("current", "pre"), ("other", "post")]:
            (folder / (name + ".json")).write_text(json.dumps(dict(last_kind=kind, last_ts=time.time())))
            time.sleep(.1)
        assert proc.poll() is None
        current.write_text(json.dumps(dict(last_kind="post", last_ts=time.time())))
        output, _ = proc.communicate(timeout=4)
        assert json.loads(output)["observed_hooks"] == ["pre", "post"]


def test_external_hooks_are_reported_but_untouched(project):
    hooks = Path(os.environ["CODEX_HOME"]) / "hooks.json"
    hooks.parent.mkdir()
    original = '{"hooks":{"Stop":[{"hooks":[{"command":"thinspec hook --agent codex"}]}]}}'
    hooks.write_text(original)
    assert invoke(project, "--init")["possible_extra_hooks"] == [str(hooks)]
    assert hooks.read_text() == original


def test_claude_observer_requires_claude_session(project, monkeypatch):
    invoke(project, "--init", client="claude")
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)
    monkeypatch.setenv("CODEX_THREAD_ID", "wrong-host")
    result = invoke(project, "--watch", client="claude", success=False)
    assert "actual current session ID" in result["error"]
    assert result["local_ok"] and not result["observed_hooks"]
    assert result["live_mcp"] == "unverified"
