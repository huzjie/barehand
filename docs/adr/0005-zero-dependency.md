# ADR 0005 - Zero runtime dependencies

**Status** accepted · **Date** 2026-12-03

## Context

A harness sits between you and a model; every dependency is another thing that
can break the loop, pin a Python version, or require network access to install.

## Decision

Pure standard library. That includes a 150-line YAML subset parser, a token
estimator, `unittest` instead of `pytest`, and `http.server` instead of a
framework.

## Consequences

* `git clone && python -m barehand doctor` works on an offline machine
* the YAML subset has edges (no anchors, no block scalars) - documented, tested
* the HTTP server is single-process and not for public exposure without a proxy
* token estimates are heuristic (~4 chars/token); real usage overrides them when
  a provider reports it

## Alternatives rejected

* **`pyyaml` + `pytest` + `fastapi`**: three dependencies to save ~400 lines, and
  a network requirement at install time.
