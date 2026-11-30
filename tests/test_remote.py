"""Agents no hook sees: edits counted from the working tree."""
import subprocess

from thinspec.cli import main
from thinspec.remote import sync


def run(repo, *argv):
    return main(["--root", str(repo.root)] + list(argv))


def git(root, *args):
    subprocess.run(["git", *args], cwd=str(root), check=True, capture_output=True)


def git_repo(repo):
    git(repo.root, "init", "-q")
    git(repo.root, "config", "user.email", "t@example.com")
    git(repo.root, "config", "user.name", "t")
    (repo.root / "app.py").write_text("a = 1\nb = 2\n")
    git(repo.root, "add", "-A")
    git(repo.root, "commit", "-qm", "start")


def started(repo, session="cloud-1"):
    tid = repo.plan_task("instrument", "Hook the step", "the step is hooked", budget={"trials": 3, "lines": 50})
    repo.actor, repo.actor_agent = session, "claude-cloud"
    repo.start_task(tid)
    return repo.task(tid)


def test_sync_takes_a_snapshot_first_then_counts_what_changed_on_the_sessions_task(repo):
    git_repo(repo)
    task = started(repo)
    first = sync(repo)
    assert first["baseline"] and first["git"]
    (repo.root / "app.py").write_text("a = 1\nb = 3\nc = 4\n")      # one line changed, one added
    (repo.root / "new.py").write_text("x = 1\n")
    res = sync(repo)
    assert not res["baseline"] and res["task"] == task.id
    assert dict(res["code"]) == {"app.py": 3, "new.py": 1}
    t = repo.task(task.id)
    assert t.actual()["patches"] == 2 and t.lines == 4
    assert sync(repo)["code"] == []                                   # nothing new since


def test_sync_leaves_the_real_git_index_alone_and_records_spec_edits_apart(repo):
    git_repo(repo)
    started(repo)
    sync(repo)
    (repo.root / "abstraction" / "instrument.md").write_text("changed by hand\n")
    (repo.root / "app.py").write_text("a = 9\nb = 2\n")
    res = sync(repo)
    assert [rel for rel, _ in res["abstraction"]] == ["abstraction/instrument.md"]
    assert [rel for rel, _ in res["code"]] == ["app.py"]
    status = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=str(repo.root),
                            capture_output=True, text=True).stdout
    assert status.strip() == ""                                       # nothing staged in the real index
    kinds = [e["ev"] for e in repo.ledger.events()]
    assert "abstraction_edited" in kinds


def test_sync_without_git_sizes_changes_by_line_count(repo):
    started(repo)
    (repo.root / "a.txt").write_text("1\n2\n")
    assert sync(repo)["baseline"] and not sync(repo)["code"]
    (repo.root / "a.txt").write_text("1\n2\n3\n4\n")
    res = sync(repo)
    assert res["git"] is False and dict(res["code"]) == {"a.txt": 2}


def test_sync_from_the_cli_with_session_flags_names_the_session(repo, capsys):
    git_repo(repo)
    task = repo.task(repo.plan_task("instrument", "Hook the step", "the step is hooked", budget={"trials": 3}))
    assert run(repo, "--session", "cloud-7", "--agent", "claude-cloud", "task", "start", task.id) == 0
    assert run(repo, "--session", "cloud-7", "sync") == 0
    (repo.root / "app.py").write_text("changed\n")
    capsys.readouterr()
    assert run(repo, "--session", "cloud-7", "sync") == 0
    out = capsys.readouterr().out
    assert "Recorded 1 edited file" in out and task.id in out
    sess = repo.state().sessions["cloud-7"]
    assert sess.agent == "claude-cloud" and sess.task == task.id
