import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Audit both prompts: is the harness describing a machine or a mind?"""
import json

from barehand.prompt.runtime_prompt import build_runtime_prompt, prompt_stats
from barehand.prompt.presets import build_verbose_prompt
from barehand.prompt.evaluator import audit_prompt


def main():
    for label, text in (("minimal", build_runtime_prompt(".", ".barehand/history")),
                        ("verbose", build_verbose_prompt(".", ".barehand/history"))):
        stats = prompt_stats(text)
        audit = audit_prompt(text)
        print("== %s: %d words, verdict=%s, score=%d" % (
            label, stats["words"], audit["verdict"], audit["score"]))
        print(json.dumps({"findings": audit["findings"], "contracts": audit["contracts"]},
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
