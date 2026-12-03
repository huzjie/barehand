# Why a harness should get out of the way

Microsoft Research open-sourced **FreeHand** in December 2026: an MIT agent
harness with a ~200-word runtime prompt, a single `bash` tool, model-chosen
per-command timeouts, a self-edited history, and a per-turn cost meter. Its
reported result: on five benchmark suites and three frontier model families it
beat Codex, Claude Code and Gemini CLI in all eleven tested settings - higher
scores, lower cost - while weaker models still preferred the presets.

This project is an independent, runnable reconstruction of that design. It is
not a wrapper around FreeHand; it is a zero-dependency Python runtime that
implements the same five decisions so you can measure them yourself.

## The claim, stated precisely

Mainstream harnesses front-load choices:

| decision | preset | minimal |
|---|---|---|
| system prompt | 2k-6k tokens of workflow prose | ~200 words describing the machine |
| tools | 10-30 named tools with JSON schemas | one `bash` |
| timeouts | one value, chosen once | per command, chosen by the model |
| history | summarised when a threshold fires | a directory the model can edit |
| cost | a dashboard for humans | a line in the context, per turn |

The argument is not "tools are bad". It is that **presets are a crutch early in
a capability curve and a cage later**. A 200-word prompt that says "you have a
shell, here is your meter" leaves sequencing, tool composition and memory
management to the component that is actually good at them.

## What we can and cannot show

We can show, reproducibly and offline:

* the prompt is 204 words and states exactly five contracts (`docs/02`)
* a single tool removes N-1 selection decisions and the schema tokens that describe them
* a per-command timeout lets a 300 s build finish and a hung probe die (`docs/04`)
* editable history is reversible; threshold compaction is not, and its loss is measurable (`docs/05`)
* a meter in the context changes strategy; a meter in a dashboard does not (`docs/06`)

We cannot show, and do not claim: that these choices beat a specific commercial
harness on a specific model. That requires the real models and the real suites.
The comparison in `benchmarks/` uses a deterministic mock model with a modelled
capability penalty - it isolates *harness overhead*, which is the only thing a
harness A/B is entitled to claim. See `docs/10-benchmark.md` for the caveat in
full, and `docs/13-failure-modes.md` for what breaks in practice.

## Who this is for

Engineers who ship agents and suspect the harness is doing more harm than
good; platform teams who need to bound cost and blast radius without adding
another framework; and anyone who wants to read 6k lines of Python instead of
a product's documentation to find out what "context management" actually means.
