# The meter: cost as an observation, not a dashboard

After every turn the runtime prints one line into the context:

```
[meter] turn=4 ctx=1187 tok_in=1187 tok_out=84 turn=$0.00477 cum=$0.01908
        elapsed=11.2s left=$1.9809/36t
```

Six numbers, all actionable: context size (am I bloating?), tokens in/out (is my
output too verbose?), turn cost, cumulative cost, elapsed, budget left.

A dashboard tells a human. A meter tells the *model*, in the same channel as the
task, at the moment it is deciding what to do next. The difference shows up as
strategy: locate with `grep` before reading, read windows with `sed -n`, stop
when the evidence exists.

## Budget enforcement

`meter/budget.py` checks three ceilings after every turn and one before every
call:

| ceiling | stop reason | when checked |
|---|---|---|
| `max_turns` | `max_turns` | after the turn |
| `max_cost` | `max_cost` | after the turn, and projected before the call |
| `max_wall` | `max_wall` | after the turn |

The projected check matters: a run that is 90% through its budget should not
start a command whose expected cost exceeds what is left.

## Pricing

`meter/pricing.py` ships list prices for a handful of models and accepts
overrides:

```yaml
meter:
  pricing:
    claude-opus-5.5:
      in: 3.0
      out: 15.0
      cached: 0.3
```

Unknown models are priced at zero - a deliberate choice: a missing price should
make the meter useless, not make the bill surprising.

## What the ablation actually says

The `no_meter` variant removes the line and nothing else. Same tasks, same
seeds (paired), five seeds:

| variant | solve rate | mean cost | tokens |
|---|---|---|---|
| `minimal` | 0.90 | $0.00462 | 1222 |
| `no_meter` | 0.90 | $0.00511 | 1371 |

**The meter does not make the model smarter, it makes it cheaper.** Solve rate is
identical; cost is 10.4% higher without it, because nothing prices the first
unforced `cat` of a 2400-line file - and those tokens stay in the history, so
every later turn pays for them again.

Measuring this honestly took two fixes to the experiment itself: wasteful
commands must actually print (a `> /dev/null` made the waste free), and fixtures
must be big enough that reading them whole costs real tokens. See
`docs/13-failure-modes.md`.

## What the meter is not

It is not an accounting system. Cache accounting is heuristic, token counts are
estimated (`chars/4` for latin, 1 per CJK char), and streaming responses bill by
the reported usage when the provider supplies it. For invoices, use the
provider's own usage endpoint; for decisions, this is enough.
