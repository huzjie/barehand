"""Run one task under one harness policy.

The model is the deterministic mock; the price table is real.  So the *tokens*
are a faithful measure of what this harness assembled, and the *dollars* are
what those tokens would cost at list price.
"""
import copy
import os
import shutil
import tempfile

from ..agent.session import Session
from ..config.loader import load_config
from . import fixtures, tasks as task_mod, verifiers

DEFAULT_MODEL = "claude-opus-5.5"


def prepare_config(config=None, seed=1, model=None, max_turns=12):
    cfg = copy.deepcopy(config or load_config())
    cfg.setdefault("run", {})
    cfg["run"].update({
        "provider": "mock",
        "model": model or DEFAULT_MODEL,
        "seed": int(seed),
        "max_turns": int(max_turns),
        "max_cost": 5.0,
        "max_wall": 300.0,
    })
    cfg.setdefault("meter", {})["show"] = False
    cfg.setdefault("log", {})["level"] = "error"
    return cfg


def run_task(task, policy, seed=1, config=None, keep=False, model=None, root=None):
    workspace = root or tempfile.mkdtemp(prefix="barehand-eval-")
    fixtures.create(task["fixture"], workspace)
    cfg = prepare_config(config, seed=seed, model=model)
    spec = task_mod.spec(task)
    session = Session(task=task["goal"], config=cfg, workspace=workspace,
                      variant=policy, run_dir=os.path.join(workspace, ".barehand", "runs"),
                      show_meter=False)
    result = session.run(task_spec=spec)
    verification = verifiers.run(task["verify"], workspace)
    usage = {"prompt": 0, "completion": 0}
    for turn in result.turns:
        usage["prompt"] += turn.usage.prompt_tokens
        usage["completion"] += turn.usage.completion_tokens
    row = {
        "task": task["name"],
        "variant": policy.get("name", "minimal"),
        "seed": seed,
        "run_id": result.run_id,
        "score": verification["score"],
        "passed": verification["passed"],
        "checks": verification["checks"],
        "evidence": verification["evidence"],
        "stop": result.stop,
        "turns": len(result.turns),
        "cost": result.cost,
        "tokens": usage["prompt"] + usage["completion"],
        "prompt_tokens": usage["prompt"],
        "completion_tokens": usage["completion"],
        "context_peak": result.context_tokens,
        "digest": result.digest,
        "elapsed": result.elapsed,
        "penalty": session.policy.get("capability_penalty"),
    }
    if keep:
        row["workspace"] = workspace
    else:
        shutil.rmtree(workspace, ignore_errors=True)
    return row
