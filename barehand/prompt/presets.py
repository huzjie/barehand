"""Preset prompts used by the A/B harness comparison.

`minimal` is what ships.  `verbose` is a faithful caricature of mainstream
harnesses: multi-thousand-token workflow prose, a fixed tool menu, fixed
timeouts, threshold compaction.  The comparison isolates *harness overhead*,
not model quality.
"""
from .runtime_prompt import build_runtime_prompt

VERBOSE_HEADER = """# Role
You are an expert autonomous software engineering agent operating inside a
sandboxed Linux container. You must follow the workflow below precisely.

# Operating principles
1. Always begin by restating the user's goal in your own words.
2. Never modify files outside the repository root.
3. Prefer the most specific tool available for each action.
4. Think step by step before every action and narrate your plan.
5. If a command fails, retry with the same command at most three times.
6. Keep your responses concise but always explain your reasoning.
7. Do not ask clarifying questions; make reasonable assumptions.
8. Stop as soon as the acceptance criteria are met.
"""

VERBOSE_TOOLS = """# Tools
- read_file(path, start_line, end_line): read a text file.
- write_file(path, content): create or overwrite a file.
- edit_file(path, old, new): replace one occurrence.
- list_dir(path): list directory entries.
- search_text(pattern, path): regex search.
- run_tests(suite): execute the test suite.
- run_command(cmd, timeout=30): run a shell command.
- git_status(): show changed files.
- git_diff(path): show a diff.
- finish(summary): end the task.
"""

VERBOSE_WORKFLOW = """# Workflow
Step 1: inspect the repository layout with list_dir.
Step 2: locate relevant files with search_text.
Step 3: read each candidate file completely before editing.
Step 4: produce a plan with numbered steps.
Step 5: apply edits with edit_file one hunk at a time.
Step 6: run_tests after every edit.
Step 7: summarise the change and call finish.
"""

VERBOSE_HISTORY = """# Context management
The runtime compacts your conversation when the context reaches 82% of the
window. Compaction replaces older turns with a summary. You cannot edit the
transcript; rely on the summary.
"""

VERBOSE_FOOTER = """# Constraints
- Timeout for every command is fixed at 30 seconds.
- Do not use bash for file editing; use the dedicated tools.
- Answers must be in the same language as the user request.
"""


def build_verbose_prompt(workspace=".", history_dir=".barehand/history"):
    return "\n".join([
        VERBOSE_HEADER,
        VERBOSE_TOOLS,
        VERBOSE_WORKFLOW,
        VERBOSE_HISTORY,
        VERBOSE_FOOTER,
        "Workspace: %s" % workspace,
    ])


PRESETS = {
    "minimal": {
        "prompt": build_runtime_prompt,
        "tools": ["bash"],
        "timeout_mode": "model",
        "compaction": "none",
        "editable_history": True,
        "meter": True,
    },
    "verbose": {
        "prompt": build_verbose_prompt,
        "tools": ["read_file", "write_file", "edit_file", "list_dir", "search_text",
                  "run_tests", "run_command", "git_status", "git_diff", "finish"],
        "timeout_mode": "fixed",
        "compaction": "threshold",
        "editable_history": False,
        "meter": True,
    },
}


def build_prompt_for(preset, workspace=".", history_dir=".barehand/history", include_meter=True):
    if preset == "verbose":
        return PRESETS["verbose"]["prompt"](workspace, history_dir)
    return build_runtime_prompt(workspace, history_dir, include_meter=include_meter)


def preset_spec(name):
    from ..core.errors import ConfigError
    if name not in PRESETS:
        raise ConfigError("unknown prompt preset: %s" % name)
    return dict(PRESETS[name])
