import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from barehand.prompt.runtime_prompt import build_runtime_prompt, prompt_stats
from barehand.prompt.evaluator import audit_prompt


def main():
    text = build_runtime_prompt(".", ".barehand/history")
    stats = prompt_stats(text)
    audit = audit_prompt(text)
    print("prompt: %d words, verdict=%s, score=%d" % (stats["words"], audit["verdict"], audit["score"]))
    ok = True
    if not stats["within_budget"]:
        print("FAIL: over the %d word budget" % stats["budget"])
        ok = False
    if audit["verdict"] != "runtime":
        print("FAIL: prompt is prescriptive: %s" % "; ".join(audit["findings"]))
        ok = False
    if audit["missing"]:
        print("FAIL: missing contracts: %s" % ", ".join(audit["missing"]))
        ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
