"""Load, merge, expand and validate a run configuration."""
import os
from ..core.errors import ConfigError
from .defaults import DEFAULT_CONFIG, default_config as _default
from .interpolate import expand
from . import yamlite
from .schema import validate


def _deep_merge(base, overlay):
    out = dict(base)
    for key, value in (overlay or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def load_config(path=None, overrides=None, env=None):
    data = {}
    if path:
        if not os.path.exists(path):
            raise ConfigError("config not found: %s" % path)
        with open(path, "r", encoding="utf-8") as handle:
            data = yamlite.parse(handle.read()) or {}
        if not isinstance(data, dict):
            raise ConfigError("config root must be a mapping")
    merged = _deep_merge(_default(), data)
    if overrides:
        merged = _deep_merge(merged, overrides)
    merged = expand(merged, env)
    validate(merged)
    return merged


def default_config():
    return _default()


def dump_config(tree):
    return yamlite.dump(tree)


def base_dir(config):
    return (config.get("run") or {}).get("workspace") or "."
