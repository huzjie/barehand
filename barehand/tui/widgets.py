"""Small text widgets used by the TUI."""


def kv_table(rows, headers=("key", "value")):
    widths = [len(headers[0]), len(headers[1])]
    for key, value in rows:
        widths[0] = max(widths[0], len(str(key)))
        widths[1] = max(widths[1], len(str(value)))
    out = ["%s | %s" % (headers[0].ljust(widths[0]), headers[1])]
    out.append("-" * (widths[0] + widths[1] + 3))
    for key, value in rows:
        out.append("%s | %s" % (str(key).ljust(widths[0]), value))
    return "\n".join(out)


def progress(label, value, ceiling, width=20):
    ratio = 0.0 if not ceiling else max(0.0, min(1.0, value / float(ceiling)))
    filled = int(ratio * width)
    return "%s [%s%s] %.1f%%" % (label, "#" * filled, "." * (width - filled), ratio * 100)


def wrap(text, width=80):
    words = (text or "").split()
    lines, current = [], ""
    for word in words:
        if len(current) + len(word) + 1 > width:
            lines.append(current)
            current = word
        else:
            current = (current + " " + word).strip()
    if current:
        lines.append(current)
    return "\n".join(lines)
