# FAQ

**Is this a reimplementation of FreeHand?**
No. It is an independent implementation of the same five design decisions, in
Python, so they can be measured and modified. No code was taken from it.

**Why is the model a mock by default?**
Because a harness comparison has to run offline, for free, deterministically.
The mock's skill is a modelled function of harness properties, and every report
says so. Point `provider: openai` at a real endpoint to use a real model.

**Why no `pytest`?**
The suite is `unittest` with 115 tests and no dependencies. `python tests/run_all.py`.

**Why a hand-written YAML parser?**
Because `pyyaml` is the only thing `pip install` would be needed for, and the
config surface is 40 keys. `config/yamlite.py` is 150 lines and has tests for
the subset it supports (no anchors, no block scalars).

**Can I add a second tool?**
Yes - that is the `menu10` variant. Measure it. The point is not that one tool
is always right, it is that the number should be a decision with a number
attached, not a default.

**Does the prompt need `<<DONE>>`?**
It needs *a* checkable stop condition. A marker plus evidence is the cheapest
one that works without a second model call.

**How do I make the model stop earlier?**
Lower `max_turns`, and keep the meter on. The meter is what makes "stop early"
a strategy rather than a coincidence.

**Why does the transcript keep everything?**
Because disk is cheap and context is not. Old turns are clipped in the view, and
the model can grep them back. Deleting is the model's call, logged in `ops.jsonl`.

**Is `blocked` always fatal to a run?**
Yes, by design. One attempt to delete `/` is enough information; the next
attempt may be obfuscated.

**Windows?**
Everything works except process-group kill on timeout (documented in `docs/04`).
`max_wall` is the backstop there.
