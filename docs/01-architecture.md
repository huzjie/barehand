# Architecture

```
                       ┌─────────────── session (agent/session.py) ───────────────┐
 config/*.yaml ──load──▶  policy  ──▶  prompt build  ──▶  context view          │
                                              │                                 │
                                        provider.complete(request)              │
                                              │                                 │
                                     Completion(text, tool_calls, usage)        │
                                              │                                 │
                          ┌───────────────────┴──────────────────┐              │
                    tools/parser.parse_calls              meter/cost             │
                          │                                        │            │
                    sandbox/policy.check_command                   │            │
                          │                                        │            │
                    tools/shell.run (bash, timeout, truncate)       │            │
                          │                                        │            │
                    history/store.append ◀──── turn ────▶ meter reading emitted  │
                          │                                                      │
                    stop decision (agent/stop.py)                                │
                       └────────────────────────────────────────────────────────┘
```

## Module map

| package | responsibility | entry points |
|---|---|---|
| `core/` | types, errors, token estimation, stable hashing, json, paths | `types.Turn`, `hashx.roll01` |
| `config/` | a 150-line YAML subset parser, typed loader, env interpolation | `load_config` |
| `prompt/` | runtime prompt, presets, audit, hints | `build_runtime_prompt`, `audit_prompt` |
| `tools/` | one real tool (bash), timeout resolution, call parsing, named-tool adapters | `ShellTool`, `parse_calls` |
| `sandbox/` | deny patterns, path containment, env scrubbing, audit log, profiles | `SandboxPolicy` |
| `history/` | on-disk transcript, editing ops, context assembly, compaction | `HistoryStore`, `HistoryEditor` |
| `meter/` | pricing, cost, budget guard, ledger, projection | `CostModel`, `BudgetGuard` |
| `providers/` | mock, scripted, OpenAI-compatible, echo | `MockProvider` |
| `agent/` | the loop, stops, hooks, transcript, state | `Session.run` |
| `harness/` | variant definitions, penalty model, ablation | `build_policy` |
| `eval/` | six tasks, fixtures, verifiers, runner, comparison, report | `run_task`, `compare` |
| `replay/` | recorder, player, digests, diff | `replay_script` |
| `server/` | stdlib HTTP control plane + SSE | `serve` |
| `tui/`, `web/` | terminal inspector, single-file dashboard | `main`, `INDEX_HTML` |

## One turn, in order

1. `ContextView.build()` assembles: system prompt → `memory.md` → optional hints
   → transcript (recent turns at full detail, older ones clipped) → last meter line.
2. `Session.build_request()` attaches the harness policy *and* its capability
   penalty, so a provider can reason about the harness it is running under.
3. `provider.complete()` returns text, calls and usage.
4. `tools/parser.parse_calls()` extracts calls from `RUN:` markers, JSON lines or
   fenced blocks; narration is not a call.
5. Each call: static guard → sandbox policy → timeout resolution → `bash -lc`
   → head/tail truncation → `ToolResult`.
6. The turn is persisted to `turns.jsonl` (results are written after execution,
   via `store.replace_last`).
7. The meter computes cost, emits one line, and the budget guard decides whether
   to stop (`max_turns`, `max_cost`, `max_wall`, `stalled`, `blocked`, `done`).

## The rule that keeps this small

**The loop holds no policy.** Every branch it takes - which prompt, how many
tools, who owns the timeout, whether history is editable, whether the meter is
shown - is a field in a dict. That is why the same code runs the minimal
harness and the verbose preset without a mode switch, and why an ablation is a
one-line change instead of a fork.
