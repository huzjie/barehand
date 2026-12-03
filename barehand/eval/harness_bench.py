"""Measure harness overhead without running a task.

Three numbers, all computable in microseconds:
  * prompt tokens the harness spends before the task is even read
  * tool-schema tokens (zero for a single tool)
  * per-turn fixed overhead once history is included
"""
from ..prompt.runtime_prompt import build_runtime_prompt
from ..prompt.presets import build_verbose_prompt
from ..core.text import estimate_tokens
from ..tools.menu import menu_tokens


def measure():
    minimal = build_runtime_prompt(".", ".barehand/history")
    verbose = build_verbose_prompt(".", ".barehand/history")
    return {
        "minimal": {
            "prompt_tokens": estimate_tokens(minimal),
            "prompt_words": len(minimal.split()),
            "tool_schema_tokens": 0,
            "fixed_overhead": estimate_tokens(minimal),
        },
        "preset": {
            "prompt_tokens": estimate_tokens(verbose),
            "prompt_words": len(verbose.split()),
            "tool_schema_tokens": menu_tokens(),
            "fixed_overhead": estimate_tokens(verbose) + menu_tokens(),
        },
    }


def per_turn(model_tokens_out, context_tokens, price_in=3.0, price_out=15.0):
    return round((context_tokens * price_in + model_tokens_out * price_out) / 1e6, 6)


def render(data=None):
    data = data or measure()
    lines = ["| harness | prompt tokens | tool schema | fixed overhead / turn |",
             "|---|---|---|---|"]
    for name in ("minimal", "preset"):
        row = data[name]
        lines.append("| `%s` | %d | %d | %d |" % (
            name, row["prompt_tokens"], row["tool_schema_tokens"], row["fixed_overhead"]))
    return "\n".join(lines)
