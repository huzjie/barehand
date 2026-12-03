"""Named sandbox profiles - so "strict" is a name, not a paragraph."""
PROFILES = {
    "strict": {
        "deny_network": True,
        "allow_write": ["."],
        "deny_read": [".env", "*.pem", "*.key", "id_rsa*", "secrets/**", "*.p12"],
        "extra_patterns": [r"\bhistory\b"],
    },
    "dev": {
        "deny_network": False,
        "allow_write": ["."],
        "deny_read": [".env", "*.pem", "*.key", "id_rsa*"],
        "extra_patterns": [],
    },
    "readonly": {
        "deny_network": True,
        "allow_write": [],
        "deny_read": [".env", "*.pem", "*.key", "id_rsa*"],
        "extra_patterns": [],
    },
}


def get(name):
    if name not in PROFILES:
        raise KeyError("unknown sandbox profile: %s" % name)
    return dict(PROFILES[name])


def apply_to(config, name="strict"):
    profile = get(name)
    merged = dict(config)
    sandbox = dict(merged.get("sandbox", {}))
    for key, value in profile.items():
        sandbox[key] = value
    merged["sandbox"] = sandbox
    return merged


def names():
    return sorted(PROFILES)
