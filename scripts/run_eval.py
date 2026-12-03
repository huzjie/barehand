import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Run the harness comparison and write benchmarks/harness_report.md."""
import os
import sys

from barehand.eval.compare import compare, aggregate
from barehand.eval.report import render, projection
from barehand.harness.variants import names


def main(argv=None):
    argv = argv or sys.argv[1:]
    variants = argv[0].split(",") if argv else ["minimal", "preset"]
    seeds = tuple(int(s) for s in (argv[1] if len(argv) > 1 else "1,2,3").split(","))
    rows = compare(variants, None, seeds=seeds)
    report = render(rows) + "\n" + projection(rows)
    out_dir = "benchmarks"
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    path = os.path.join(out_dir, "harness_report.md")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(report)
    print(report)
    print("\nwritten to %s" % path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
