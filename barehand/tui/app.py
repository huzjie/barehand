"""Interactive inspector: `python -m barehand tui runs/<id>/history`."""
import os
import sys

from ..history.store import HistoryStore
from . import render, keys


def load_run(run_dir):
    history = run_dir
    if os.path.isdir(os.path.join(run_dir, "history")):
        history = os.path.join(run_dir, "history")
    return HistoryStore(history)


def render_run(run_dir, limit=3, show_all=False, color=True):
    store = load_run(run_dir)
    turns = store.turns()
    parts = [render.header("barehand - %s" % store.root, enabled=color),
             render.stats_block(store, enabled=color)]
    prompt_path = os.path.join(os.path.dirname(store.root), "transcript.md")
    if os.path.exists(prompt_path):
        parts.append(render.color("[transcript] %s" % prompt_path, render.DIM, color))
    memory = store.read_memory().strip()
    if memory:
        parts.append(render.color("[memory.md]", render.CYAN, color) + "\n" + render._indent(memory[:1200], color))
    window = turns if show_all else turns[-limit:]
    for turn in window:
        parts.append(render.turn_block(turn, enabled=color))
    if not turns:
        parts.append(render.color("(no turns in this history)", render.DIM, color))
    parts.append(render.color(keys.help_text(), render.DIM, color))
    return "\n\n".join(parts)


def main(run_dir=".", interactive=None):
    store = load_run(run_dir)
    if not os.path.isdir(store.root):
        print("no such run directory: %s" % run_dir)
        return 2
    print(render_run(run_dir, limit=3, color=sys.stdout.isatty()))
    if interactive is None:
        interactive = sys.stdin.isatty()
    if not interactive:
        return 0
    limit = 3
    show_all = False
    while True:
        try:
            key = keys.parse(input("> "))
        except (EOFError, KeyboardInterrupt):
            print("")
            return 0
        if key == "q":
            return 0
        if key == "n":
            limit = min(limit + 1, max(1, store.count()))
        elif key == "p":
            limit = max(1, limit - 1)
        elif key == "a":
            show_all = not show_all
        elif key == "m":
            print(store.read_memory() or "(memory.md is empty)")
            continue
        elif key == "h":
            for op in store.ops():
                print(op)
            continue
        print(render_run(run_dir, limit=limit, show_all=show_all, color=sys.stdout.isatty()))
