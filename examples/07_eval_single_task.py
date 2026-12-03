import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""One task, one harness, full accounting."""
from barehand.eval.runner import run_task
from barehand.eval import tasks as task_mod
from barehand.harness.variants import build_policy
from barehand.harness.penalty import compute


def main():
    task = task_mod.by_name("triage")
    policy = build_policy("minimal")
    penalty = compute(tool_count=policy["tool_count"], prompt_words=policy["prompt_words"])
    row = run_task(task, policy, seed=1, keep=False)
    print("task      %s" % row["task"])
    print("variant   %s (penalty %.2f)" % (row["variant"], penalty["total"]))
    print("score     %.2f  passed=%s" % (row["score"], row["passed"]))
    print("turns     %d   cost=$%.6f   tokens=%d" % (row["turns"], row["cost"], row["tokens"]))
    print("context   %d tokens at the last turn" % row["context_peak"])
    print("evidence  %s" % row["evidence"])
    for check in row["checks"]:
        print("  [%s] %s" % ("pass" if check["ok"] else "fail", check["name"]))


if __name__ == "__main__":
    main()
