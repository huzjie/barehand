# Replay: how a claim becomes a fact

A run is reproducible if its decisions are a pure function of its inputs. Ours
are, for two reasons:

1. the mock provider draws from `roll01(seed, pair_key, "step", i)` - no RNG state
2. `pair_key()` is `task:seed`, never the run id

So two runs of `triage` with seed 3 execute the same commands, produce the same
files and the same trajectory `digest`, in any order, on any machine.

## Digests

```python
digest_hex([{"i": t.index, "cmd": [...], "to": [...], "code": [...]}])
```

The digest covers commands, timeouts and exit codes - decisions and their
outcomes, not the output text (which can contain timings). `compare_runs()` adds
a `first_divergence` field so a mismatch points at the turn that caused it.

## Recording a plan

```bash
python -m barehand replay plan.json --task "patch the config"
```

`replay/recorder.py` attaches to `after_call` and writes `{"plan": [...]}`.
`replay/player.py` feeds it to `ScriptedProvider`, which never invents a command.

## Why this is not just a testing trick

Without replay you cannot answer "did the score change because of the harness,
the model, or the seed?" With it, you can: pin the seed, replay the exact
trajectory, change one harness field, replay again, diff.

`examples/09_replay.py` records a run, replays it, and asserts `same_digest`.
