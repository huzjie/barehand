# History: a directory, not a buffer

```
<run_dir>/history/
  turns.jsonl     append-only transcript, one JSON per turn
  memory.md       durable notes the model maintains
  notes/          arbitrary scratch notes
  ops.jsonl       every edit the model performed
  index.json      counters
```

Compaction at a threshold chosen by the harness destroys information at the
worst possible moment: when the context is full, i.e. when the model has the
most evidence. Editing is reversible - you drop what you have already turned
into a decision, and you can grep back anything you kept.

## The operations

| op | effect | reversibility |
|---|---|---|
| `view(limit, offset)` | render a window of turns | read-only |
| `outline()` | one line per turn | read-only |
| `grep(pattern)` | matched turns with context | read-only |
| `drop(indices)` | remove turns from the transcript | **irreversible** - but you chose it |
| `rewrite(index, text)` | replace a turn's body | irreversible |
| `forget(pattern)` | drop every turn matching a regex | irreversible |
| `note(text)` | append to `memory.md` | append-only |
| `pin(index)` | record a turn index in memory | append-only |

Every mutation lands in `ops.jsonl` with a timestamp, so a post-mortem can see
what the model decided to forget.

## Clipping is not compaction

`ContextView` keeps *all* turns, but renders older ones with a smaller
observation limit (`observation_limit // 5`). Clipping is deterministic,
auditable and lossless in the sense that the bytes are still on disk - the
model can `grep` them back. Compaction replaces them with a summary written by
a second process, and the original is gone.

Measure the difference:

```bash
python examples/12_compaction_loss.py
# stats: {'summarised': 10, 'tokens_before': 1234, 'tokens_after': 17,
#         'retained': 0.0138}
```

1.4% retained is normal for a one-line-per-turn summary. That is not a bug in
the implementation; it is what the technique does.

## Layout choice

`turns.jsonl` is JSONL, not one JSON array, for two reasons: appends are O(1)
and a truncated file loses the last turn, not the whole run. Results are
written after execution via `store.replace_last(turn)` - the first append
records the call, the second records what it returned.
