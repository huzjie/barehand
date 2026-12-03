"""Assemble the context window the model sees on the next turn.

Order: system prompt -> memory.md -> optional hints -> recent turns -> meter.
Old observations are clipped, never summarised: clipping is deterministic and
auditable, summarisation is a lossy rewrite by a second model.
"""
from ..core.text import estimate_tokens, truncate_middle
from .turns import render_call, render_result


class ContextView(object):
    def __init__(self, store, view_turns=8, pin_last=2, observation_limit=1200):
        self.store = store
        self.view_turns = view_turns
        self.pin_last = pin_last
        self.observation_limit = observation_limit

    def build(self, system, meter_line="", hints=""):
        turns = self.store.turns()
        keep_from = max(0, len(turns) - self.view_turns)
        blocks = []
        for position, turn in enumerate(turns):
            recent = position >= keep_from
            limit = self.observation_limit if recent else max(200, self.observation_limit // 5)
            blocks.append(self._render(turn, limit))
        memory = self.store.read_memory().strip()
        body = "\n\n".join(blocks)
        parts = ["[system]\n" + system.strip()]
        if memory:
            parts.append("[memory.md]\n" + truncate_middle(memory, 4000))
        if hints:
            parts.append("[hints]\n" + hints)
        if body:
            parts.append("[transcript]\n" + body)
        if meter_line:
            parts.append(meter_line)
        text = "\n\n".join(parts)
        return text, estimate_tokens(text)

    def _render(self, turn, limit):
        lines = ["### turn %d" % turn.index]
        if turn.text:
            lines.append(turn.text.strip()[:1200])
        for call in turn.calls:
            lines.append(render_call(call))
        for result in turn.results:
            lines.append(render_result(result, limit))
        return "\n".join(lines)

    @staticmethod
    def message(text):
        return {"role": "user", "content": text}
