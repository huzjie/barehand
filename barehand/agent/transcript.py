"""Persist a run: result.json, transcript.md, trajectory digest."""
import os

from ..core import jsonx
from ..core.hashx import digest_hex
from ..history.turns import render_turn


def trajectory_digest(turns):
    payload = []
    for turn in turns:
        payload.append({
            "i": turn.index,
            "cmd": [c.command for c in turn.calls],
            "to": [c.timeout for c in turn.calls],
            "code": [r.exit_code for r in turn.results],
        })
    return digest_hex(payload)


def write_result(out_dir, result, store=None):
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    jsonx.write(os.path.join(out_dir, "result.json"), {
        "run_id": result.run_id,
        "task": result.task,
        "variant": result.variant,
        "stop": result.stop,
        "cost": result.cost,
        "elapsed": result.elapsed,
        "digest": result.digest,
        "turns": len(result.turns),
        "score": result.score,
        "context_tokens": result.context_tokens,
    })
    write_markdown(out_dir, result, store)
    return out_dir


def write_markdown(out_dir, result, store=None):
    lines = ["# run %s" % result.run_id, "",
             "- variant: `%s`" % result.variant,
             "- task: %s" % result.task,
             "- stop: %s" % result.stop,
             "- turns: %d" % len(result.turns),
             "- cost: $%.6f" % result.cost,
             "- elapsed: %.2fs" % result.elapsed,
             "- digest: `%s`" % result.digest,
             ""]
    for turn in result.turns:
        lines.append(render_turn(turn, result_limit=1500))
        lines.append("")
    path = os.path.join(out_dir, "transcript.md")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    return path
