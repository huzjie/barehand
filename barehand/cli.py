"""Command line: run, eval, doctor, prompt, variants, replay, serve, tui, history."""
import argparse
import json
import os
import sys

from .version import __version__, CODENAME


def _load(args):
    from .config.loader import load_config
    overrides = {}
    if getattr(args, "workspace", None):
        overrides.setdefault("run", {})["workspace"] = args.workspace
    if getattr(args, "model", None):
        overrides.setdefault("run", {})["model"] = args.model
    if getattr(args, "max_turns", None):
        overrides.setdefault("run", {})["max_turns"] = args.max_turns
    return load_config(getattr(args, "config", None), overrides=overrides or None)


def cmd_run(args):
    from .agent.session import Session
    from .eval import tasks as task_mod
    from .harness.variants import build_policy
    config = _load(args)
    policy = build_policy(args.variant, config)
    task = None
    if args.task and args.task in task_mod.names():
        task = task_mod.by_name(args.task)
        spec = task_mod.spec(task)
        text = task["goal"]
    else:
        spec = {"goal": args.task or "inspect the workspace", "steps": [], "evidence": "n/a"}
        text = args.task or "inspect the workspace"
    session = Session(task=text, config=config, workspace=args.workspace or config["run"]["workspace"],
                      variant=policy, run_dir=args.run_dir, show_meter=not args.quiet)
    result = session.run(task_spec=spec, max_turns=args.max_turns)
    print("\nstop=%s turns=%d cost=$%.6f digest=%s" % (
        result.stop, len(result.turns), result.cost, result.digest))
    print("run dir: %s" % session.out_dir)
    return 0 if result.stop in ("done", "max_turns") else 1


def cmd_eval(args):
    from .eval.compare import compare, aggregate
    from .eval.report import render, projection
    from .eval.suites import names as suite_names
    config = _load(args)
    variants = [v.strip() for v in (args.variants or "minimal,preset").split(",") if v.strip()]
    task_names = suite_names(args.suite) if not args.tasks else [t.strip() for t in args.tasks.split(",")]
    seeds = tuple(int(s) for s in (args.seeds or "1,2,3").split(","))
    rows = compare(variants, task_names, seeds=seeds, config=config, model=args.model)
    report = render(rows, title="barehand harness comparison") + "\n" + projection(rows)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(report)
        with open(args.out.replace(".md", ".json"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"rows": rows, "aggregate": aggregate(rows)},
                                    ensure_ascii=False, indent=2))
    print(report)
    return 0


def cmd_doctor(args):
    from .doctor import run
    report = run(verbose=True)
    return 0 if report["ok"] else 1


def cmd_prompt(args):
    from .prompt.presets import build_prompt_for
    from .prompt.evaluator import audit_prompt
    from .prompt.runtime_prompt import prompt_stats
    preset = "verbose" if args.variant in ("preset", "verbose") else "minimal"
    text = build_prompt_for(preset, ".", ".barehand/history")
    if args.raw:
        print(text)
        return 0
    stats = prompt_stats(text)
    audit = audit_prompt(text)
    print(text)
    print("\n--- audit ---")
    print(json.dumps({"stats": stats, "audit": audit}, ensure_ascii=False, indent=2))
    return 0


def cmd_variants(args):
    from .harness.variants import compare_table
    from .harness.penalty import compute
    rows = compare_table()
    header = "| variant | tools | prompt words | timeout | editable | compaction | meter | penalty |"
    print(header)
    print("|---|---|---|---|---|---|---|---|")
    for row in rows:
        penalty = compute(tool_count=row["tools"], prompt_words=row["prompt_words"],
                          fixed_timeout=row["timeout"] == "fixed",
                          compaction=row["compaction"] == "threshold")["total"]
        print("| %s | %d | %d | %s | %s | %s | %s | %.2f |" % (
            row["variant"], row["tools"], row["prompt_words"], row["timeout"],
            row["editable"], row["compaction"], row["meter"], penalty))
    return 0


