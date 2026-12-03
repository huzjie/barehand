"""Configuration: a dependency-free YAML subset parser plus a typed loader."""
from .loader import load_config, default_config
from .yamlite import parse as parse_yaml, dump as dump_yaml
from .schema import validate, SPEC

__all__ = ["load_config", "default_config", "parse_yaml", "dump_yaml", "validate", "SPEC"]
