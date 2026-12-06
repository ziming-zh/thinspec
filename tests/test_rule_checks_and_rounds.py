"""Tests for executable checks on invariants/bans and time-bound Round containers."""
from __future__ import annotations

import json
import sys

import pytest

from thinspec import ThinSpecError, hooks, store
from thinspec.cli import main as cli_main
from thinspec.config import DEFAULTS
from thinspec.mcp_server import handle_message
from thinspec.viewer import build_data


def _cli(repo, *argv):
    return cli_main(["--root", str(repo.root), *argv])


# ---- Feature 1: Executable checks on Invariants and Bans ---------------

def test_parse_node_extracts_invariant_and_ban_checks_and_keeps_prose():
    text = """---
id: core
title: Core
kind: core
version: 1
---

Core insight.

## Invariants

- Live hot-swap covers all 5 tiers. [check: pytest -q tests/test_hotswap.py]
- Onboarding stays <= 50 LOC. [check: `pytest -q tests/test_onboarding.py`]
- Plain prose invariant stays untouched.

## Bans

- Never fork the user's training loop. [check: python3 -c "assert True"]
- Never copy third-party prose.
"""
    n = store.parse_node(text)
    assert n.invariants == [
        "Live hot-swap covers all 5 tiers.",
        "Onboarding stays <= 50 LOC.",
        "Plain prose invariant stays untouched.",
    ]
    assert n.invariant_checks == [
        ("Live hot-swap covers all 5 tiers.", "pytest -q tests/test_hotswap.py"),
        ("Onboarding stays <= 50 LOC.", "pytest -q tests/test_onboarding.py"),
    ]
    assert n.bans == [
        "Never fork the user's training loop.",
        "Never copy third-party prose.",
    ]
    assert n.ban_checks == [
        ("Never fork the user's training loop.", 'python3 -c "assert True"'),
    ]


def test_ancestor_invariant_and_ban_checks_bind_leaf_tasks_and_survive_edits(repo):
    core = repo.node("core")
    inv_cmd = "%s -c 'print(1)'" % sys.executable
    ban_cmd = "%s -c 'print(2)'" % sys.executable
    core.path.write_text(
        "---\nid: core\ntitle: Core\nkind: core\nversion: 1\n---\n\nCore.\n\n"
        "## Invariants\n\n- Always preserve hooks. [check: %s]\n\n"
        "## Bans\n\n- Never fork loop. [check: `%s`]\n" % (inv_cmd, ban_cmd),
        encoding="utf-8",
    )
    repo.add_node("leaf", "Leaf component", "instrument", "Carries out instrument.", ["Stays fast."], kind="component")
    task = repo.start_task(parent="leaf", title="Tune kernel", check="faster", budget={"trials": 4})

    # Inherited from core down through instrument -> leaf
    kept = repo.kept_checks(task)
    assert {(k["rule_kind"], k["node"], k["cmd"]) for k in kept} == {
        ("invariant", "core", inv_cmd),
        ("ban", "core", ban_cmd),
    }
    # Exact match required (cannot spoof via echo)
    assert repo.kept_check_matching(task, "echo " + inv_cmd) is None
    assert repo.kept_check_matching(task, inv_cmd) == inv_cmd
    assert repo.kept_check_matching(task, ban_cmd) == ban_cmd

    # Cannot close before both pass, and cannot drop either
    with pytest.raises(ThinSpecError, match="invariant of 'core'"):
        repo.done_task(task.id, "done")
    with pytest.raises(ThinSpecError, match="cannot be dropped"):
        repo.done_task(task.id, "done", dropped={inv_cmd: "skip it"})
    with pytest.raises(ThinSpecError, match="cannot be dropped"):
        repo.done_task(task.id, "done", dropped={ban_cmd: "skip it"})

    # Pass both via thinspec run
    assert repo.run_check(task.id, inv_cmd).returncode == 0
    assert repo.run_check(task.id, ban_cmd).returncode == 0
    assert repo.owed_checks(repo.task(task.id)) == []

    # Editing code invalidates earlier rule check runs (must re-pass on latest edit)
    repo.record_patch(task.id, "sess1", "src/kernel.py", 3)
    with pytest.raises(ThinSpecError, match="cannot close yet"):
        repo.done_task(task.id, "edited after checks")

    assert repo.run_check(task.id, inv_cmd).returncode == 0
    assert repo.run_check(task.id, ban_cmd).returncode == 0
    done = repo.done_task(task.id, "All ancestor rules passed on latest edit.")
    assert done.status == "done"


