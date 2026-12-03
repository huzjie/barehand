"""ANSI rendering.  No curses: a run is 20 turns, not a full-screen app."""
import os

from ..core.types import Turn
from ..history.store import HistoryStore
from ..meter.report import table

RESET = "\x1b[0m"
DIM = "\x1b[2m"
BOLD = "\x1b[1m"
RED = "\x1b[31m"
GREEN = "\x1b[32m"
YELLOW = "\x1b[33m"
CYAN = "\x1b[36m"


def color(text, code, enabled=True):
    return text if not enabled else code + text + RESET


def header(text, width=72, enabled=True):
    return color("=" * width + "\n" + text + "\n" + "=" * width, BOLD, enabled)


def prompt_block(prompt, enabled=True):
    words = len(prompt.split())
    return "%s %s\n%s" % (color("[prompt]", CYAN, enabled),
                          color("%d words" % words, DIM, enabled),
                          _indent(prompt, enabled))


def meter_block(readings, enabled=True):
    if not readings:
        return ""
    return color("[meter]", CYAN, enabled) + "\n" + table(readings)


def turn_block(turn, enabled=True, limit=600):
    lines = [color("turn %d" % turn.index, BOLD, enabled)]
    if turn.text:
        lines.append(_indent(turn.text[:400], enabled))
    for call in turn.calls:
        timeout = "" if call.timeout is None else " [%ss]" % call.timeout
        lines.append(color("$ ", GREEN, enabled) + call.command[:300] + color(timeout, DIM, enabled))
    for result in turn.results:
        status = "ok" if result.ok else ("blocked" if result.blocked else "fail")
        tint = GREEN if result.ok else RED
        lines.append(color("[%s exit=%d %.2fs]" % (status, result.exit_code, result.elapsed),
                           tint, enabled))
        body = (result.stdout or result.stderr or "").strip()
        if body:
            lines.append(_indent(body[:limit], enabled))
    return "\n".join(lines)


def _indent(text, enabled=True):
    return "\n".join(color("  " + line, DIM, enabled) for line in text.splitlines())


def stats_block(store, enabled=True):
    stats = store.stats()
    parts = ["%s=%s" % (k, v) for k, v in sorted(stats.items()) if k != "path"]
    return color("[history] ", CYAN, enabled) + " ".join(parts)


def run_summary(result, enabled=True):
    return "\n".join([
        header("run %s" % result.run_id, enabled=enabled),
        "variant=%s stop=%s turns=%d cost=$%.6f elapsed=%.2fs" % (
            result.variant, result.stop, len(result.turns), result.cost, result.elapsed),
        "digest=%s" % result.digest,
    ])


def bar(value, ceiling, width=24):
    ratio = 0.0 if not ceiling else max(0.0, min(1.0, value / float(ceiling)))
    filled = int(ratio * width)
    return "[" + "#" * filled + "." * (width - filled) + "] %d%%" % int(ratio * 100)
