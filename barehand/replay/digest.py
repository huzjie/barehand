"""Trajectory digests: a short fingerprint of decisions, not outputs."""
from ..core.hashx import digest_hex


def of_turns(turns):
    payload = [{"i": t.index, "cmd": [c.command for c in t.calls],
                "to": [c.timeout for c in t.calls]} for t in turns]
    return digest_hex(payload)


def of_commands(commands):
    return digest_hex(commands, 16)


def stable(row):
    return digest_hex({k: row[k] for k in sorted(row) if k != "ts"}, 16)
