# Contributing

The project has three rules, and they exist because the alternative is a
framework.

## 1. Zero runtime dependencies

Standard library only. If a change needs a package, it needs a very good
argument in an ADR.

## 2. Nothing enters the system prompt without a contract

The runtime prompt describes the machine: files that exist, limits that are
enforced, numbers that are printed. Behavioural rules go in `prompt/policies.py`
as optional hints, or in `sandbox/` as enforced limits.

`python -m barehand doctor` fails if the prompt exceeds 260 words or picks up a
workflow recipe.

## 3. Every claim gets a measurement

If you change the harness, add a variant and run the comparison:

```bash
python -m barehand eval --variants minimal,your_variant --seeds 1,2,3,4,5 \
    --out benchmarks/your_variant.md
```

A PR that says "faster" without a table will be asked for the table.

## Workflow

```bash
python -m compileall -q barehand examples tests
python -m barehand doctor          # 14 checks
python tests/run_all.py            # 115 tests
python scripts/check_docs.py .     # relative links
python examples/08_compare_variants.py
```

## Style

* 4-space indent, 100-column soft limit, no formatter config to argue about
* docstrings explain *why*; the code explains *what*
* comments mark the non-obvious decision, especially where a naive version is
  subtly wrong (see `docs/13-failure-modes.md`)

## Adding a task to the eval

A task is a dict: `name`, `kind`, `goal`, `evidence`, `fixture`, `verify`,
`steps` with `good` / `bad` / `wrong` commands. The `bad` command must produce
the *same artifact* at a higher token cost; `wrong` must be cheap and incorrect.
Then add the fixture and the verifier. If your verifier cannot be gamed by an
empty file, it is a good verifier.
