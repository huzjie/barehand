# Cut cost per task by half, without losing solves

Order matters. Each step is measurable on its own.

1. **Turn the meter on.** Nothing else works until the model can see the price
   of its next decision.
2. **Locate before read.** Replace `cat file` with `grep -n` then `sed -n`.
   A 40k-token log read is re-sent on every subsequent turn.
3. **Drop the workflow prose.** A 950-word prompt is re-sent every turn; at 10
   turns that is ~12k extra prompt tokens per run.
4. **One tool.** Ten schemas are ~230 tokens per turn, plus a selection decision
   each step.
5. **Per-command timeouts.** A killed build is tokens spent twice.
6. **Stop on evidence.** The cheapest turn is the one you do not take.

Verify with:

```bash
python -m barehand eval --variants minimal,preset --seeds 1,2,3,4,5
```

Read `cost_per_solve`, not `mean_cost`. A cheaper run that solves less is not
cheaper.
