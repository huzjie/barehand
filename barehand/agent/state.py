"""Mutable run state, kept separate from the session object."""
from dataclasses import dataclass, field
from typing import Any, Dict, List

from ..core.types import MeterReading, Stop, Turn


@dataclass
class RunState:
    run_id: str = ""
    task: str = ""
    turns: List[Turn] = field(default_factory=list)
    readings: List[MeterReading] = field(default_factory=list)
    stop: str = ""
    started: float = 0.0
    cost: float = 0.0
    context_tokens: int = 0
    blocked: str = ""
    done_evidence: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)

    @property
    def turn_count(self):
        return len(self.turns)

    def last_command(self):
        if not self.turns:
            return None
        calls = self.turns[-1].calls
        return calls[0].command if calls else None

    def is_stalled(self, repeats=3):
        commands = [t.calls[0].command for t in self.turns[-repeats:] if t.calls]
        return len(commands) == repeats and len(set(commands)) == 1

    def finish(self, reason):
        if not self.stop:
            self.stop = reason or Stop.DONE
        return self.stop
