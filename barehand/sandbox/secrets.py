"""Environment scrubbing and log redaction.

The model inherits a shell.  A shell inherits the environment.  Therefore the
harness - not the model - decides which variables survive.
"""
import re

SECRET_NAME = re.compile(r"(TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|PRIVATE_KEY|CREDENTIAL|SESSION)", re.I)
BEARER = re.compile(r"(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{16,}|xox[baprs]-[A-Za-z0-9-]{10,})")
ASSIGNMENT = re.compile(r"(?i)\b([A-Z0-9_]*(?:TOKEN|SECRET|PASSWORD|API_KEY)[A-Z0-9_]*)\s*=\s*([^\s'\"]+)")


def scrub_env(env, names):
    out = {}
    drop = set(names or [])
    for key, value in (env or {}).items():
        if key in drop or SECRET_NAME.search(key):
            continue
        out[key] = value
    return out


def redact(text):
    if not text:
        return text
    text = BEARER.sub("[redacted]", text)
    return ASSIGNMENT.sub(lambda m: "%s=[redacted]" % m.group(1), text)


def looks_secret(value):
    return bool(BEARER.search(value or ""))


def forbidden_files(patterns, workspace):
    return [p for p in patterns or [] if p.startswith(".")]
