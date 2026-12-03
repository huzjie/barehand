import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Why the timeout has to be per-command.

A 3 second command under a harness-wide 2 second cap dies; the same command
with a model-chosen 8 second timeout survives.  Nothing about the model
changed - only who set the number.
"""
import time

from barehand.tools.shell import ShellTool
from barehand.tools.base import ToolContext
from barehand.core.types import ToolCall
from barehand.sandbox.policy import from_config


def main():
    policy = from_config({"sandbox": {"deny_network": True, "allow_write": ["."]},
                          "run": {"workspace": "."}})
    ctx = ToolContext(workspace=".", policy=policy, env=dict(os.environ),
                      max_output=2000, default_timeout=2, max_timeout=30)
    tool = ShellTool()
    started = time.time()
    fixed = tool.run(ToolCall(command="sleep 3; echo survived", timeout=2), ctx)
    model = tool.run(ToolCall(command="sleep 3; echo survived", timeout=8), ctx)
    print("fixed 2s : ok=%s timed_out=%s elapsed=%.2fs" % (fixed.ok, fixed.timed_out, fixed.elapsed))
    print("model 8s : ok=%s timed_out=%s elapsed=%.2fs" % (model.ok, model.timed_out, model.elapsed))
    print("\nretries a fixed cap forces: %d" % (1 if fixed.timed_out else 0))
    print("total wall clock: %.2fs" % (time.time() - started))


if __name__ == "__main__":
    main()
