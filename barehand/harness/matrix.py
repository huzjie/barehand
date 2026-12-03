"""Run a variant matrix and shape the result for a report."""
from ..eval.runner import run_task
from .variants import get as get_variant


def run_matrix(tasks, variant_names, seeds=(1, 2, 3), config=None, keep=False):
    rows = []
    for variant in variant_names:
        policy = get_variant(variant)
        for task in tasks:
            for seed in seeds:
                result = run_task(task, policy, seed=seed, config=config, keep=keep)
                rows.append({
                    "variant": variant,
                    "task": task["name"],
                    "seed": seed,
                    "score": result.get("score", 0.0),
                    "cost": result.get("cost", 0.0),
                    "turns": result.get("turns", 0),
                    "tokens": result.get("tokens", 0),
                    "context_peak": result.get("context_peak", 0),
                    "stop": result.get("stop"),
                })
    return rows


def aggregate(rows):
    buckets = {}
    for row in rows:
        bucket = buckets.setdefault(row["variant"], {
            "variant": row["variant"], "runs": 0, "score": 0.0, "cost": 0.0,
            "turns": 0, "tokens": 0, "context_peak": 0, "solved": 0,
        })
        bucket["runs"] += 1
        bucket["score"] += row["score"]
        bucket["cost"] += row["cost"]
        bucket["turns"] += row["turns"]
        bucket["tokens"] += row["tokens"]
        bucket["context_peak"] = max(bucket["context_peak"], row["context_peak"])
        if row["score"] >= 1.0:
            bucket["solved"] += 1
    out = []
    for bucket in buckets.values():
        n = max(1, bucket["runs"])
        bucket["mean_score"] = round(bucket["score"] / n, 4)
        bucket["mean_cost"] = round(bucket["cost"] / n, 6)
        bucket["mean_turns"] = round(bucket["turns"] / float(n), 2)
        bucket["mean_tokens"] = int(bucket["tokens"] / float(n))
        bucket["solve_rate"] = round(bucket["solved"] / float(n), 4)
        out.append(bucket)
    out.sort(key=lambda b: (-b["mean_score"], b["mean_cost"]))
    return out


def render(rows):
    agg = aggregate(rows)
    lines = ["| variant | solve | mean cost | turns | tokens | ctx peak |",
             "|---|---|---|---|---|---|"]
    for bucket in agg:
        lines.append("| %s | %.2f | $%.5f | %.1f | %d | %d |" % (
            bucket["variant"], bucket["solve_rate"], bucket["mean_cost"],
            bucket["mean_turns"], bucket["mean_tokens"], bucket["context_peak"]))
    return "\n".join(lines)
