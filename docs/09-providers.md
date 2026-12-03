# Providers

| provider | use | determinism |
|---|---|---|
| `mock` | CI, examples, the A/B | exact: pure function of (seed, task, step) |
| `scripted` | replay, demos, regression | exact: a JSON plan |
| `openai` | any OpenAI-compatible endpoint | depends on the endpoint |
| `echo` | smoke test | exact: one command |

## The mock, and what it is honest about

`providers/mock.py` walks a task's declared steps. For each step it draws
`roll01(seed, task:seed, "step", i)` and compares against an *effective skill*:

```
effective_skill = base_skill * (1 - capability_penalty)
```

`capability_penalty` comes from `harness/penalty.py`: tool ambiguity, prompt
dilution, fixed timeouts, compaction loss. So a harness with a 10-tool menu and
a 950-word prompt plays the same task with a lower success probability.

This is a **model of the mechanism**, not a benchmark of any real model. What is
real: the commands, the files, the verifiers, the token counts, the prices. What
is modelled: whether a given step is executed well. `benchmarks/harness_report.md`
says so at the bottom, and `docs/10` says it again.

## OpenAI-compatible

```bash
export OPENAI_API_KEY=...
python -m barehand run patch --config configs/openai.yaml
```

The request carries one tool, `bash`, with three properties. Retries use
exponential backoff on transient errors only (`providers/retry.py`). Streaming
helpers live in `providers/stream.py` but the loop is non-streaming on purpose:
a turn's value is its *completed* call, and partial output only complicates the
meter.

## Writing your own

Subclass `Provider`, implement `complete(request)` and return a `Completion`.
`examples/13_custom_provider.py` is 30 lines. The request carries the assembled
context, the task spec, the harness policy and the turn index - everything a
provider needs, and nothing it can use to mutate the run.
