"""Who chooses the timeout, and what it costs when the harness chooses badly.

Two regimes:
  * model  - the call carries its own timeout; the runtime only clamps it.
  * fixed  - the harness decides once, for every command, forever.

The fixed regime is a structural failure mode: a 30s cap kills a legitimate
300s build, and a 600s cap lets a hung `sleep` burn the wall clock.  Neither is
visible in a score; both show up in cost and in retries.
"""


def resolve_timeout(call, ctx):
    max_timeout = int(getattr(ctx, "max_timeout", 600) or 600)
    default = int(getattr(ctx, "default_timeout", 30) or 30)
    requested = getattr(call, "timeout", None)
    if requested in (None, 0):
        return max(1, min(default, max_timeout)), False
    try:
        value = int(requested)
    except (TypeError, ValueError):
        value = default
    value = max(1, min(value, max_timeout))
    return value, True


def regime_name(chosen_by_model):
    return "model" if chosen_by_model else "default"


def mismatch_score(command, timeout, chosen_by_model):
    """0 = fine, higher = structurally wrong timeout for this step."""
    text = (command or "").lower()
    slow_markers = ("build", "make ", "npm ", "pytest", "cargo", "docker build",
                    "gradle", "mvn ", "train", "compileall")
    fast_markers = ("ls", "cat ", "head ", "grep ", "rg ", "echo ", "wc ", "stat ")
    penalty = 0.0
    if any(m in text for m in slow_markers) and timeout < 120:
        penalty += 0.6
    if any(m in text for m in fast_markers) and timeout >= 300:
        penalty += 0.2
    if not chosen_by_model and penalty:
        penalty += 0.2
    return round(min(1.0, penalty), 3)
