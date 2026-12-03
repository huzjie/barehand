"""Parse tool calls out of free-form model text.

Accepted shapes, in priority order:
  1. a JSON object per line:      {"command": "ls", "timeout": 5}
  2. a fenced block:              ```bash ... ```
  3. a shell-prompt line:         $ ls -la
  4. an explicit marker:          RUN: ls -la [timeout=10]

Anything else is treated as narration, not as a call - which is exactly what
the runtime prompt asks for.
"""
import json
import re

from ..core.types import ToolCall

FENCE = re.compile(r"```(?:bash|sh|shell|console)?\s*\n(.*?)```", re.S)
PROMPT_LINE = re.compile(r"^\s*\$\s+(.+)$", re.M)
RUN_LINE = re.compile(r"^\s*RUN:\s*(.+?)(?:\s*\[timeout=(\d+)\])?\s*$", re.M)


def from_json_line(line):
    line = line.strip()
    if not (line.startswith("{") and line.endswith("}")):
        return None
    try:
        data = json.loads(line)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    command = data.get("command") or data.get("cmd")
    if not isinstance(command, str) or not command.strip():
        return None
    return ToolCall(command=command.strip(),
                     timeout=data.get("timeout"),
                     note=str(data.get("note", "")))


def parse_calls(text, allow_multiple=True):
    if not text:
        return []
    calls = []
    for line in text.splitlines():
        call = from_json_line(line)
        if call:
            calls.append(call)
            if not allow_multiple:
                return calls
    if calls:
        return calls
    for block in FENCE.findall(text):
        body = block.strip("\n")
        if body.strip():
            calls.append(ToolCall(command=body, timeout=_timeout_hint(text), note="fenced"))
    if calls and not allow_multiple:
        return calls[:1]
    for match in RUN_LINE.finditer(text):
        calls.append(ToolCall(command=match.group(1).strip(),
                              timeout=int(match.group(2)) if match.group(2) else None,
                              note="run-marker"))
    if not calls:
        for line in PROMPT_LINE.findall(text):
            calls.append(ToolCall(command=line.strip(), note="prompt-line"))
    if not allow_multiple:
        return calls[:1]
    return calls


def _timeout_hint(text):
    match = re.search(r"timeout\s*=\s*(\d+)", text)
    return int(match.group(1)) if match else None


def extract_done(text):
    if not text:
        return None
    marker = text.find("<<DONE>>")
    if marker < 0:
        return None
    tail = text[marker + len("<<DONE>>"):].strip()
    return tail.splitlines()[0].strip() if tail else ""
