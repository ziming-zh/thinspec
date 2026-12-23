"""Run the web viewer's health and task-bar helpers against ledger snapshots."""
import json
import shutil
import subprocess

import pytest

from thinspec.viewer import TEMPLATE, build_data


@pytest.mark.skipif(not shutil.which("node"), reason="Viewer JavaScript requires Node.js")
def test_progress_survives_rewording_but_new_children_need_their_own_work(repo, clock):
    # Only the data helpers are needed, so no browser or DOM dependency.
    html = TEMPLATE.read_text(encoding="utf-8")
    helpers = html[html.index("const HEALTH ="):html.index("const overEstimate =")]

    def progress(level=None):
        script = helpers + """
        const DATA = JSON.parse(require('fs').readFileSync(0, 'utf8'));
        const n = nodeById('instrument');
        const label = node => HEALTH[hlevel(node)];
        console.log(JSON.stringify([label(n), currentTasks(n).map(t => t.id),
                                    kidsOf(n.id).map(label)]));
        """
        data = build_data(repo)
        if level:
            next(n for n in data["nodes"] if n["id"] == "instrument")["health"]["level"] = level
        return json.loads(subprocess.check_output(
            ["node", "-e", script], input=json.dumps(data), text=True,
        ))

    task = repo.start_task(parent="instrument", title="Build", check="works", budget={"trials": 2})
    repo.done_task(task.id, "works")
    assert progress() == ["On budget", [task.id], []]

    # A finished task must not override the health reported by the server.
    assert progress("watch") == ["Watch", [task.id], []]
    assert progress("step_back") == ["Step back", [task.id], []]

    clock.step(10)
    repo.revise("instrument", "Clarify the goal")
    assert progress() == ["On budget", [task.id], []]

    repo.add_node("child", "Child", "instrument", kind="component")
    assert progress() == ["On budget", [task.id], ["No work yet"]]

    clock.step(10)
    repo.revise("instrument", "Change the decision", decision=True)
    assert progress() == ["No work yet", [], ["No work yet"]]
    assert repo.task(task.id).status == "done"
