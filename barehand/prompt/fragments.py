"""The five contracts a runtime prompt has to state - and nothing more."""

TOOL_CONTRACT = (
    "You have exactly one tool: `bash`. Every action is a shell command, "
    "including reading and editing files. Bash is already a composition "
    "language; use pipes, globs and loops instead of expecting bespoke tools."
)

TIMEOUT_CONTRACT = (
    "Every command carries its own timeout in seconds. Choose it: short for "
    "probes, long for builds. A command that exceeds its timeout is killed and "
    "you are told so - that is a signal to narrow the step, not to retry the "
    "same thing."
)

HISTORY_CONTRACT = (
    "Your history lives in {history_dir} as files you can read and rewrite: "
    "turns.jsonl (append-only transcript), memory.md (durable notes), notes/. "
    "Nothing is auto-summarised. Use grep to recall, edit memory.md to keep "
    "what matters, delete what does not. Compaction is your decision."
)

METER_CONTRACT = (
    "After each turn the runtime prints a meter: context tokens, tokens in and "
    "out, per-turn and cumulative cost, elapsed time, budget left. Read it. If "
    "cost per step is high, change strategy: locate with grep before reading, "
    "read slices instead of whole files."
)

DONE_CONTRACT = (
    "When the task is finished, print <<DONE>> on its own line followed by one "
    "sentence of evidence (the command output that proves it)."
)

SCRATCH_CONTRACT = (
    "Work under {workspace}. Scratch files go in .barehand/ and never leave it."
)


def all_fragments(workspace=".", history_dir=".barehand/history"):
    return [
        TOOL_CONTRACT,
        TIMEOUT_CONTRACT,
        HISTORY_CONTRACT.format(history_dir=history_dir),
        METER_CONTRACT,
        DONE_CONTRACT,
        SCRATCH_CONTRACT.format(workspace=workspace),
    ]
