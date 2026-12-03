"""Record every decision into a replayable plan."""
import os

from ..core import jsonx


class Recorder(object):
    def __init__(self, path=None):
        self.path = path
        self.plan = []

    def attach(self, hooks):
        hooks.on("after_call", self._on_call)
        return self

    def _on_call(self, completion=None, turn=0):
        calls = getattr(completion, "tool_calls", None) or []
        entry = {
            "turn": turn,
            "text": getattr(completion, "text", ""),
            "calls": [{"command": c.command, "timeout": c.timeout, "note": c.note} for c in calls],
        }
        self.plan.append(entry)
        return entry

    def add(self, command, timeout=None):
        self.plan.append({"turn": len(self.plan) + 1, "calls": [
            {"command": command, "timeout": timeout, "note": ""}]})

    def save(self, path=None):
        target = path or self.path
        if not target:
            return None
        parent = os.path.dirname(os.path.abspath(target))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        jsonx.write(target, {"plan": [{"command": e["calls"][0]["command"],
                                       "timeout": e["calls"][0]["timeout"]}
                                      for e in self.plan if e.get("calls")]})
        return target

    def as_plan(self):
        return [{"command": e["calls"][0]["command"], "timeout": e["calls"][0]["timeout"]}
                for e in self.plan if e.get("calls")]