def test_ban_cli_and_check_rules_flag(repo, capsys):
    ok_cmd = "%s -c 'import sys; sys.exit(0)'" % sys.executable
    fail_cmd = "%s -c 'import sys; sys.exit(1)'" % sys.executable

    assert _cli(repo, "ban", "instrument", "No fork", "--reason", "drifts", "--check", ok_cmd) == 0
    capsys.readouterr()
    assert _cli(repo, "check", "--rules") == 0
    out = capsys.readouterr().out
    assert "[PASS]" in out and "ban on 'instrument'" in out

    # Add a failing ban check and confirm exit code 1
    assert _cli(repo, "ban", "instrument", "No cheat", "--check", fail_cmd) == 0
    capsys.readouterr()
    assert _cli(repo, "check", "--rules", "--node", "instrument") == 1
    out = capsys.readouterr().out
    assert "[FAIL]" in out and "No cheat" in out


def test_hooks_record_rule_checks_on_bash_post_tool(repo):
    cmd = "%s -c 'print(42)'" % sys.executable
    repo.add_ban("instrument", "Never skip hook", reason="breaks judge", check_cmd=cmd)
    task = repo.start_task(parent="instrument", title="Optimize", check="fast", budget={"trials": 3})
    sid = "sess-rule"
    # Pre + Post Bash running the exact ban check command
    pre = hooks.handle({
        "hook_event_name": "PreToolUse", "session_id": sid, "cwd": str(repo.root),
        "tool_name": "Bash", "tool_use_id": "u1", "tool_input": {"command": cmd},
    })
    assert pre is None
    hooks.handle({
        "hook_event_name": "PostToolUse", "session_id": sid, "cwd": str(repo.root),
        "tool_name": "Bash", "tool_use_id": "u1", "tool_input": {"command": cmd},
        "tool_response": {"exit_code": 0},
    })
    assert repo.owed_checks(repo.task(task.id)) == []
    assert repo.done_task(task.id, "passed via hook").status == "done"


# ---- Feature 2: Time-bound Rounds & max_nodes guardrail ----------------

def test_round_lifecycle_links_tasks_without_touching_abstraction_dir(repo):
    before_files = sorted(p.name for p in store.node_files(repo.abs_dir))
    repo.add_node("comm", "Overlap comm", "core", "Overlap comm with compute.", ["Zero silent divergence."])
    after_arch_files = sorted(p.name for p in store.node_files(repo.abs_dir))

    # Unknown focus node is rejected
    with pytest.raises(ThinSpecError, match="does not exist"):
        repo.start_round("opt2", title="Opt 2", goal="5-tier hot-swap", nodes=["ghost"])

    rnd = repo.start_round("opt2", title="Optimization 2", goal="Stage 1 >= 50% speedup", nodes=["instrument", "comm"])
    assert (rnd.id, rnd.status, rnd.nodes) == ("opt2", "active", ["instrument", "comm"])
    # Zero files added to abstraction/
    assert sorted(p.name for p in store.node_files(repo.abs_dir)) == after_arch_files
    assert len(before_files) + 1 == len(after_arch_files)

    # Cannot start a second concurrent active round
    with pytest.raises(ThinSpecError, match="already active"):
        repo.start_round("opt3", title="Opt 3", goal="more", nodes=["comm"])

    # Tasks under real architecture nodes auto-attach to opt2; explicit 'none' stays detached
    t1 = repo.start_task(parent="instrument", title="Expand adapter", check="5 tiers live", budget={"trials": 4})
    t2 = repo.start_task(parent="comm", title="Overlap hooks", check="overlap works", budget={"trials": 4})
    t3 = repo.plan_task("comm", "Side cleanup", "clean", round_id="none")
    assert t1.round == "opt2"
    assert t2.round == "opt2"
    assert repo.task(t3).round is None

    # Overview and tree_text surface the active round banner
    assert "Active round: opt2" in repo.overview_text()
    assert "Active round: opt2" in repo.tree_text()
    assert "round: opt2" in repo.task_text(t1)

    # Cannot close while open tasks remain (unless abandon=True)
    with pytest.raises(ThinSpecError, match="still has open tasks"):
        repo.close_round("opt2", result="premature")

    repo.done_task(t1.id, "5 tiers live")
    repo.done_task(t2.id, "overlap verified")

    with pytest.raises(ThinSpecError, match="measured result"):
        repo.close_round("opt2", result="")

    closed = repo.close_round("opt2", result="Stage 1 68% share, 1.72x PASS")
    assert (closed.status, closed.result) == ("done", "Stage 1 68% share, 1.72x PASS")

    # Renaming a node updates historical round references too
    repo.rename_node("comm", "comm-overlap")
    assert repo.round("opt2").nodes == ["instrument", "comm-overlap"]

    # Viewer build_data exposes rounds and rule checks cleanly
    data = build_data(repo)
    assert len(data["rounds"]) == 1
    assert data["rounds"][0]["id"] == "opt2"
    assert data["rounds"][0]["done"] == 2
    assert data["rounds"][0]["total"] == 2
    assert any("Round 'opt2' closed" in e["text"] for e in data["timeline"])


