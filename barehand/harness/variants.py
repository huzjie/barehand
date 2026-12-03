"""Variant lookup and instantiation."""
from ..prompt.presets import preset_spec
from . import presets_def


VARIANTS = {spec["name"]: dict(spec) for spec in presets_def.ALL}
DEFAULT = "minimal"


def names():
    return list(VARIANTS)


def get(name):
    if name not in VARIANTS:
        raise KeyError("unknown harness variant: %s (have %s)" % (name, names()))
    return dict(VARIANTS[name])


def build_policy(name, config=None, overrides=None):
    spec = get(name)
    if overrides:
        spec.update(overrides)
    base = (config or {}).get("history", {})
    spec.setdefault("view_turns", int(base.get("view_turns", 8)))
    spec.setdefault("pin_last", int(base.get("pin_last", 2)))
    spec["prompt_spec"] = preset_spec(spec["prompt_preset"])
    return spec


def compare_table():
    rows = []
    for name in names():
        spec = VARIANTS[name]
        rows.append({
            "variant": name,
            "tools": spec["tool_count"],
            "prompt_words": spec["prompt_words"],
            "timeout": spec["timeout_regime"],
            "editable": spec["editable_history"],
            "compaction": spec["compaction"],
            "meter": spec["meter"],
        })
    return rows
