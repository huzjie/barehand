"""Collecting sink used by eval runs (no files, just memory)."""
from ..core.clock import now


class MemorySink(object):
    def __init__(self):
        self.rows = []

    def emit(self, kind, **fields):
        row = {"ts": round(now(), 3), "kind": kind}
        row.update(fields)
        self.rows.append(row)
        return row

    def of(self, kind):
        return [r for r in self.rows if r["kind"] == kind]

    def clear(self):
        self.rows = []
