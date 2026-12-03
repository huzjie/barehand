"""Compare two runs: what changed, and did it matter."""
from ..core.text import one_line


def commands(result):
    out = []
    for turn in result.turns:
        for call in turn.calls:
            out.append(call.command)
    return out


def compare_runs(a, b):
    cmds_a, cmds_b = commands(a), commands(b)
    return {
        "a": {"run_id": a.run_id, "variant": a.variant, "turns": len(a.turns),
              "cost": round(a.cost, 6), "digest": a.digest},
        "b": {"run_id": b.run_id, "variant": b.variant, "turns": len(b.turns),
              "cost": round(b.cost, 6), "digest": b.digest},
        "same_digest": a.digest == b.digest,
        "turn_delta": len(b.turns) - len(a.turns),
        "cost_delta": round(b.cost - a.cost, 6),
        "first_divergence": _first_divergence(cmds_a, cmds_b),
    }


def _first_divergence(left, right):
    for index in range(min(len(left), len(right))):
        if left[index] != right[index]:
            return {"turn": index + 1, "a": one_line(left[index], 120),
                    "b": one_line(right[index], 120)}
    if len(left) != len(right):
        return {"turn": min(len(left), len(right)) + 1, "a": "end", "b": "continued"}
    return None
