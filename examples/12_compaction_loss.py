import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Measure what a threshold compactor throws away."""
from barehand.history.compaction import compact
from barehand.history.turns import turn_tokens
from barehand.core.types import Turn, ToolResult


def main():
    turns = []
    for i in range(1, 13):
        turn = Turn(index=i, text="step %d: read the log" % i)
        turn.results = [ToolResult(stdout="ERROR billing detail line %d\n" % i * 20)]
        turns.append(turn)
    before = sum(turn_tokens(t) for t in turns)
    compacted, stats = compact(turns, keep_last=2, summary_chars=200)
    after = sum(turn_tokens(t) for t in compacted)
    print("tokens before=%d after=%d" % (before, after))
    print("stats: %s" % stats)
    print("information retained: %.1f%%" % (stats["retained"] * 100))
    print("\nnote: the surviving summary is one line per turn - the exact error")
    print("text (which the model may still need) is gone and unrecoverable.")


if __name__ == "__main__":
    main()