def test_round_cli_and_mcp_tools(repo, capsys):
    assert _cli(repo, "round", "start", "--title", "Round One", "--goal", "2x faster", "--node", "instrument") == 0
    assert "Started round R1" in capsys.readouterr().out
    assert _cli(repo, "round", "list") == 0
    assert "R1" in capsys.readouterr().out
    assert _cli(repo, "show", "R1") == 0
    assert "goal:  2x faster" in capsys.readouterr().out

    # Close via MCP tool (abandon=True works even with no result)
    resp = handle_message(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": "round_close", "arguments": {"abandon": True, "result": "pivoting"}}},
        lambda: repo,
    )
    assert resp["result"]["isError"] is False
    assert "abandoned" in resp["result"]["content"][0]["text"]

    # Start + list via MCP
    resp2 = handle_message(
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "round_start", "arguments": {"id": "opt2", "title": "Opt 2", "goal": "live 5-tier", "nodes": ["instrument"]}}},
        lambda: repo,
    )
    assert resp2["result"]["isError"] is False
    assert "Started round opt2" in resp2["result"]["content"][0]["text"]

    resp3 = handle_message(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "round_list", "arguments": {}}},
        lambda: repo,
    )
    assert resp3["result"]["isError"] is False
    text = resp3["result"]["content"][0]["text"]
    assert "R1" in text and "opt2" in text


def test_max_nodes_guardrail_warns_only_when_configured(repo):
    # Default max_nodes is None -> no total-node warning
    assert not any("track time-bound pushes" in p for p in store.problems(repo.abs_dir, DEFAULTS))

    # When max_nodes is set to 2, adding a 3rd node triggers the warning pointing to `thinspec round start`
    repo.add_node("extra", "Extra", "core", "Another design.", ["Rule."])
    cfg = dict(DEFAULTS, max_nodes=2)
    probs = store.problems(repo.abs_dir, cfg)
    assert any("Abstraction has 3 nodes; the cap is 2" in p and "thinspec round start" in p for p in probs)


def test_round_snapshots_before_and_after_versions_and_computes_tree_diff(repo, capsys):
    repo.add_node("old-temp", "Temp node", "core", "Will be retired.", ["Rule."])
    rnd = repo.start_round("opt2", title="Opt 2", goal="upgrade instrument", nodes=["instrument"])
    assert rnd.before_versions == {"core": 1, "instrument": 1, "old-temp": 1}

    # Revise instrument (v1 -> v2), add a new node, retire old-temp
    repo.revise("instrument", "expand hot-swap tiers", decision=True)
    repo.add_node("parallel", "Parallel screen", "core", "Use all 8 GPUs.", ["Use idle GPUs."])
    repo.retire_node("old-temp", "replaced by round")

    # Live diff while active
    live_diff = repo.round_diff("opt2")
    assert live_diff == [
        {"node": "instrument", "change": "revised", "from": 1, "to": 2},
        {"node": "old-temp", "change": "retired", "from": 1, "to": None},
        {"node": "parallel", "change": "added", "from": None, "to": 1},
    ]
    assert _cli(repo, "round", "diff", "opt2") == 0
    out = capsys.readouterr().out
    assert "instrument  v1 -> v2" in out and "old-temp  retired (was v1)" in out and "parallel  added (v1)" in out

    # Close round freezes after_versions snapshot so later changes do not mutate opt2's historical diff
    closed = repo.close_round("opt2", result="All upgraded")
    assert closed.after_versions == {"core": 1, "instrument": 2, "parallel": 1}
    repo.revise("instrument", "opt3 tweak", decision=True)
    assert repo.node("instrument").version == 3
    assert repo.round_diff("opt2") == live_diff  # opt2 stays frozen at v1 -> v2!

    # MCP round_diff works cleanly
    resp = handle_message(
        {"jsonrpc": "2.0", "id": 9, "method": "tools/call",
         "params": {"name": "round_diff", "arguments": {"id": "opt2"}}},
        lambda: repo,
    )
    assert resp["result"]["isError"] is False
    assert "instrument  v1 -> v2" in resp["result"]["content"][0]["text"]

