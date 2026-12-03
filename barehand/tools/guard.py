"""Static checks that run before a command reaches a shell."""
import re

from ..core.errors import CommandBlocked
from ..core.text import one_line
from ..sandbox import denylist as _denylist

MAX_COMMAND_CHARS = 8000
MAX_COMMAND_LINES = 400

NETWORK_MARKERS = [
    re.compile(r"\bcurl\b"), re.compile(r"\bwget\b"), re.compile(r"\bnc\b"),
    re.compile(r"\bssh\b"), re.compile(r"\bscp\b"), re.compile(r"https?://"),
    re.compile(r"\bpip\s+install\b"), re.compile(r"\bnpm\s+(i|install)\b"),
    re.compile(r"\bgit\s+clone\b"),
]

LOCAL_HOSTS = ("127.0.0.1", "localhost", "0.0.0.0")


def check_static(command, policy=None):
    if not command or not command.strip():
        raise CommandBlocked("empty command")
    if len(command) > MAX_COMMAND_CHARS:
        raise CommandBlocked("command too long (%d chars)" % len(command))
    if command.count("\n") > MAX_COMMAND_LINES:
        raise CommandBlocked("command has too many lines")
    deny_network = bool(getattr(policy, "deny_network", False))
    if deny_network:
        hit = _network_hit(command)
        if hit:
            raise CommandBlocked("network access denied by sandbox (matched %r)" % hit,
                                 command=one_line(command, 120))
    return True


def _network_hit(command):
    return _denylist.network_hit(command)


def looks_like_network(command):
    return _network_hit(command) is not None
