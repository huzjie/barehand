"""Aggregate metrics from a list of run dicts."""


def summarize(runs):
    if not runs:
        return {"runs": 0}
    solved = [r for r in runs if (r.get("score") or 0) >= 1.0]
    total_cost = sum(r.get("cost", 0.0) for r in runs)
    total_tokens = sum(r.get("tokens", 0) for r in runs)
    turns = sum(r.get("turns", 0) for r in runs)
    return {
        "runs": len(runs),
        "solve_rate": round(len(solved) / float(len(runs)), 4),
        "mean_score": round(sum(r.get("score", 0.0) for r in runs) / len(runs), 4),
        "total_cost": round(total_cost, 6),
        "mean_cost": round(total_cost / len(runs), 6),
        "cost_per_solve": round(total_cost / len(solved), 6) if solved else None,
        "mean_tokens": int(total_tokens / len(runs)),
        "tokens_per_solve": int(total_tokens / len(solved)) if solved else None,
        "mean_turns": round(turns / float(len(runs)), 2),
        "context_peak": max(r.get("context_peak", 0) for r in runs),
    }


def delta(a, b, key="mean_cost"):
    if not a or not b or a.get(key) in (None, 0):
        return None
    return round((b.get(key, 0) - a.get(key, 0)) / float(a.get(key)), 4)
