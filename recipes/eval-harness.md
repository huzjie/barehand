# Evaluate a harness change in ten minutes

```bash
# 1. baseline, with paired seeds
python -m barehand eval --variants minimal --suite full --seeds 1,2,3,4,5 \
    --out benchmarks/baseline.md

# 2. one change, one variant ("ablate" it as a variant so both run together)
python -m barehand eval --variants minimal,your_variant --suite full \
    --seeds 1,2,3,4,5 --out benchmarks/candidate.md

# 3. read solve rate first, cost second, cost_per_solve third
# 4. if the delta is under ~2%, it is noise - raise seeds or drop the change
```

Rules:

* one axis per run
* same seeds for both variants (the runner pairs them by `task:seed`)
* never compare across days: fixtures and tasks change
* keep the report in `benchmarks/` so the next person can see the delta