def cmd_replay(args):
    from .replay.player import replay_script
    with open(args.plan, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    plan = data.get("plan", data)
    result = replay_script(plan, task=args.task or "replay", workspace=args.workspace)
    print("replayed %d turns, digest=%s, cost=$%.6f" % (len(result.turns), result.digest, result.cost))
    return 0


def cmd_history(args):
    from .history.store import HistoryStore
    from .history.snapshot import to_markdown
    store = HistoryStore(args.dir)
    stats = store.stats()
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if args.markdown:
        print("\n" + to_markdown(store, title=args.dir))
    return 0


def cmd_serve(args):
    from .server.http import serve
    serve(host=args.host or "127.0.0.1", port=args.port or 8787, config=_load(args))
    return 0


def cmd_tui(args):
    from .tui.app import main as tui_main
    return tui_main(args.dir)


def cmd_bench(args):
    from .eval.compare import compare, aggregate
    from .eval.harness_bench import measure, render as render_bench
    data = measure()
    print(render_bench(data))
    print("")
    print("fixed overhead ratio: %.2fx" % (
        data["preset"]["fixed_overhead"] / max(1.0, data["minimal"]["fixed_overhead"])))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="barehand",
        description="barehand %s (%s) - one shell, your own timeouts, your own history"
                    % (__version__, CODENAME))
    parser.add_argument("--config", default=None, help="path to a YAML config")
    sub = parser.add_subparsers(dest="command")

    run = sub.add_parser("run", help="run one task")
    run.add_argument("task", nargs="?", default=None, help="task name or free text")
    run.add_argument("--variant", default="minimal")
    run.add_argument("--workspace", default=".")
    run.add_argument("--run-dir", dest="run_dir", default=None)
    run.add_argument("--model", default=None)
    run.add_argument("--max-turns", dest="max_turns", type=int, default=None)
    run.add_argument("--quiet", action="store_true")
    run.set_defaults(func=cmd_run)

    ev = sub.add_parser("eval", help="run the harness comparison")
    ev.add_argument("--variants", default="minimal,preset")
    ev.add_argument("--tasks", default=None)
    ev.add_argument("--suite", default="full")
    ev.add_argument("--seeds", default="1,2,3")
    ev.add_argument("--model", default=None)
    ev.add_argument("--out", default=None)
    ev.set_defaults(func=cmd_eval)

    doc = sub.add_parser("doctor", help="self-check")
    doc.set_defaults(func=cmd_doctor)

    pr = sub.add_parser("prompt", help="print the runtime prompt and audit it")
    pr.add_argument("--variant", default="minimal")
    pr.add_argument("--raw", action="store_true")
    pr.set_defaults(func=cmd_prompt)

    vr = sub.add_parser("variants", help="list harness variants")
    vr.set_defaults(func=cmd_variants)

    rp = sub.add_parser("replay", help="replay a recorded plan")
    rp.add_argument("plan")
    rp.add_argument("--task", default=None)
    rp.add_argument("--workspace", default=".")
    rp.set_defaults(func=cmd_replay)

    hi = sub.add_parser("history", help="inspect a run's history directory")
    hi.add_argument("dir")
    hi.add_argument("--markdown", action="store_true")
    hi.set_defaults(func=cmd_history)

    sv = sub.add_parser("serve", help="start the HTTP control plane")
    sv.add_argument("--host", default=None)
    sv.add_argument("--port", type=int, default=None)
    sv.set_defaults(func=cmd_serve)

    tu = sub.add_parser("tui", help="render a run in the terminal")
    tu.add_argument("dir")
    tu.set_defaults(func=cmd_tui)

    be = sub.add_parser("bench", help="measure harness overhead")
    be.set_defaults(func=cmd_bench)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 0
    return args.func(args) or 0
