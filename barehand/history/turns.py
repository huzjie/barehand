"""Turn rendering: what a turn looks like once it is history."""
from ..core.text import estimate_tokens, one_line


def render_call(call):
    timeout = "" if call.timeout is None else " [timeout=%ss]" % call.timeout
    note = ("  # " + call.note) if call.note else ""
    return "$ " + one_line(call.command, 300) + timeout + note


def render_result(result, limit=1200):
    body = result.observation(limit=limit)
    if result.ok and not result.stderr:
        head = ""
    else:
        head = "[exit=%d%s]\n" % (result.exit_code, ", timeout" if result.timed_out else "")
    return head + body


def render_turn(turn, result_limit=1200):
    lines = ["## turn %d" % turn.index]
    if turn.text:
        lines.append(turn.text.strip()[:2000])
    for call in turn.calls:
        lines.append(render_call(call))
    for result in turn.results:
        lines.append(render_result(result, result_limit))
    return "\n".join(lines)


def compact_line(turn, limit=180):
    parts = ["t%d" % turn.index]
    if turn.calls:
        parts.append("cmd=" + one_line(turn.calls[0].command, 90))
    if turn.results:
        first = turn.results[0]
        parts.append("exit=%d" % first.exit_code)
        if first.stdout:
            parts.append("out=" + one_line(first.stdout, 70))
    return " | ".join(parts)[:limit]


def turn_tokens(turn):
    total = estimate_tokens(turn.text or "")
    for call in turn.calls:
        total += estimate_tokens(call.command)
    for result in turn.results:
        total += estimate_tokens(result.stdout) + estimate_tokens(result.stderr)
    return total
