"""Provider protocol.

A request carries the assembled context plus the *harness policy* - because a
model's decision quality depends on both.  Passing the policy in makes the
harness a variable you can ablate instead of an assumption you can only argue
about.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Request:
    context: str = ""
    task: str = ""
    task_spec: Dict[str, Any] = field(default_factory=dict)
    turn_index: int = 1
    context_tokens: int = 0
    harness: Dict[str, Any] = field(default_factory=dict)
    run_key: str = ""
    messages: List[Dict[str, str]] = field(default_factory=list)
    budget_hint: str = ""


class Provider(object):
    name = "provider"

    def complete(self, request):
        raise NotImplementedError

    def describe(self):
        return {"name": self.name}

    def close(self):
        return None
