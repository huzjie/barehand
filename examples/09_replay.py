import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Record a trajectory, replay it, prove the digest matches."""
import os

from barehand.agent.session import Session
from barehand.config.loader import load_config
from barehand.eval import tasks as task_mod
from barehand.harness.variants import build_policy
from barehand.replay.diff import compare_runs
from barehand.replay.player import replay_script


def main():
    task = task_mod.by_name("patch")
    config = load_config()
    config["run"]["seed"] = 3
    config["meter"]["show"] = False
    workspace = os.path.join("runs", "example-09", "ws")
    if not os.path.isdir(workspace):
        os.makedirs(workspace)
    from barehand.eval import fixtures
    fixtures.create("patch", workspace)

    session = Session(task=task["goal"], config=config, workspace=workspace,
                      variant=build_policy("minimal"), run_dir=os.path.join(workspace, ".bhruns"),
                      show_meter=False)
    first = session.run(task_spec=task_mod.spec(task))
    plan = [{"command": c.command, "timeout": c.timeout} for t in first.turns for c in t.calls]
    print("recorded %d commands, digest=%s" % (len(plan), first.digest))

    for name in os.listdir(workspace):
        path = os.path.join(workspace, name)
        if os.path.isfile(path) and name != "plan.json":
            os.remove(path)
    fixtures.create("patch", workspace)

    second = replay_script(plan, task=task["goal"], config=config, workspace=workspace,
                           variant=build_policy("minimal"))
    diff = compare_runs(first, second)
    print("replayed digest=%s same=%s" % (second.digest, diff["same_digest"]))
    print("turn delta=%d cost delta=$%.6f" % (diff["turn_delta"], diff["cost_delta"]))


if __name__ == "__main__":
    main()
