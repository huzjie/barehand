"""Named-tool adapters: how a preset harness maps its 10 tools onto bash.

This exists so the A/B comparison is real rather than rhetorical: the verbose
variant is executable, and its indirection has a measurable cost (extra prompt
tokens per tool spec, plus a translation step the model has to get right).
"""
import json

from ..core.types import ToolCall

MENU = {
    "read_file": {"args": ["path", "start_line", "end_line"],
                  "shell": "sed -n '{start_line},{end_line}p' {path}"},
    "write_file": {"args": ["path", "content"],
                   "shell": "printf '%s' {content} > {path}"},
    "edit_file": {"args": ["path", "old", "new"],
                  "shell": "python -c \"import sys,io;p=io.open({path},encoding='utf-8');t=p.read();p.close();io.open({path},'w',encoding='utf-8').write(t.replace({old},{new},1))\""},
    "list_dir": {"args": ["path"], "shell": "ls -la {path}"},
    "search_text": {"args": ["pattern", "path"], "shell": "grep -rn {pattern} {path}"},
    "run_tests": {"args": ["suite"], "shell": "python -m unittest discover -s {suite} 2>&1 | tail -20"},
    "run_command": {"args": ["cmd", "timeout"], "shell": "{cmd}"},
    "git_status": {"args": [], "shell": "git status --porcelain"},
    "git_diff": {"args": ["path"], "shell": "git diff -- {path}"},
    "finish": {"args": ["summary"], "shell": "echo '<<DONE>>' {summary}"},
}

SPEC_TOKENS = 0
for _name, _spec in MENU.items():
    # 18 tokens is the observed average for a one-line tool spec in a JSON schema
    SPEC_TOKENS += 18 + 6 * len(_spec["args"])


def adapt(name, args):
    if name not in MENU:
        raise KeyError("unknown tool %r" % name)
    spec = MENU[name]
    values = {}
    for key in spec["args"]:
        values[key] = _quote(str(args.get(key, "")).replace("{", "{{").replace("}", "}}"))
    try:
        command = spec["shell"].format(**values)
    except Exception:
        command = spec["shell"]
    return ToolCall(command=command, timeout=args.get("timeout"), note="menu:%s" % name)


def _quote(value):
    if value == "":
        return "''"
    if all(ch.isalnum() or ch in "._-/=" for ch in value):
        return value
    return "'" + value.replace("'", "'\\''") + "'"


def menu_tokens():
    return SPEC_TOKENS


def render_menu():
    lines = []
    for name, spec in MENU.items():
        args = ", ".join(spec["args"]) or "(none)"
        lines.append("- %s(%s)" % (name, args))
    return "\n".join(lines)
