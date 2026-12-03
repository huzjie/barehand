import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""A hand-written plan: the cheapest way to make a run reproducible."""
import json
import os
import shutil
import tempfile

from barehand.agent.session import Session
from barehand.config.loader import load_config
from barehand.providers.scripted import ScriptedProvider


PLAN = [
    {"command": "ls samples", "timeout": 5},
    {"command": "wc -l samples/incident.log", "timeout": 5},
    {"command": "grep -c ERROR samples/incident.log", "timeout": 5},
]


def main():
    workspace = tempfile.mkdtemp(prefix="barehand-ex06-")
    try:
        source = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "samples")
        for name in os.listdir(source):
            src = os.path.join(source, name)
            dst = os.path.join(workspace, name)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy(src, dst)
        config = load_config()
        session = Session(task="inspect the incident sample", config=config, workspace=workspace,
                          provider=ScriptedProvider(PLAN), show_meter=True,
                          run_dir=os.path.join(workspace, ".barehand", "runs"))
        result = session.run(task_spec={"goal": "inspect the incident sample", "steps": [],
                                       "evidence": "line and error counts"})
        print("\nstop=%s turns=%d cost=$%.6f digest=%s" % (
            result.stop, len(result.turns), result.cost, result.digest))
        plan_path = os.path.join(workspace, "plan.json")
        with open(plan_path, "w", encoding="utf-8") as handle:
            json.dump({"plan": PLAN}, handle, indent=2)
        print("plan written to %s" % plan_path)
    finally:
        shutil.rmtree(workspace, ignore_errors=True)


if __name__ == "__main__":
    main()
