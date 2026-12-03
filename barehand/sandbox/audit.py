"""Append-only audit log.  Every allow and every refusal, with a reason."""
import os

from ..core import jsonx
from ..core.clock import now


class AuditLog(object):
    def __init__(self, path=None, run_id="", echo=False):
        self.path = path
        self.run_id = run_id
        self.echo = echo
        self.rows = []
        if path:
            parent = os.path.dirname(os.path.abspath(path))
            if parent and not os.path.isdir(parent):
                os.makedirs(parent)

    def record(self, kind="tool", command="", decision="allow", reason="", run_id=None):
        row = {
            "ts": round(now(), 3),
            "run_id": run_id or self.run_id,
            "kind": kind,
            "decision": decision,
            "reason": reason,
            "command": command,
        }
        self.rows.append(row)
        if self.path:
            jsonx.append_line(self.path, row)
        if self.echo:
            print("[audit] %s %s %s" % (decision, kind, (command or "")[:80]))
        return row

    def counts(self):
        out = {}
        for row in self.rows:
            key = (row["kind"], row["decision"])
            out[key] = out.get(key, 0) + 1
        return {"%s/%s" % k: v for k, v in sorted(out.items())}

    def blocked(self):
        return [r for r in self.rows if r["decision"] == "blocked"]
