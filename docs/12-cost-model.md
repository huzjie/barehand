# Cost: what to measure, and what to divide by

Three numbers, in order of usefulness:

1. **tokens per solved task** - harness overhead shows up here first
2. **cost per solved task** - tokens x list price, divided by solves not runs
3. **cost per run** - the number procurement asks for, and the least informative

A harness that is 40% cheaper per run and solves 20% fewer tasks is not cheaper.
`meter/projection.py` therefore divides by solves:

```python
cost_per_solve = total_cost / len([r for r in rows if r["score"] >= 1.0])
```

## Where the money actually goes

* **prompt growth**: every turn re-sends the whole assembled context. Turn 10
  pays for turns 1-9. A 950-word preset prompt is re-sent on *every* turn.
* **wasteful steps**: `cat` on a log costs the same as reading it, except it
  also adds ~40k tokens you will re-send nine more times.
* **retries**: a killed build costs the tokens spent plus the retry - which is
  why `docs/04` matters to the cost story, not just to the correctness story.

## Breakeven

If harness B saves `d` dollars per run but cost `S` dollars to build, it pays
back after `S/d` runs (`projection.breakeven`). Below that, the cheaper harness
is the more expensive decision.

## Pricing discipline

Prices live in one table (`meter/pricing.py`), overridable per run, never in the
loop. A model with no price is priced at zero so a missing entry shows up as an
implausible `$0.00000` rather than a plausible wrong number.
