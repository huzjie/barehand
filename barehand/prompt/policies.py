"""Strategy hints: guidance the model may use, never rules it must obey.

This module exists to document the difference between a *policy* and a
*prompt*.  Policies are cheap to state ("locate before you read") and they do
not pre-empt sequencing, which is the thing a capable model is better at than
the harness author.
"""

HINTS = {
    "locate_before_read": "grep -rn first; cat only the matched window (sed -n).",
    "batch_edits": "one python - <<'PY' block beats six sed invocations.",
    "timeout_tiers": "probe 5s, scan 30s, build 300s.",
    "cost_aware": "each full-file read costs tokens; each turn costs a prompt.",
    "stop_early": "the moment the evidence exists, stop - extra turns are pure cost.",
}


def hints_for(task_kind):
    table = {
        "search": ["locate_before_read", "cost_aware", "stop_early"],
        "edit": ["locate_before_read", "batch_edits", "stop_early"],
        "build": ["timeout_tiers", "cost_aware", "stop_early"],
        "aggregate": ["batch_edits", "cost_aware", "stop_early"],
        "triage": ["locate_before_read", "stop_early"],
    }
    return [HINTS[name] for name in table.get(task_kind, table["search"])]


def render(hints):
    if not hints:
        return ""
    return "Hints (optional):\n" + "\n".join("- " + h for h in hints)
