"""Projections: turn the meter into a sentence a human can act on."""
from .report import summary


def project_cost(readings, planned_turns):
    stats = summary(readings)
    per_turn = stats.get("mean_turn_cost", 0.0) or 0.0
    return round(stats.get("cost", 0.0) + per_turn * planned_turns, 6)


def cost_per_solve(results):
    solved = [r for r in results if (r.get("score") or 0) >= 1.0]
    if not solved:
        return None
    total = sum(r.get("cost", 0.0) for r in results)
    return round(total / float(len(solved)), 6)


def tokens_per_solve(results):
    solved = [r for r in results if (r.get("score") or 0) >= 1.0]
    if not solved:
        return None
    total = sum(r.get("tokens", 0) for r in results)
    return int(total / float(len(solved)))


def breakeven(cheap_cost, expensive_cost, setup_cost):
    """How many runs before a cheaper-per-run harness pays for its setup."""
    delta = expensive_cost - cheap_cost
    if delta <= 0:
        return 0
    return int(setup_cost / delta) + 1
