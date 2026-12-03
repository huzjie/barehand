# Changelog

## 1.0.0 - 2026-12-03

First release: a runnable reconstruction of the minimal-harness design.

### Runtime
* single `bash` tool with model-chosen per-command timeouts
* 204-word runtime prompt stating five contracts, audited in CI
* self-editable history (`turns.jsonl`, `memory.md`, `notes/`, `ops.jsonl`)
* per-turn cost meter with budget guard (turns, cost, wall clock)
* sandbox: 19 deny patterns, path containment, env scrubbing, audit log
* stop conditions: `done`, `blocked`, `max_turns`, `max_cost`, `max_wall`, `stalled`

### Evaluation
* six-task offline suite with real fixtures and weighted verifiers
* six harness variants and a per-axis ablation
* paired sampling (`task:seed`) so variants draw the same decisions
* markdown + JSON report with cost-per-solve projection

### Tooling
* stdlib HTTP control plane (`/health`, `/v1/spec`, `/v1/run`, `/metrics`, SSE)
* terminal inspector and a single-file web dashboard
* record / replay / digest / diff
* 115 unit tests, 14 examples, 10 configs, 8 recipes, 5 ADRs
* Docker, compose, k8s manifests, Helm chart, three CI workflows

### Notes
* zero runtime dependencies, Python 3.9+
* process-group kill on timeout is POSIX-only (documented in `docs/04`)
