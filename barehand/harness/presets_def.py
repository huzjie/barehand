"""Variant definitions, written as data so they can be diffed and reviewed.

Every variant is a full harness policy; `minimal` is the shipped one and the
others exist only to isolate one decision at a time.
"""

MINIMAL = {
    "name": "minimal",
    "prompt_preset": "minimal",
    "tools_mode": "single",
    "tool_count": 1,
    "prompt_words": 204,
    "timeout_regime": "model",
    "fixed_timeout": None,
    "editable_history": True,
    "compaction": "none",
    "meter": True,
    "capability_penalty": 0.0,
}

PRESET = {
    "name": "preset",
    "prompt_preset": "verbose",
    "tools_mode": "menu",
    "tool_count": 10,
    "prompt_words": 950,
    "timeout_regime": "fixed",
    "fixed_timeout": 30,
    "editable_history": False,
    "compaction": "threshold",
    "meter": True,
    "capability_penalty": 0.24,
}

NO_METER = {
    "name": "no_meter",
    "prompt_preset": "minimal",
    "tools_mode": "single",
    "tool_count": 1,
    "prompt_words": 168,
    "timeout_regime": "model",
    "fixed_timeout": None,
    "editable_history": True,
    "compaction": "none",
    "meter": False,
    "capability_penalty": 0.0,
}

NO_EDIT_HISTORY = {
    "name": "no_editable_history",
    "prompt_preset": "minimal",
    "tools_mode": "single",
    "tool_count": 1,
    "prompt_words": 204,
    "timeout_regime": "model",
    "fixed_timeout": None,
    "editable_history": False,
    "compaction": "threshold",
    "meter": True,
    "capability_penalty": 0.10,
}

FIXED_TIMEOUT = {
    "name": "fixed_timeout",
    "prompt_preset": "minimal",
    "tools_mode": "single",
    "tool_count": 1,
    "prompt_words": 204,
    "timeout_regime": "fixed",
    "fixed_timeout": 30,
    "editable_history": True,
    "compaction": "none",
    "meter": True,
    "capability_penalty": 0.05,
}

MENU10 = {
    "name": "menu10",
    "prompt_preset": "minimal",
    "tools_mode": "menu",
    "tool_count": 10,
    "prompt_words": 204,
    "timeout_regime": "model",
    "fixed_timeout": None,
    "editable_history": True,
    "compaction": "none",
    "meter": True,
    "capability_penalty": 0.12,
}

ALL = [MINIMAL, PRESET, NO_METER, NO_EDIT_HISTORY, FIXED_TIMEOUT, MENU10]
