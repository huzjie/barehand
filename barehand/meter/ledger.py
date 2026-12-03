"""A durable ledger of runs, so cost claims are auditable."""
import os

from ..core import jsonx
from ..core.clock import now


class Ledger(object):
    def __init__(self, path):
        self.path = path
        if path:
            parent = os.path.dirname(os.path.abspath(path))
            if parent and not os.path.isdir(parent):
                os.makedirs(parent)

    def add(self, result):
        row = {
            "ts": round(now(), 3),
            "run_id": result.run_id,
            "task": result.task,
            "variant": result.variant,
            "stop": result.stop,
            "turns": len(result.turns),
            "cost": round(result.cost, 8),
            "elapsed": round(result.elapsed, 3),
            "score": result.score,
            "context_tokens": result.context_tokens,
            "digest": result.digest,
        }
        if self.path:
            jsonx.append_line(self.path, row)
        return row

    def rows(self):
        return jsonx.read_lines(self.path) if self.path else []

    def by_variant(self):
        out = {}
        for row in self.rows():
            bucket = out.setdefault(row["variant"], {"runs": 0, "cost": 0.0, "turns": 0, "score": 0.0})
            bucket["runs"] += 1
            bucket["cost"] += row.get("cost", 0.0)
            bucket["turns"] += row.get("turns", 0)
            bucket["score"] += row.get("score", 0.0) or 0.0
        for bucket in out.values():
            n = max(1, bucket["runs"])
            bucket["mean_cost"] = round(bucket["cost"] / n, 6)
            bucket["mean_turns"] = round(bucket["turns"] / float(n), 2)
            bucket["mean_score"] = round(bucket["score"] / n, 4)
        return out
