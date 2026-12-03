"""Markdown report: table first, caveats second, never caveats last."""
from .compare import aggregate, deltas

CAVEAT = (
    "The model is the deterministic `mock` provider: its success probability is a "
    "modelled function of harness properties, so these numbers demonstrate the "
    "*mechanism*, not the ranking of any real model. Token counts are the real "
    "assembled context; prices are list prices, so the cost column is a faithful "
    "projection of a real loop with this harness."
)


def render(rows, title="harness comparison", baseline="minimal"):
    agg = aggregate(rows)
    lines = ["# %s" % title, ""]
    lines.append("| variant | solve rate | mean score | mean cost | tokens | turns | ctx peak |")
    lines.append("|---|---|---|---|---|---|---|")
    for bucket in agg:
        lines.append("| `%s` | %.2f | %.3f | $%.5f | %d | %.1f | %d |" % (
            bucket["variant"], bucket["solve_rate"], bucket["mean_score"],
            bucket["mean_cost"], bucket["mean_tokens"], bucket["mean_turns"],
            bucket["context_peak"]))
    lines.append("")
    d = deltas(rows, baseline=baseline)
    if d:
        lines.append("## Deltas vs `%s`" % baseline)
        lines.append("")
        lines.append("| variant | score | cost | tokens | turns |")
        lines.append("|---|---|---|---|---|")
        for name, row in sorted(d.items()):
            lines.append("| `%s` | %+0.3f | %s%% | %s%% | %+0.1f |" % (
                name, row["score_delta"],
                _fmt(row["cost_delta_pct"]), _fmt(row["tokens_delta_pct"]),
                row["turns_delta"]))
        lines.append("")
    lines.append("## Caveat")
    lines.append("")
    lines.append(CAVEAT)
    lines.append("")
    return "\n".join(lines)


def _fmt(value):
    return "n/a" if value is None else "%+0.1f" % value


def projection(rows, runs=1000, baseline="minimal"):
    agg = {b["variant"]: b for b in aggregate(rows)}
    if baseline not in agg:
        return ""
    base = agg[baseline]
    lines = ["## Projection at %d runs" % runs, "",
             "| variant | cost | solved |", "|---|---|---|"]
    for name in sorted(agg, key=lambda n: (agg[n]["mean_cost"], n)):
        bucket = agg[name]
        lines.append("| `%s` | $%.2f | %d |" % (
            name, bucket["mean_cost"] * runs, int(bucket["solve_rate"] * runs)))
    lines.append("")
    return "\n".join(lines)
