# ADR 0003 - History is a directory the model can edit

**Status** accepted · **Date** 2026-12-03

## Context

Threshold compaction destroys evidence exactly when context is full, i.e. when
there is the most to remember. The model, unlike the harness, knows which turn
it has already turned into a decision.

## Decision

Write `turns.jsonl`, `memory.md` and `notes/` per run. Expose `view`, `grep`,
`drop`, `rewrite`, `forget`, `note`, `pin`. Log every mutation to `ops.jsonl`.
Keep all turns on disk and clip older ones in the view.

## Consequences

* the model can make a reversible choice about its own memory
* disk grows with the run (bounded by turns, not by tokens)
* the model can drop something it will need - visible in `ops.jsonl`, fixable
  by keeping `memory.md` notes
* no second model call for summarisation, so no summarisation cost and no
  summarisation drift

## Alternatives rejected

* **Fixed threshold compaction**: irreversible, and unmeasurable without effort.
* **Vector recall over turns**: adds an embedding dependency and a retrieval
  failure mode to solve a problem `grep` already solves.
