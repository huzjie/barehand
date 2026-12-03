"""Stop conditions, in priority order."""
from ..core.types import Stop


def decide(state, guard, reading, done_evidence=None, blocked=""):
    if blocked:
        return Stop.BLOCKED
    if done_evidence is not None:
        return Stop.DONE
    budget_stop = guard.after_turn(reading)
    if budget_stop:
        return budget_stop
    if state.is_stalled():
        return Stop.STALLED
    return None


def explain(reason):
    table = {
        Stop.DONE: "model printed the completion marker",
        Stop.MAX_TURNS: "turn budget exhausted",
        Stop.MAX_COST: "cost budget exhausted",
        Stop.MAX_WALL: "wall-clock budget exhausted",
        Stop.STALLED: "three identical commands in a row",
        Stop.BLOCKED: "sandbox refused a command",
        Stop.ERROR: "runtime error",
        Stop.ABORTED: "aborted by operator",
    }
    return table.get(reason, reason or "running")
