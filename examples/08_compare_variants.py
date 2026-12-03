import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""The A/B in one screen: minimal vs the preset caricature."""
from barehand.eval.compare import compare
from barehand.eval.report import render


def main():
    rows = compare(["minimal", "preset"], ["triage", "patch"], seeds=(1, 2, 3))
    print(render(rows, title="minimal vs preset (paired seeds)"))
    for row in rows:
        print("%-8s %-8s seed=%d score=%.2f turns=%d cost=$%.6f tokens=%d" % (
            row["variant"], row["task"], row["seed"], row["score"], row["turns"],
            row["cost"], row["tokens"]))


if __name__ == "__main__":
    main()
