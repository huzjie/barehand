"""Token estimation, truncation and small text utilities.

Token counts are heuristic on purpose: the runtime must work without a
tokenizer dependency.  Latin text is ~4 chars/token, CJK ~1 token/char.
"""
import re

_CJK = re.compile(u"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
_WORD = re.compile(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]")
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def strip_ansi(text):
    return _ANSI.sub("", text)


def estimate_tokens(text):
    if not text:
        return 0
    if not isinstance(text, str):
        text = str(text)
    cjk = len(_CJK.findall(text))
    rest = len(text) - cjk
    words = len(_WORD.findall(text))
    by_chars = rest / 4.0
    by_words = words * 0.75
    return int(round(cjk + max(by_chars, by_words) * 0.85)) or 1


def words(text):
    return re.findall(r"[A-Za-z0-9'\-]+", text or "")


def word_count(text):
    return len(words(text))


def truncate_middle(text, limit=4000, head_ratio=0.4):
    """Keep the head and the tail - the middle of a log is usually noise."""
    if text is None:
        return ""
    if len(text) <= limit:
        return text
    head = int(limit * head_ratio)
    tail = limit - head
    dropped = len(text) - head - tail
    return "%s\n[... %d chars dropped ...]\n%s" % (text[:head], dropped, text[-tail:])


def one_line(text, limit=160):
    flat = " ".join((text or "").split())
    return flat[:limit]


def indent(text, prefix="  "):
    return "\n".join(prefix + line for line in (text or "").splitlines())


def bullet_list(items, marker="- "):
    return "\n".join(marker + str(i) for i in items)


def human_bytes(count):
    units = ["B", "KiB", "MiB", "GiB", "TiB"]
    value = float(count)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return "%.0f %s" % (value, unit) if unit == "B" else "%.1f %s" % (value, unit)
        value /= 1024.0
    return "%.1f TiB" % value
