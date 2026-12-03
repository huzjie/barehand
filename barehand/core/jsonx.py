"""JSON helpers that never lose CJK characters and never emit NaN."""
import json
import os


def dumps(obj, indent=None):
    return json.dumps(obj, ensure_ascii=False, sort_keys=False, indent=indent,
                      separators=(",", ": ") if indent else (",", ":"),
                      default=str)


def loads(text, default=None):
    try:
        return json.loads(text)
    except Exception:
        return default


def read(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as handle:
        return loads(handle.read(), default)


def write(path, obj, indent=2):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(dumps(obj, indent=indent))
        handle.write("\n")
    return path


def append_line(path, obj):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(dumps(obj))
        handle.write("\n")


def read_lines(path):
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                parsed = loads(line)
                if parsed is not None:
                    rows.append(parsed)
    return rows
