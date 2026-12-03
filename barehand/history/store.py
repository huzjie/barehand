"""On-disk history layout.

    <run_dir>/turns.jsonl        append-only, one JSON per turn
    <run_dir>/memory.md          durable notes the model maintains
    <run_dir>/notes/             arbitrary scratch notes
    <run_dir>/ops.jsonl          every history edit the model performs
    <run_dir>/index.json         counters and digests
"""
import os

from ..core import jsonx
from ..core.clock import now
from ..core.errors import HistoryError
from ..core.paths import ensure_dir
from ..core.types import Turn


class HistoryStore(object):
    def __init__(self, root, editable=True):
        self.root = os.path.abspath(root)
        self.editable = editable
        ensure_dir(self.root)
        ensure_dir(os.path.join(self.root, "notes"))

    # -- paths
    @property
    def turns_path(self):
        return os.path.join(self.root, "turns.jsonl")

    @property
    def memory_path(self):
        return os.path.join(self.root, "memory.md")

    @property
    def ops_path(self):
        return os.path.join(self.root, "ops.jsonl")

    @property
    def index_path(self):
        return os.path.join(self.root, "index.json")

    # -- turns
    def append(self, turn):
        jsonx.append_line(self.turns_path, turn.to_dict())
        self._bump(len(getattr(turn, "results", []) or []))
        return turn

    def turns(self):
        rows = jsonx.read_lines(self.turns_path)
        return [Turn.from_dict(row) for row in rows]

    def count(self):
        return len(self.turns())

    # -- memory
    def read_memory(self):
        if not os.path.exists(self.memory_path):
            return ""
        with open(self.memory_path, "r", encoding="utf-8") as handle:
            return handle.read()

    def write_memory(self, text):
        if not self.editable:
            raise HistoryError("history is read-only in this harness variant")
        with open(self.memory_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text or "")
        self.log_op("write_memory", {"chars": len(text or "")})
        return text

    def append_memory(self, text):
        current = self.read_memory()
        joiner = "" if current.endswith("\n") or not current else "\n"
        return self.write_memory(current + joiner + (text or "") + "\n")

    # -- notes
    def note(self, name, text):
        if not self.editable:
            raise HistoryError("history is read-only in this harness variant")
        safe = "".join(ch for ch in name if ch.isalnum() or ch in "._-") or "note"
        path = os.path.join(self.root, "notes", safe + ".md")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text or "")
        self.log_op("note", {"name": safe, "chars": len(text or "")})
        return path

    def notes(self):
        folder = os.path.join(self.root, "notes")
        if not os.path.isdir(folder):
            return []
        return sorted(os.listdir(folder))

    # -- bookkeeping
    def log_op(self, op, detail=None):
        jsonx.append_line(self.ops_path, {"ts": round(now(), 3), "op": op, "detail": detail or {}})

    def ops(self):
        return jsonx.read_lines(self.ops_path)

    def replace_last(self, turn):
        turns = self.turns()
        if turns:
            turns[-1] = turn
        self._write_turns(turns)
        return turn

    def _write_turns(self, turns):
        tmp = self.turns_path + ".tmp"
        with open(self.turns_path, "w", encoding="utf-8") as handle:
            for item in turns:
                handle.write(jsonx.dumps(item.to_dict()))
                handle.write(chr(10))
        return self.turns_path

    def _bump(self, results):
        index = jsonx.read(self.index_path, {"turns": 0, "results": 0, "updated": 0}) or {}
        index["turns"] = int(index.get("turns", 0)) + 1
        index["results"] = int(index.get("results", 0)) + int(results)
        index["updated"] = round(now(), 3)
        jsonx.write(self.index_path, index)

    def stats(self):
        index = jsonx.read(self.index_path, {}) or {}
        return {
            "turns": int(index.get("turns", 0)),
            "results": int(index.get("results", 0)),
            "memory_chars": len(self.read_memory()),
            "notes": len(self.notes()),
            "ops": len(self.ops()),
            "path": self.root,
        }
