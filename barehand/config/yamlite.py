"""A YAML subset parser - enough for configuration, ~150 lines, zero deps.

Supported: nested mappings, sequences (of scalars or of mappings), inline
lists, quoted scalars, comments, booleans, null, ints and floats.  Explicitly
*not* supported: anchors, multi-document streams, folded/literal block scalars.
"""
import re
from ..core.errors import YamlError

_TRUE = {"true", "yes", "on"}
_FALSE = {"false", "no", "off"}
_NULL = {"null", "~", ""}
_INT = re.compile(r"^[+-]?\d+$")
_FLOAT = re.compile(r"^[+-]?(\d+\.\d*|\.\d+|\d+)([eE][+-]?\d+)?$")


def _strip_comment(line):
    out = []
    quote = None
    prev = ""
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote and prev != "\\":
                quote = None
        else:
            if ch in "\"'":
                quote = ch
                out.append(ch)
            elif ch == "#" and (not out or out[-1] in " \t"):
                break
            else:
                out.append(ch)
        prev = ch
    return "".join(out).rstrip()


def parse_scalar(text):
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    low = text.lower()
    if low in _NULL:
        return None
    if low in _TRUE:
        return True
    if low in _FALSE:
        return False
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part) for part in _split_inline(inner)]
    if _INT.match(text):
        return int(text)
    if _FLOAT.match(text):
        return float(text)
    return text


def _split_inline(text):
    parts, buf, quote = [], [], None
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            buf.append(ch)
        elif ch == ",":
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if "".join(buf).strip():
        parts.append("".join(buf))
    return parts


def _rows(text):
    rows = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = _strip_comment(raw)
        if not line.strip():
            continue
        stripped = line.strip()
        if stripped in ("---", "..."):
            continue
        indent = len(line) - len(line.lstrip(" "))
        rows.append((indent, stripped, number))
    return rows


def _is_item(row):
    return row[1].startswith("- ") or row[1] == "-"


def _parse_map(rows, i, indent):
    out = {}
    while i < len(rows) and rows[i][0] == indent and not _is_item(rows[i]):
        body = rows[i][1]
        number = rows[i][2]
        if ":" not in body:
            raise YamlError("line %d: expected 'key: value', got %r" % (number, body))
        key, _, rest = body.partition(":")
        key = key.strip()
        rest = rest.strip()
        i += 1
        if rest:
            out[key] = parse_scalar(rest)
            continue
        if i < len(rows) and rows[i][0] > indent:
            child, i = _parse_block(rows, i, rows[i][0])
            out[key] = child
        elif i < len(rows) and rows[i][0] == indent and _is_item(rows[i]):
            child, i = _parse_list(rows, i, indent)
            out[key] = child
        else:
            out[key] = None
    return out, i


def _parse_list(rows, i, indent):
    out = []
    while i < len(rows) and rows[i][0] == indent and _is_item(rows[i]):
        body = rows[i][1]
        item = body[2:].strip() if body.startswith("- ") else ""
        i += 1
        if not item:
            if i < len(rows) and rows[i][0] > indent:
                child, i = _parse_block(rows, i, rows[i][0])
                out.append(child)
            else:
                out.append(None)
            continue
        head, sep, rest = item.partition(":")
        if sep and not item.startswith(("http://", "https://")) and _looks_key(head):
            entry = {head.strip(): parse_scalar(rest.strip()) if rest.strip() else None}
            if i < len(rows) and rows[i][0] > indent:
                more, i = _parse_map(rows, i, rows[i][0])
                entry.update(more)
            out.append(entry)
        else:
            out.append(parse_scalar(item))
    return out, i


def _looks_key(text):
    return bool(text) and re.match(r"^[A-Za-z0-9_.\-]+$", text.strip()) is not None


def _parse_block(rows, i, indent):
    if i >= len(rows):
        return {}, i
    if _is_item(rows[i]):
        return _parse_list(rows, i, indent)
    return _parse_map(rows, i, indent)


def parse(text):
    rows = _rows(text)
    if not rows:
        return {}
    value, _ = _parse_block(rows, 0, rows[0][0])
    return value


def dump(obj, indent=0):
    pad = "  " * indent
    lines = []
    if isinstance(obj, dict):
        for key in obj:
            value = obj[key]
            if isinstance(value, (dict, list)) and value:
                lines.append("%s%s:" % (pad, key))
                lines.append(dump(value, indent + 1))
            elif isinstance(value, (dict, list)):
                lines.append("%s%s: %s" % (pad, key, "{}" if isinstance(value, dict) else "[]"))
            else:
                lines.append("%s%s: %s" % (pad, key, _scalar(value)))
    elif isinstance(obj, list):
        for value in obj:
            if isinstance(value, dict):
                body = dump(value, indent + 1).splitlines()
                if body:
                    lines.append("%s- %s" % (pad, body[0].strip()))
                    lines.extend(body[1:])
                else:
                    lines.append("%s- {}" % pad)
            else:
                lines.append("%s- %s" % (pad, _scalar(value)))
    return "\n".join(lines)


def _scalar(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        if value == "" or value.strip() != value or any(c in value for c in ":#[]{}\"'\n"):
            return "\"%s\"" % value.replace("\\", "\\\\").replace("\"", "\\\"")
        return value
    return str(value)
