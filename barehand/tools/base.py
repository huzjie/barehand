"""Tool protocol and the execution context handed to every tool."""
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional
from ..core.types import ToolCall, ToolResult


@dataclass
class ToolContext:
    workspace: str = "."
    policy: Any = None
    audit: Any = None
    max_output: int = 12000
    default_timeout: int = 30
    max_timeout: int = 600
    env: Dict[str, str] = field(default_factory=dict)
    executor: Optional[Callable] = None
    dry_run: bool = False
    run_id: str = ""

    def child(self, **overrides):
        data = {
            "workspace": self.workspace,
            "policy": self.policy,
            "audit": self.audit,
            "max_output": self.max_output,
            "default_timeout": self.default_timeout,
            "max_timeout": self.max_timeout,
            "env": self.env,
            "executor": self.executor,
            "dry_run": self.dry_run,
            "run_id": self.run_id,
        }
        data.update(overrides)
        return ToolContext(**data)


class Tool(object):
    name = "tool"
    description = "abstract tool"
    schema = {}

    def spec(self):
        return {"name": self.name, "description": self.description, "schema": self.schema}

    def run(self, call, ctx):
        raise NotImplementedError

    def __repr__(self):
        return "<Tool %s>" % self.name
