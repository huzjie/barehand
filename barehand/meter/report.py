"""Meter rendering: one line in the loop, a table in the report."""
from ..core.types import MeterReading


def meter_line(reading):
    if isinstance(reading, MeterReading):
        return reading.line()
    return str(reading)


def bar(value, ceiling, width=18):
    if not ceiling:
        return "[" + " " * width + "]"
    filled = int(max(0.0, min(1.0, value / float(ceiling))) * width)
    return "[" + "#" * filled + "." * (width - filled) + "]"


def table(readings, headers=("turn", "ctx", "in", "out", "$turn", "$cum", "s")):
    rows = []
    for r in readings:
        rows.append((r.turn, r.context_tokens, r.prompt_tokens, r.completion_tokens,
                     round(r.turn_cost, 5), round(r.cumulative_cost, 5), round(r.elapsed, 1)))
    lines = [" | ".join(str(h) for h in headers), "-" * 64]
    for row in rows:
        lines.append(" | ".join(str(c) for c in row))
    return "\n".join(lines)


def summary(readings):
    if not readings:
        return {"turns": 0, "cost": 0.0, "context_peak": 0, "tokens": 0}
    return {
        "turns": len(readings),
        "cost": round(readings[-1].cumulative_cost, 6),
        "context_peak": max(r.context_tokens for r in readings),
        "tokens": sum(r.prompt_tokens + r.completion_tokens for r in readings),
        "mean_turn_cost": round(readings[-1].cumulative_cost / max(1, len(readings)), 6),
    }
