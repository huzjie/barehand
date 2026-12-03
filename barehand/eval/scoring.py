"""Scoring helpers: correctness, efficiency, and the ratio that matters."""


def efficiency(score, tokens, baseline_tokens):
    if not tokens or not baseline_tokens:
        return None
    return round((score / float(tokens)) / (1.0 / float(baseline_tokens)), 4)


def pareto(rows):
    """Rows not dominated on (score up, cost down)."""
    out = []
    for row in rows:
        dominated = False
        for other in rows:
            if other is row:
                continue
            if (other["score"] >= row["score"] and other["cost"] <= row["cost"]
                    and (other["score"] > row["score"] or other["cost"] < row["cost"])):
                dominated = True
                break
        if not dominated:
            out.append(row)
    return out


def weighted(rows, score_weight=1.0, cost_weight=1.0):
    if not rows:
        return 0.0
    max_cost = max(r["cost"] for r in rows) or 1.0
    total = 0.0
    for row in rows:
        total += score_weight * row["score"] - cost_weight * (row["cost"] / max_cost)
    return round(total / len(rows), 4)
