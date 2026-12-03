"""Namespace containment: where a command may read and write."""
import fnmatch
import os

from ..core.errors import PathDenied
from ..core.paths import is_within, real


def check_write(target, allow_write):
    if not allow_write:
        return True
    target_real = real(target)
    for root in allow_write:
        if is_within(target_real, root):
            return True
    raise PathDenied("write outside allowlist: %s" % target_real,
                     allowed=[real(r) for r in allow_write])


def is_write_allowed(target, allow_write):
    try:
        return check_write(target, allow_write)
    except PathDenied:
        return False


def denied_read(path, patterns):
    """Secret patterns are matched on the basename and on the relative path."""
    name = os.path.basename(path)
    for pattern in patterns or []:
        if fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(path, pattern):
            return pattern
        if pattern.endswith("/**") and path.startswith(pattern[:-3]):
            return pattern
    return None


def in_workspace(path, workspace):
    return is_within(path, workspace)
