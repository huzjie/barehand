"""Export a run as a single markdown file, plus a digest of what happened."""
import os

from ..core import jsonx
from ..core.hashx import digest_hex
from .turns import render_turn


def to_markdown(store, title="run"):
    lines = ["# %s" % title, "", "## memory.md", "", store.read_memory().strip() or "_(empty)_", ""]
    for turn in store.turns():
        lines.append(render_turn(turn, result_limit=2000))
        lines.append("")
    ops = store.ops()
    if ops:
        lines.append("## history operations")
        lines.append("")
        for op in ops:
            lines.append("- %s %s" % (op.get("op"), jsonx.dumps(op.get("detail", {}))))
    return "\n".join(lines)


def write(store, path, title="run"):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    body = to_markdown(store, title)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(body)
    return {"path": path, "chars": len(body), "digest": digest_hex(body, 12)}


def digest_of(store):
    return digest_hex([t.to_dict() for t in store.turns()])
