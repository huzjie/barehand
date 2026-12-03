# ADR 0001 - One tool: bash

**Status** accepted · **Date** 2026-12-03

## Context

A tool menu costs schema tokens on every turn and adds a selection decision per
step. A shell composes: pipes, globs, redirection, `&&`, `xargs`, `sed`, `awk`.

## Decision

Ship exactly one tool. Implement named-tool adapters (`tools/menu.py`) only to
run the comparison variant, never as the default.

## Consequences

* prompt stays at 204 words; schema cost is zero
* one code path to sandbox, one place to audit
* portability edges (`find -printf`, `sed -i`) become the user's problem, and are
  documented
* we cannot express "read only these 10 lines" as a typed API - we rely on the
  model to write `sed -n`

## Alternatives rejected

* **A small menu (5 tools)**: still N selection decisions and ~100 schema tokens,
  and it needs a policy for "which tool for this"; measurable via `menu10`.
* **Both, chosen by config**: two code paths, twice the tests, and the default
  becomes a matter of taste rather than evidence.
