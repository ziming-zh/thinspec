"""Run the web viewer's actual stage calculation against ledger snapshots."""
import json
import shutil
import subprocess

import pytest

from thinspec.viewer import TEMPLATE, build_data


@pytest.mark.skipif(not shutil.which("node"), reason="Viewer JavaScript requires Node.js")
def test_progress_survives_rewording_but_new_children_need_their_own_work(repo, clock):
    # Only the data helpers are needed, so no browser or DOM dependency.
    html = TEMPLATE.read_text(encoding="utf-8")
    helpers = html[html.index("const nodeById ="):html.index("const STAGE_NAME =")]

    def progress():
        script = helpers + """
        const DATA = JSON.parse(require('fs').readFileSync(0, 'utf8'));
        const n = nodeById('instrument');
        console.log(JSON.stringify([stageOf(n), currentTasks(n).map(t => t.id),
                                    kidsOf(n.id).map(stageOf)]));
        """
        return json.loads(subprocess.check_output(
            ["node", "-e", script], input=json.dumps(build_data(repo)), text=True,
        ))

    task = repo.start_task(parent="instrument", title="Build", check="works", budget={"trials": 2})
    repo.done_task(task.id, "works")
    assert progress() == ["complete", [task.id], []]

    clock.step(10)
    repo.revise("instrument", "Clarify the goal")
    assert progress() == ["complete", [task.id], []]

    repo.add_node("child", "Child", "instrument", kind="component")
    assert progress() == ["doing", [task.id], ["untouched"]]

    clock.step(10)
    repo.revise("instrument", "Change the decision", decision=True)
    assert progress() == ["untouched", [], ["untouched"]]
    assert repo.task(task.id).status == "done"
