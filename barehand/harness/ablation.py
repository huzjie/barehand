"""One axis at a time, holding everything else at `minimal`.

This is how you avoid the classic harness-blog error: changing five things at
once and attributing the result to the one you liked best.
"""
from .variants import get as get_variant
from .presets_def import MINIMAL

AXES = {
    "tools": ("tool_count", {1: "single", 10: "menu"}),
    "prompt": ("prompt_preset", {"minimal": "minimal", "verbose": "verbose"}),
    "timeout": ("timeout_regime", {"model": "model", "fixed": "fixed"}),
    "history": ("editable_history", {True: "editable", False: "compaction"}),
    "meter": ("meter", {True: "on", False: "off"}),
}


def single_axis(axis):
    if axis not in AXES:
        raise KeyError("unknown axis %r (have %s)" % (axis, sorted(AXES)))
    field_name, mapping = AXES[axis]
    out = []
    for value, label in mapping.items():
        spec = dict(MINIMAL)
        spec["name"] = "ablate_%s_%s" % (axis, label)
        spec[field_name] = value
        if field_name == "tool_count":
            spec["tools_mode"] = "single" if value == 1 else "menu"
        if field_name == "prompt_preset" and value == "verbose":
            spec["prompt_words"] = 950
        if field_name == "editable_history" and value is False:
            spec["compaction"] = "threshold"
        if field_name == "timeout_regime" and value == "fixed":
            spec["fixed_timeout"] = 30
        # The meter is a *cost* lever, not a capability lever: ablating it
        # changes waste, not correctness.  `single_axis` therefore sets the
        # capability penalty to zero for this axis on purpose.
        penalty = {"tools": 0.12, "prompt": 0.14, "timeout": 0.05,
                   "history": 0.10, "meter": 0.0}.get(axis, 0.0)
        spec["capability_penalty"] = penalty if _is_worse(axis, value) else 0.0
        out.append(spec)
    return out


def _is_worse(axis, value):
    worse = {
        "tools": value == 10,
        "prompt": value == "verbose",
        "timeout": value == "fixed",
        "history": value is False,
        "meter": value is False,
    }
    return bool(worse.get(axis, False))


def matrix():
    rows = []
    for axis in sorted(AXES):
        for spec in single_axis(axis):
            rows.append(spec)
    return rows
