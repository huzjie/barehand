"""History editing operations exposed to the model.

The point is reversibility.  Threshold compaction destroys information at a
fixed moment chosen by the harness; editing lets the model keep what it needs
and drop what it has already turned into a decision.
"""
import re

from ..core.errors import HistoryError
from .turns import compact_line, render_turn


class HistoryEditor(object):
    def __init__(self, store):
        self.store = store

    def _guard(self):
        if not self.store.editable:
            raise HistoryError("this harness variant compacts instead of letting you edit")

    def view(self, limit=5, offset=0):
        turns = self.store.turns()
        window = turns[max(0, len(turns) - limit - offset): len(turns) - offset or None]
        return "\n\n".join(render_turn(t) for t in window)

    def outline(self):
        return "\n".join(compact_line(t) for t in self.store.turns())

    def grep(self, pattern, context_lines=6):
        regex = re.compile(pattern, re.I)
        hits = []
        for turn in self.store.turns():
            body = render_turn(turn, result_limit=4000)
            lines = body.splitlines()
            for index, line in enumerate(lines):
                if regex.search(line):
                    start = max(0, index - context_lines // 2)
                    chunk = "\n".join(lines[start:start + context_lines])
                    hits.append({"turn": turn.index, "line": index, "chunk": chunk})
                    break
        self.store.log_op("grep", {"pattern": pattern, "hits": len(hits)})
        return hits

    def drop(self, indices):
        self._guard()
        turns = self.store.turns()
        keep = [t for t in turns if t.index not in set(indices)]
        self._rewrite(keep)
        self.store.log_op("drop", {"indices": list(indices), "kept": len(keep)})
        return len(turns) - len(keep)

    def rewrite(self, index, text):
        self._guard()
        turns = self.store.turns()
        changed = 0
        for turn in turns:
            if turn.index == index:
                turn.text = text
                for result in turn.results:
                    result.stdout = text
                    result.stderr = ""
                changed += 1
        self._rewrite(turns)
        self.store.log_op("rewrite", {"index": index, "chars": len(text)})
        return changed

    def pin(self, index):
        return self.store.append_memory("- pinned turn %d" % index)

    def forget(self, pattern):
        self._guard()
        regex = re.compile(pattern, re.I)
        turns = self.store.turns()
        keep = [t for t in turns if not regex.search(render_turn(t, 400))]
        self._rewrite(keep)
        self.store.log_op("forget", {"pattern": pattern, "dropped": len(turns) - len(keep)})
        return len(turns) - len(keep)

    def note(self, text):
        self._guard()
        return self.store.append_memory(text)

    def _rewrite(self, turns):
        import os
        from ..core import jsonx
        path = self.store.turns_path
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
            for turn in turns:
                handle.write(jsonx.dumps(turn.to_dict()) + "\n")
        os.replace(tmp, path)
        self.store.log_op("rewrite_file", {"turns": len(turns)})

    def stats(self):
        ops = self.store.ops()
        return {
            "ops": len(ops),
            "drops": len([o for o in ops if o.get("op") == "drop"]),
            "greps": len([o for o in ops if o.get("op") == "grep"]),
            "notes": len([o for o in ops if o.get("op") == "note"]),
        }
