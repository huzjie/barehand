"""The A/B: same tasks, same seeds, one harness difference at a time."""
import copy

from ..harness.variants import build_policy, names as variant_names
from .runner import run_task
from . import tasks as task_mod


def compare(variant_list=None, task_names=None, seeds=(1, 2, 3), config=None,
            model=None, keep=False):
    variant_list = variant_list or ["minimal", "preset"]
    task_names = task_names or task_mod.names()
    rows = []
    for variant in variant_list:
        policy = build_policy(variant, config)
        for name in task_names:
            task = task_mod.by_name(name)
            for seed in seeds:
                rows.append(run_task(task, policy, seed=seed, config=config,
                                     model=model, keep=keep))
    return rows


def aggregate(rows):
    buckets = {}
    for row in rows:
        bucket = buckets.setdefault(row["variant"], {
            "variant": row["variant"], "runs": 0, "score": 0.0, "cost": 0.0,
            "tokens": 0, "turns": 0, "solved": 0, "context_peak": 0,
        })
        bucket["runs"] += 1
        bucket["score"] += row["score"]
        bucket["cost"] += row["cost"]
        bucket["tokens"] += row["tokens"]
        bucket["turns"] += row["turns"]
        bucket["solved"] += 1 if row["score"] >= 1.0 else 0
        bucket["context_peak"] = max(bucket["context_peak"], row["context_peak"])
    out = []
    for bucket in buckets.values():
        n = max(1, bucket["runs"])
        bucket["mean_score"] = round(bucket["score"] / n, 4)
        bucket["solve_rate"] = round(bucket["solved"] / float(n), 4)
        bucket["mean_cost"] = round(bucket["cost"] / n, 6)
        bucket["cost_per_solve"] = round(bucket["cost"] / bucket["solved"], 6) if bucket["solved"] else None
        bucket["mean_tokens"] = int(bucket["tokens"] / n)
        bucket["tokens_per_solve"] = int(bucket["tokens"] / bucket["solved"]) if bucket["solved"] else None
        bucket["mean_turns"] = round(bucket["turns"] / float(n), 2)
        out.append(bucket)
    out.sort(key=lambda b: (-b["mean_score"], b["mean_cost"]))
    return out


def deltas(rows, baseline="minimal"):
    agg = {b["variant"]: b for b in aggregate(rows)}
    base = agg.get(baseline)
    if not base:
        return {}
    out = {}
    for name, bucket in agg.items():
        if name == baseline:
            continue
        out[name] = {
            "score_delta": round(bucket["mean_score"] - base["mean_score"], 4),
            "cost_delta_pct": _pct(base["mean_cost"], bucket["mean_cost"]),
            "tokens_delta_pct": _pct(base["mean_tokens"], bucket["mean_tokens"]),
            "turns_delta": round(bucket["mean_turns"] - base["mean_turns"], 2),
        }
    return out


def _pct(base, value):
    if not base:
        return None
    return round((value - base) / float(base) * 100.0, 1)
