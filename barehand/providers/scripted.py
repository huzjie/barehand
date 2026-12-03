"""Deterministic replay from a plan file - used by examples and tests."""
import json

from ..core.text import estimate_tokens
from ..core.types import Completion, ToolCall, Usage
from .base import Provider


class ScriptedProvider(Provider):
    name = "scripted"

    def __init__(self, plan, seed=0):
        self.plan = list(plan or [])
        self.seed = seed

    @classmethod
    def from_file(cls, path):
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return cls(data.get("plan", data))

    def complete(self, request):
        index = max(0, request.turn_index - 1)
        if index >= len(self.plan):
            text = "<<DONE>> plan exhausted"
            return Completion(text=text, usage=Usage(max(1, request.context_tokens),
                                                     estimate_tokens(text)), finished=True)
        entry = self.plan[index]
        if isinstance(entry, str):
            entry = {"command": entry}
        command = entry.get("command", "")
        timeout = entry.get("timeout")
        text = entry.get("text") or ("RUN: " + command)
        usage = Usage(prompt_tokens=max(1, request.context_tokens),
                      completion_tokens=estimate_tokens(text))
        calls = [ToolCall(command=command, timeout=timeout, note=entry.get("note", ""))] if command else []
        return Completion(text=text, tool_calls=calls, usage=usage,
                          finished=entry.get("done", False))

    def describe(self):
        return {"name": self.name, "steps": len(self.plan)}
