"""Shallow type schema for the config tree."""
from ..core.errors import ConfigError

SPEC = {
    "run.name": str,
    "run.model": str,
    "run.provider": str,
    "run.seed": int,
    "run.max_turns": int,
    "run.max_cost": float,
    "run.max_wall": float,
    "run.max_context": int,
    "run.workspace": str,
    "run.out_dir": str,
    "prompt.preset": str,
    "prompt.word_budget": int,
    "prompt.include_meter_contract": bool,
    "tools.mode": str,
    "tools.default_timeout": int,
    "tools.max_timeout": int,
    "tools.max_output": int,
    "tools.shell": str,
    "sandbox.deny_network": bool,
    "sandbox.max_output_bytes": int,
    "history.editable": bool,
    "history.view_turns": int,
    "history.pin_last": int,
    "history.compaction": str,
    "history.compaction_threshold": float,
    "meter.show": bool,
    "provider.mock_skill": float,
    "provider.timeout": int,
    "server.host": str,
    "server.port": int,
    "log.level": str,
}

ENUMS = {
    "prompt.preset": ("minimal", "verbose", "custom"),
    "tools.mode": ("single", "menu"),
    "history.compaction": ("none", "threshold", "always"),
    "log.level": ("debug", "info", "warn", "error", "silent"),
}


def get_path(tree, dotted, default=None):
    node = tree
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


def validate(tree):
    problems = []
    for dotted, expected in sorted(SPEC.items()):
        value = get_path(tree, dotted, None)
        if value is None:
            continue
        if expected is float and isinstance(value, int) and not isinstance(value, bool):
            continue
        if not isinstance(value, expected):
            problems.append("%s: expected %s, got %s" % (dotted, expected.__name__, type(value).__name__))
    for dotted, allowed in ENUMS.items():
        value = get_path(tree, dotted, None)
        if value is not None and value not in allowed:
            problems.append("%s: %r not in %s" % (dotted, value, list(allowed)))
    if problems:
        raise ConfigError("invalid configuration", problems=problems)
    return True
