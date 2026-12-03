"""Task envelopes: how a task is handed to the runtime."""
from ..prompt.templates import task_envelope


def envelope(task, workspace=".", evidence="a command output"):
    return task_envelope(task, workspace, evidence)


def from_dict(spec):
    return envelope(spec.get("goal", ""), spec.get("workspace", "."),
                    spec.get("evidence", "a command output"))


def minimal_steps(commands, timeout=30):
    return [{"command": c, "timeout": timeout} for c in commands]
