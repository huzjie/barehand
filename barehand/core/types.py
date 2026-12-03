"""Plain data carriers.  No behaviour beyond (de)serialisation."""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


class Stop:
    DONE = "done"
    MAX_TURNS = "max_turns"
    MAX_COST = "max_cost"
    MAX_WALL = "max_wall"
    STALLED = "stalled"
    BLOCKED = "blocked"
    ERROR = "error"
    ABORTED = "aborted"


@dataclass
class ToolCall:
    command: str = ""
    timeout: Optional[int] = None
    note: str = ""

    def to_dict(self):
        return {"command": self.command, "timeout": self.timeout, "note": self.note}

    @classmethod
    def from_dict(cls, d):
        return cls(command=d.get("command", ""), timeout=d.get("timeout"), note=d.get("note", ""))


@dataclass
class ToolResult:
    ok: bool = True
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0
    elapsed: float = 0.0
    timed_out: bool = False
    truncated: bool = False
    blocked: str = ""
    timeout_used: int = 0

    def to_dict(self):
        return {
            "ok": self.ok,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "exit_code": self.exit_code,
            "elapsed": round(self.elapsed, 6),
            "timed_out": self.timed_out,
            "truncated": self.truncated,
            "blocked": self.blocked,
            "timeout_used": self.timeout_used,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(**{k: d.get(k, cls.__dict__.get(k)) for k in
                      ("ok", "stdout", "stderr", "exit_code", "elapsed",
                       "timed_out", "truncated", "blocked", "timeout_used")})

    def observation(self, limit=4000):
        parts = []
        if self.blocked:
            parts.append("[blocked] " + self.blocked)
        if self.stdout:
            parts.append(self.stdout)
        if self.stderr:
            parts.append("[stderr]\n" + self.stderr)
        if self.timed_out:
            parts.append("[timeout after %ss]" % self.timeout_used)
        body = "\n".join(parts) if parts else "[no output]"
        return body[:limit]


@dataclass
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cached_tokens: int = 0

    @property
    def total(self):
        return self.prompt_tokens + self.completion_tokens

    def to_dict(self):
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "cached_tokens": self.cached_tokens,
        }


@dataclass
class Completion:
    text: str = ""
    tool_calls: List[ToolCall] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    finished: bool = False
    raw: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Budget:
    max_turns: int = 40
    max_cost: float = 2.0
    max_context: int = 200000
    max_wall: float = 900.0

    def to_dict(self):
        return {
            "max_turns": self.max_turns,
            "max_cost": self.max_cost,
            "max_context": self.max_context,
            "max_wall": self.max_wall,
        }


@dataclass
class MeterReading:
    turn: int = 0
    context_tokens: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    turn_cost: float = 0.0
    cumulative_cost: float = 0.0
    elapsed: float = 0.0
    budget: Optional[Budget] = None

    @property
    def budget_left_cost(self):
        return 0.0 if not self.budget else max(0.0, self.budget.max_cost - self.cumulative_cost)

    @property
    def budget_left_turns(self):
        return 0 if not self.budget else max(0, self.budget.max_turns - self.turn)

    def line(self):
        return ("[meter] turn=%d ctx=%d tok_in=%d tok_out=%d turn=$%.5f cum=$%.5f "
                "elapsed=%.1fs left=$%.4f/%dt" % (
                    self.turn, self.context_tokens, self.prompt_tokens,
                    self.completion_tokens, self.turn_cost, self.cumulative_cost,
                    self.elapsed, self.budget_left_cost, self.budget_left_turns))

    def to_dict(self):
        return {
            "turn": self.turn,
            "context_tokens": self.context_tokens,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "turn_cost": round(self.turn_cost, 8),
            "cumulative_cost": round(self.cumulative_cost, 8),
            "elapsed": round(self.elapsed, 4),
            "budget_left_cost": round(self.budget_left_cost, 8),
            "budget_left_turns": self.budget_left_turns,
        }


@dataclass
class Turn:
    index: int = 0
    text: str = ""
    calls: List[ToolCall] = field(default_factory=list)
    results: List[ToolResult] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    cost: float = 0.0
    elapsed: float = 0.0
    meter: Optional[MeterReading] = None

    def to_dict(self):
        return {
            "index": self.index,
            "text": self.text,
            "calls": [c.to_dict() for c in self.calls],
            "results": [r.to_dict() for r in self.results],
            "usage": self.usage.to_dict(),
            "cost": round(self.cost, 8),
            "elapsed": round(self.elapsed, 4),
            "meter": self.meter.to_dict() if self.meter else None,
        }

    @classmethod
    def from_dict(cls, d):
        t = cls(index=d.get("index", 0), text=d.get("text", ""),
                cost=d.get("cost", 0.0), elapsed=d.get("elapsed", 0.0))
        t.calls = [ToolCall.from_dict(c) for c in d.get("calls", [])]
        t.results = [ToolResult.from_dict(r) for r in d.get("results", [])]
        u = d.get("usage") or {}
        t.usage = Usage(u.get("prompt_tokens", 0), u.get("completion_tokens", 0),
                        u.get("cached_tokens", 0))
        return t


@dataclass
class RunResult:
    run_id: str = ""
    task: str = ""
    variant: str = "minimal"
    stop: str = Stop.DONE
    turns: List[Turn] = field(default_factory=list)
    cost: float = 0.0
    elapsed: float = 0.0
    digest: str = ""
    score: Optional[float] = None
    context_tokens: int = 0

    def to_dict(self):
        return {
            "run_id": self.run_id,
            "task": self.task,
            "variant": self.variant,
            "stop": self.stop,
            "turns": [t.to_dict() for t in self.turns],
            "cost": round(self.cost, 8),
            "elapsed": round(self.elapsed, 4),
            "digest": self.digest,
            "score": self.score,
            "context_tokens": self.context_tokens,
        }
