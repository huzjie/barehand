# The comparison, and how to read it

```bash
python -m barehand eval --variants minimal,preset --suite full --seeds 1,2,3,4,5 \
    --out benchmarks/harness_report.md
python -m barehand variants          # the variant table with penalties
python -m barehand bench             # prompt/schema overhead only, no runs
```

Six tasks (`eval/tasks.py`), each with a real fixture, a real verifier and two
steps. Each step has three commands: `good` (efficient), `bad` (same artifact,
more tokens), `wrong` (cheap, incorrect). That split is what lets one axis move
independently of the other.

## Reading the table

| column | meaning |
|---|---|
| solve rate | fraction of runs scoring 1.0 |
| mean cost | list-price cost of the assembled context, per run |
| tokens | prompt + completion tokens, per run |
| turns | turns used (all tasks finish in 3) |
| ctx peak | largest assembled context |

## The caveat, in full

* **The model is a mock.** Its success probability is a modelled function of
  harness properties. The numbers demonstrate the mechanism; they are not a
  ranking of any real model or any commercial harness.
* **Tokens are real.** The context is assembled by the actual code path, so the
  prompt-token difference between a 204-word prompt and a 950-word prompt is a
  measurement, not an estimate.
* **Prices are list prices.** Cost = tokens x list price. A real loop with these
  tokens would cost this much; whether a real model would take these turns is a
  different question.
* **Five seeds is not a distribution.** Enough to see direction and catch a
  regression, not enough for a confidence interval. Treat deltas below ~2% as
  noise.

## Ablations

```bash
python -m barehand eval --variants minimal,menu10,fixed_timeout,no_editable_history,no_meter
```

One axis at a time (`harness/ablation.py`), everything else pinned to `minimal`.
The usual mistake in harness write-ups is changing five things and attributing
the result to the favourite one; the ablation exists to make that hard.
