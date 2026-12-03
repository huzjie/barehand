"""Turn a meter reading into one instruction the model can act on."""
from ..core.text import estimate_tokens


def hint_for(reading, task_hint=""):
    if reading is None:
        return ""
    parts = []
    if reading.budget and reading.budget_left_turns <= 5:
        parts.append("only %d turns left - converge now" % reading.budget_left_turns)
    if reading.budget and reading.budget_left_cost < reading.turn_cost * 3:
        parts.append("budget nearly spent - one decisive command")
    if reading.context_tokens > 60000:
        parts.append("context is large - prefer sed -n windows over full reads")
    if task_hint:
        parts.append(task_hint)
    return "; ".join(parts)
