"""Structured events, appended as JSONL."""
import os

from ..core import jsonx
from ..core.clock import now


class EventSink(object):
    def __init__(self, path=None):
        self.path = path
        self.rows = []
        if path:
            parent = os.path.dirname(os.path.abspath(path))
            if parent and not os.path.isdir(parent):
                os.makedirs(parent)

    def emit(self, kind, **fields):
        row = {"ts": round(now(), 3), "kind": kind}
        row.update(fields)
        self.rows.append(row)
        if self.path:
            jsonx.append_line(self.path, row)
        return row

    def turn(self, turn, reading, reason):
        return self.emit("turn", index=getattr(turn, "index", 0),
                         cost=round(getattr(turn, "cost", 0.0), 8),
                         ctx=getattr(reading, "context_tokens", 0),
                         reason=reason)

    def meter(self, reading):
        return self.emit("meter", **reading.to_dict())

    def tool(self, call, result):
        return self.emit("tool", command=call.command, code=result.exit_code,
                         ms=int(result.elapsed * 1000), blocked=bool(result.blocked))

    def of(self, kind):
        return [r for r in self.rows if r["kind"] == kind]
