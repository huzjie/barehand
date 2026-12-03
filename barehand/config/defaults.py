"""Default configuration - the *minimal* harness, stated as data."""
import copy

DEFAULT_CONFIG = {
    "run": {
        "name": "adhoc",
        "model": "mock-minimal",
        "provider": "mock",
        "seed": 7,
        "max_turns": 40,
        "max_cost": 2.0,
        "max_wall": 900.0,
        "max_context": 200000,
        "workspace": ".",
        "out_dir": "runs",
    },
    "prompt": {
        "preset": "minimal",
        "word_budget": 260,
        "include_meter_contract": True,
    },
    "tools": {
        "mode": "single",
        "menu": ["bash"],
        "default_timeout": 30,
        "max_timeout": 600,
        "max_output": 12000,
        "shell": "bash",
    },
    "sandbox": {
        "deny_network": True,
        "allow_write": ["."],
        "deny_read": [".env", "*.pem", "*.key", "id_rsa*", "secrets/**"],
        "deny_patterns": [],
        "max_output_bytes": 2000000,
        "scrub_env": ["GITHUB_TOKEN", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "AWS_SECRET_ACCESS_KEY"],
    },
    "history": {
        "editable": True,
        "view_turns": 8,
        "pin_last": 2,
        "compaction": "none",
        "compaction_threshold": 0.82,
        "keep_observations": 40,
    },
    "meter": {
        "show": True,
        "currency": "USD",
        "pricing": {},
    },
    "provider": {
        "mock_skill": 0.92,
        "base_url": "https://api.openai.com/v1",
        "api_key_env": "OPENAI_API_KEY",
        "timeout": 60,
    },
    "eval": {
        "tasks": ["triage", "inventory", "aggregate", "patch", "forensics", "build"],
        "seeds": 3,
        "variants": ["minimal", "preset", "no_meter", "no_editable_history"],
    },
    "server": {
        "host": "127.0.0.1",
        "port": 8787,
    },
    "log": {
        "level": "info",
        "file": "",
    },
}


def default_config():
    return copy.deepcopy(DEFAULT_CONFIG)


def blank_config():
    return {}
