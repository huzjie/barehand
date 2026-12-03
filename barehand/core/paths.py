"""Filesystem helpers with a strict notion of containment."""
import os

_SKIP = {".git", "__pycache__", ".pytest_cache", "node_modules", ".mypy_cache"}


def ensure_dir(path):
    if path and not os.path.isdir(path):
        os.makedirs(path)
    return path


def real(path):
    return os.path.realpath(os.path.abspath(path))


def is_within(child, parent):
    child = real(child)
    parent = real(parent)
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:
        return False


def rel(path, start):
    try:
        return os.path.relpath(path, start)
    except ValueError:
        return path


def walk(root, max_files=4000):
    """Yield relative paths, pruning instead of filtering after the fact."""
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _SKIP]
        for name in filenames:
            out.append(rel(os.path.join(dirpath, name), root))
            if len(out) >= max_files:
                return sorted(out)
    return sorted(out)


def safe_join(root, relative):
    target = real(os.path.join(root, relative))
    if not is_within(target, root):
        return None
    return target


def makedirs_for(path):
    parent = os.path.dirname(os.path.abspath(path))
    ensure_dir(parent)
    return parent
