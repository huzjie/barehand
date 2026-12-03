import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""History as files: grep it, drop it, annotate it - reversibly."""
import shutil
import tempfile

from barehand.history.store import HistoryStore
from barehand.history.editable import HistoryEditor
from barehand.core.types import Turn, ToolCall, ToolResult


def main():
    root = tempfile.mkdtemp(prefix="barehand-ex03-")
    try:
        store = HistoryStore(root)
        for i in range(1, 6):
            turn = Turn(index=i, text="step %d" % i,
                        calls=[ToolCall(command="grep -n ERROR logs/app.log" if i == 3 else "ls")])
            turn.results = [ToolResult(stdout="line %d: ERROR billing" % (i * 10))]
            store.append(turn)
        store.replace_last(store.turns()[-1])
        editor = HistoryEditor(store)

        print("outline:")
        print(editor.outline())
        print("\ngrep 'ERROR':")
        for hit in editor.grep("ERROR"):
            print("  turn %d :: %s" % (hit["turn"], hit["chunk"].splitlines()[0][:70]))
        print("\ndrop turns 1..2 -> removed %d" % editor.drop([1, 2]))
        editor.note("- the failing component is billing")
        print("\nmemory.md:")
        print(store.read_memory())
        print("stats: %s" % store.stats())
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
