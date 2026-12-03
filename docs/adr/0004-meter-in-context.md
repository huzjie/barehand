# ADR 0004 - The meter is printed into the context

**Status** accepted · **Date** 2026-12-03

## Context

Cost dashboards are for humans. The decisions that create cost are made by the
model, one turn at a time.

## Decision

After every turn, print one line into the context with context tokens, tokens
in/out, turn cost, cumulative cost, elapsed and budget left. Enforce ceilings
after the turn and project before the call.

## Consequences

* ~25 tokens per turn of overhead (measurable: `no_meter` variant)
* budget becomes an observation the model can act on: locate before read, stop
  when evidence exists
* the line is part of the transcript, so a post-mortem sees what the model saw

## Alternatives rejected

* **Dashboard only**: information exists, decisions do not change.
* **Hard cut-off without a meter**: correct but blind - the model cannot trade
  cost against certainty.
