# The runtime prompt: 204 words, five contracts

Build it and count:

```bash
python -m barehand prompt --raw | wc -w        # 204
python -m barehand prompt                      # prints the audit as well
```

The prompt describes a *machine*, not a *mind*. It has five contracts and one
constraint:

| contract | what it says | why it must be said |
|---|---|---|
| tool | you have exactly one tool, `bash`, and bash composes | removes selection ambiguity |
| timeout | every command carries its own timeout, you choose it | the model knows what it is running |
| history | your history is a directory you can read and rewrite | memory management is a decision, not a policy |
| meter | after each turn you get tokens, cost, elapsed, budget left | cost becomes an observable |
| done | print `<<DONE>>` and one sentence of evidence | a checkable stop condition |

The one constraint: work under the workspace, scratch goes in `.barehand/`.

## What is deliberately absent

| absent | the usual justification | why it is left out |
|---|---|---|
| numbered workflow | "the model forgets to test" | it pre-empts sequencing, the thing a capable model is best at |
| 20 `always`/`never` rules | "safety" | safety belongs in the sandbox, where it is enforced, not suggested |
| few-shot examples | "consistency" | examples are priors; a capable model already has them, a weak one learns the wrong lesson |
| tool descriptions | "discoverability" | one tool needs no discovery, and 10 schemas cost ~200 tokens per turn |
| a summary of the task | "focus" | the task arrives in the same message; repeating it is pure overhead |

## The audit

`prompt/evaluator.py` scores a prompt on two axes: does it state the five
contracts, and does it avoid prescribing a workflow?

```bash
python examples/10_prompt_audit.py
```

The minimal prompt scores 100/`runtime`; the verbose preset scores
`prescriptive` with a long list of findings (`workflow recipes present: step 1,
step 2, ...`). The audit is used by `doctor`, so a prompt edit that smuggles a
workflow back in fails CI.

## Editing guidance

If you add a sentence, it must describe something the runtime *does* (a file
that exists, a limit that is enforced, a number that is printed). If it
describes something the model *should* do, it belongs in `prompt/policies.py`
as an optional hint, or in the sandbox as an enforced limit - never in the
system prompt.

## Word budget

`PROMPT_WORD_BUDGET = 260` in `version.py`. `doctor` fails above it. The budget
is not about tokens (260 words is ~350 tokens); it is about the discipline of
not turning a runtime description into a procedure manual.
