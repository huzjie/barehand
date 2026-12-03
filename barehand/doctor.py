"""Self-check: twelve assertions that the runtime actually works here.

`doctor` is the contract with the user: if it passes, the project runs.
"""
import os
import shutil
import sys
import tempfile

from .core.types import Completion, ToolCall, Usage
from .history.store import HistoryStore
from .meter.pricing import price_for
from .prompt.runtime_prompt import build_runtime_prompt, prompt_stats
from .prompt.evaluator import audit_prompt
from .sandbox.policy import SandboxPolicy
from .sandbox import profile as sandbox_profile
from .tools.shell import ShellTool
from .tools.base import ToolContext


class Check(object):
    def __init__(self, name, ok, detail=""):
        self.name = name
        self.ok = ok
        self.detail = detail

    def line(self):
        mark = "PASS" if self.ok else "FAIL"
        return "[%s] %-34s %s" % (mark, self.name, self.detail)


def check_python():
    version = sys.version_info
    return Check("python >= 3.8", version >= (3, 8), "%d.%d.%d" % version[:3])


def check_shell():
    shell = shutil.which("bash")
    if not shell:
        return Check("bash available", False, "no bash on PATH")
    tool = ShellTool()
    ctx = ToolContext(workspace=os.getcwd(), dry_run=False, executor=None,
                      env=dict(os.environ), default_timeout=10, max_timeout=30)
    result = tool.run(ToolCall(command="echo barehand-ok", timeout=5), ctx)
    ok = result.ok and "barehand-ok" in result.stdout
    return Check("bash available", ok, result.stdout.strip()[:40] or result.stderr[:40])


def check_prompt():
    prompt = build_runtime_prompt(".", ".barehand/history")
    stats = prompt_stats(prompt)
    audit = audit_prompt(prompt)
    ok = stats["within_budget"] and audit["verdict"] == "runtime"
    return Check("runtime prompt within budget", ok,
                 "%d words, verdict=%s" % (stats["words"], audit["verdict"]))


def check_prompt_has_contracts():
    audit = audit_prompt(build_runtime_prompt(".", ".barehand/history"))
    ok = not audit["missing"]
    return Check("five contracts present", ok, ",".join(sorted(audit["contracts"])))


def check_sandbox_denylist():
    policy = SandboxPolicy(workspace=".", allow_write=["."], deny_network=True)
    try:
        policy.check_command("rm -rf /")
        return Check("sandbox blocks rm -rf /", False, "not blocked")
    except Exception as exc:
        return Check("sandbox blocks rm -rf /", True, getattr(exc, "code", "blocked"))


def check_sandbox_network():
    policy = SandboxPolicy(workspace=".", allow_write=["."], deny_network=True)
    try:
        policy.check_command("curl https://example.com")
        return Check("sandbox blocks network", False, "not blocked")
    except Exception as exc:
        return Check("sandbox blocks network", True, getattr(exc, "code", "blocked"))


def check_sandbox_allows_normal():
    policy = SandboxPolicy(workspace=".", allow_write=["."], deny_network=True)
    try:
        policy.check_command("ls -la && grep -rn token . | head -5")
        return Check("sandbox allows read-only work", True, "ls/grep pass")
    except Exception as exc:
        return Check("sandbox allows read-only work", False, str(exc))


def check_history_roundtrip():
    root = tempfile.mkdtemp(prefix="barehand-doctor-")
    try:
        store = HistoryStore(root)
        from .core.types import Turn
        store.append(Turn(index=1, text="hello"))
        store.append_memory("- a note")
        turns = store.turns()
        ok = len(turns) == 1 and stores_memory(store)
        return Check("history append/read", ok, "%d turn(s)" % len(turns))
    finally:
        shutil.rmtree(root, ignore_errors=True)


def stores_memory(store):
    return "a note" in store.read_memory()


def check_history_editable():
    root = tempfile.mkdtemp(prefix="barehand-doctor-")
    try:
        from .history.editable import HistoryEditor
        from .core.types import Turn
        store = HistoryStore(root)
        for i in range(3):
            store.append(Turn(index=i + 1, text="t%d" % i))
        editor = HistoryEditor(store)
        dropped = editor.drop([1])
        ok = dropped == 1 and len(store.turns()) == 2
        return Check("history editable (drop)", ok, "dropped %d" % dropped)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def check_pricing():
    price = price_for("claude-opus-5.5")
    ok = price["in"] > 0 and price["out"] > 0
    return Check("pricing table", ok, "opus in=$%.2f out=$%.2f" % (price["in"], price["out"]))


def check_compaction_loss():
    from .history.compaction import compact
    from .core.types import Turn
    turns = [Turn(index=i, text="line " * 40) for i in range(1, 11)]
    _, stats = compact(turns, keep_last=2)
    ok = stats["retained"] < 1.0
    return Check("compaction is measurably lossy", ok, "retained=%.2f" % stats["retained"])


def check_penalty():
    from .harness.penalty import compute
    minimal = compute(tool_count=1, prompt_words=204)
    preset = compute(tool_count=10, prompt_words=950, fixed_timeout=True, compaction=True)
    ok = minimal["total"] == 0.0 and preset["total"] > 0.2
    return Check("penalty model", ok, "minimal=%.2f preset=%.2f" % (
        minimal["total"], preset["total"]))


def check_mock_determinism():
    from .providers.mock import MockProvider
    from .providers.base import Request
    from .eval import tasks as task_mod
    task = task_mod.by_name("triage")
    spec = task_mod.spec(task)
    provider = MockProvider(skill=0.9, seed=11)
    req = Request(task_spec=spec, turn_index=1, context="ctx", context_tokens=100,
                  harness={"capability_penalty": 0.0}, run_key="same")
    a = provider.complete(req)
    b = provider.complete(req)
    ok = a.tool_calls[0].command == b.tool_calls[0].command
    return Check("mock is deterministic", ok, a.tool_calls[0].command[:36])


def check_end_to_end():
    from .eval.runner import run_task
    from .harness.variants import build_policy
    from .eval import tasks as task_mod
    task = task_mod.by_name("patch")
    policy = build_policy("minimal")
    row = run_task(task, policy, seed=1)
    ok = row["score"] >= 1.0 and row["turns"] >= 2
    return Check("end-to-end task run", ok,
                 "score=%.2f turns=%d cost=$%.5f" % (row["score"], row["turns"], row["cost"]))


CHECKS = [
    check_python,
    check_shell,
    check_prompt,
    check_prompt_has_contracts,
    check_sandbox_denylist,
    check_sandbox_network,
    check_sandbox_allows_normal,
    check_history_roundtrip,
    check_history_editable,
    check_pricing,
    check_compaction_loss,
    check_penalty,
    check_mock_determinism,
    check_end_to_end,
]


def run(verbose=True):
    results = []
    for fn in CHECKS:
        try:
            results.append(fn())
        except Exception as exc:  # noqa: BLE001
            results.append(Check(fn.__name__.replace("check_", ""), False, "exception: %s" % exc))
    passed = sum(1 for c in results if c.ok)
    if verbose:
        for check in results:
            print(check.line())
        print("\n%d/%d checks passed" % (passed, len(results)))
    return {"passed": passed, "total": len(results), "results": results,
            "ok": passed == len(results)}
