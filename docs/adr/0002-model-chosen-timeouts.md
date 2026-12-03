# ADR 0002 - The model chooses the timeout

**Status** accepted · **Date** 2026-12-03

## Context

A single fixed timeout has two simultaneous failure modes: long legitimate work
is killed, and hung work burns wall clock with no signal to the model.

## Decision

Every call carries an optional `timeout`; the runtime clamps it to
`tools.max_timeout` and records the value used. If absent, the configured
default applies.

## Consequences

* a 300 s build is possible in the same harness that probes with 5 s
* the transcript records intent, so a bad choice is visible post-hoc
* the model can ask for a long timeout to hide a hang - bounded by `max_wall`
* `mismatch_score()` can flag structurally wrong choices for the report

## Alternatives rejected

* **Per-task timeout**: still one number for heterogeneous steps.
* **Adaptive timeout from history**: a second policy layer, and it removes the
  signal that the model chose badly.
