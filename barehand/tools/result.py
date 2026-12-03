"""Result formatting helpers."""
from ..core.text import one_line


def banner(result, width=64):
    status = "ok" if result.ok else ("blocked" if result.blocked else "fail")
    head = "-- %s (exit=%d, %.2fs%s) " % (
        status, result.exit_code, result.elapsed,
        ", timeout" if result.timed_out else "")
    return head + "-" * max(0, width - len(head))


def first_line(result):
    body = result.stdout or result.stderr or ""
    for line in body.splitlines():
        if line.strip():
            return one_line(line, 120)
    return ""


def failure_kind(result):
    if result.blocked:
        return "blocked"
    if result.timed_out:
        return "timeout"
    if result.exit_code in (126, 127):
        return "not_runnable"
    if result.exit_code != 0:
        return "nonzero"
    return "ok"


def to_rows(results):
    return [{"i": i, "ok": r.ok, "code": r.exit_code, "secs": round(r.elapsed, 3),
             "kind": failure_kind(r)} for i, r in enumerate(results)]
