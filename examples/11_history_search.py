import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Search a long run without putting it all back in the context."""
import shutil
import tempfile

from barehand.history.store import HistoryStore
from barehand.history.search import find
from barehand.core.types import Turn, ToolResult


def main():
    root = tempfile.mkdtemp(prefix="barehand-ex11-")
    try:
        store = HistoryStore(root)
        for i in range(1, 21):
            turn = Turn(index=i, text="probe %d" % i)
            turn.results = [ToolResult(stdout="row %d value=%d" % (i, i * 7))]
            store.append(turn)
            store.replace_last(store.turns()[-1])
        hits = find(store, r"value=7\d", limit=4)
        print("hits=%d" % len(hits))
        for hit in hits:
            print("  turn %d: %s" % (hit["turn"], hit["snippet"].strip().replace("\n", " ")[:80]))
        print("\ncontext cost of one snippet: ~%d tokens" % (len(hits[0]["snippet"].split()) if hits else 0))
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
