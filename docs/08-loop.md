# The loop

```python
while reason is None:
    reason = one_turn(session, provider)
```

One turn: build context → call → parse calls → execute → persist → meter →
decide. 90 lines in `agent/loop.py`, and nothing in it knows what a "preset" is.

## Stop conditions, in priority order

| condition | code | note |
|---|---|---|
| `<<DONE>>` marker | `done` | evidence is stored alongside |
| sandbox refusal | `blocked` | a blocked command ends the run, it does not retry |
| turn budget | `max_turns` | |
| cost budget | `max_cost` | checked after the turn and projected before the call |
| wall clock | `max_wall` | the backstop for a model that keeps asking for 600 s |
| three identical commands | `stalled` | the cheapest useful heuristic in the file |
| exception | `error` | recorded in `result.json`, the run still returns |

`blocked` stopping the run is deliberate: a model that tries `rm -rf /` once may
try a variant next turn. The run is over, the audit has the command, a human
decides what happens next.

## Hooks

`agent/hooks.py` is a tiny bus with five events: `before_call`, `after_call`,
`before_tool`, `after_tool`, `turn`. Recording, metrics and the event sink attach
there, so the loop stays readable and a hook failure cannot kill a run.

## Determinism

Two runs of the same plan produce the same `digest`. The mock provider is a pure
function of `(seed, task, step)`; `pair_key()` deliberately excludes the run id,
so two harness variants draw the same random numbers and a difference is
attributable to the harness. See `docs/11-replay.md`.

## What the loop deliberately does not do

* no retry of failed commands - the model decides, it has the observation
* no summarisation - see `docs/05`
* no per-step planning stage - that is what a prompt would be doing
* no tool selection logic - there is one tool
