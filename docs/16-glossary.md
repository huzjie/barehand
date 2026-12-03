# Glossary

**harness** - everything around the model: prompt, tools, loop, limits, memory.

**runtime prompt** - the system prompt that describes the machine. Ours is 204
words and states five contracts.

**preset** - a harness that decides strategy up front: long prompt, fixed tool
menu, fixed timeout, threshold compaction.

**capability penalty** - a modelled reduction in step success attributable to
harness properties. Used by the mock; documented as a model, not a measurement.

**meter** - the per-turn line in the context: context tokens, tokens in/out,
turn cost, cumulative cost, elapsed, budget left.

**compaction** - replacing old turns with a generated summary at a threshold.
Lossy and irreversible.

**clipping** - rendering old turns with a smaller observation limit, keeping the
bytes on disk. Deterministic and reversible.

**paired key** - `task:seed`; the input to every mock decision, so two variants
draw the same numbers.

**trajectory digest** - a hash over commands, timeouts and exit codes; equal
digests mean the same decisions produced the same outcomes.

**ablation** - changing one harness axis at a time, everything else pinned.

**stalled** - three identical commands in a row; a stop reason.

**blocked** - the sandbox refused a command; also a stop reason.

**penalty terms** - tool ambiguity, prompt dilution, fixed timeout, compaction
loss. Four hypotheses, four coefficients, all in `harness/penalty.py`.
