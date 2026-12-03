"""Session: the object that owns the loop and everything the loop touches.

Design rule: the loop holds no policy.  Every decision it makes is read from
the harness policy dict, which is why the same code can run the minimal harness
and the verbose preset without a branch on "which mode are we in".
"""
import os

from ..config.loader import load_config
from ..core import jsonx
from ..core.clock import Timer, now
from ..core.ids import run_id as make_run_id
from ..core.logx import get_logger
from ..core.types import Budget, RunResult, Stop
from ..harness.penalty import compute as compute_penalty
from ..history.store import HistoryStore
from ..history.editable import HistoryEditor
from ..history.view import ContextView
from ..history.compaction import compact
from ..meter.budget import BudgetGuard
from ..meter.cost import CostModel
from ..prompt.runtime_prompt import build_runtime_prompt
from ..prompt.presets import build_verbose_prompt
from ..providers.base import Request
from ..providers.router import build_provider
from ..sandbox.audit import AuditLog
from ..sandbox.limits import from_config as limits_from_config
from ..sandbox.policy import from_config as policy_from_config
from ..sandbox import secrets
from ..tools.registry import ToolRegistry
from ..tools.base import ToolContext
from ..tools import interpreter
from .hooks import HookBus
from .state import RunState
from . import loop as loop_mod
from . import transcript


class Session(object):
    def __init__(self, task="", config=None, workspace=None, variant=None,
                 run_dir=None, provider=None, plan=None, show_meter=None, log=None):
        self.config = config or load_config()
        self.workspace = os.path.abspath(workspace or (self.config.get("run", {}) or {}).get("workspace", "."))
        self.task = task
        self.task_spec = {}
        self.log = log or get_logger("barehand.session", self.config.get("log", {}).get("level", "warn"),
                                     echo=False)
        self.policy = variant or self._variant_from_config()
        self.show_meter = bool(self.config.get("meter", {}).get("show", True)) if show_meter is None else show_meter

        run = self.config.get("run", {})
        self.run_id = make_run_id("run")
        self.out_dir = os.path.abspath(run_dir or os.path.join(run.get("out_dir", "runs"), self.run_id))
        self.store = HistoryStore(os.path.join(self.out_dir, "history"),
                                  editable=bool(self.policy.get("editable_history", True)))
        self.editor = HistoryEditor(self.store)
        self.view = ContextView(self.store,
                                view_turns=int(self.policy.get("view_turns", 8)),
                                pin_last=int(self.policy.get("pin_last", 2)))
        self.budget = Budget(max_turns=int(run.get("max_turns", 40)),
                             max_cost=float(run.get("max_cost", 2.0)),
                             max_context=int(run.get("max_context", 200000)),
                             max_wall=float(run.get("max_wall", 900.0)))
        self.guard = BudgetGuard(self.budget)
        self.cost_model = CostModel(run.get("model", "mock-minimal"),
                                    (self.config.get("meter", {}) or {}).get("pricing"))
        self.limits = limits_from_config(self.config)
        self.policy_obj = policy_from_config(self.config, self.workspace)
        self.audit = AuditLog(os.path.join(self.out_dir, "audit.jsonl"), run_id=self.run_id,
                              echo=bool((self.config.get("log", {}) or {}).get("audit_echo", False)))
        self.hooks = HookBus()
        self.timer = Timer()
        self.state = RunState(run_id=self.run_id, task=task, started=now())
        self.provider = provider or build_provider(self.config, plan=plan)

        env = secrets.scrub_env(os.environ, self.policy_obj.scrub_env)
        env["BAREHAND_RUN_ID"] = self.run_id
        env["BAREHAND_WORKSPACE"] = self.workspace
        self.tool_ctx = ToolContext(
            workspace=self.workspace,
            policy=self.policy_obj,
            audit=self.audit,
            max_output=int((self.config.get("tools", {}) or {}).get("max_output", 12000)),
            default_timeout=int((self.config.get("tools", {}) or {}).get("default_timeout", 30)),
            max_timeout=int((self.config.get("tools", {}) or {}).get("max_timeout", 600)),
            env=env,
            run_id=self.run_id,
        )
        self.registry = ToolRegistry(
            mode=self.policy.get("tools_mode", "single"),
            shell=(self.config.get("tools", {}) or {}).get("shell", "bash"),
            menu_names=(self.config.get("tools", {}) or {}).get("menu", ["bash"]),
        )
        self.system_prompt = self._build_system_prompt()
        self._install_default_hooks()

    # -- setup
    def _variant_from_config(self):
        from ..harness.variants import build_policy
        name = (self.config.get("prompt", {}) or {}).get("preset", "minimal")
        name = {"minimal": "minimal", "verbose": "preset"}.get(name, "minimal")
        return build_policy(name, self.config)

    def _build_system_prompt(self):
        history_dir = os.path.join(".barehand", "history")
        if self.policy.get("prompt_preset") == "verbose":
            base = build_verbose_prompt(".", history_dir)
            base += "\n\n# Tools\n" + self.registry.describe() + "\n"
            return base
        return build_runtime_prompt(".", history_dir,
                                    include_meter=bool(self.policy.get("meter", True)))

    def _install_default_hooks(self):
        from ..obs.events import EventSink
        self.events = EventSink(os.path.join(self.out_dir, "events.jsonl"))
        self.hooks.on("turn", lambda **kw: self.events.turn(kw.get("turn"), kw.get("reading"),
                                                           kw.get("reason")))

    # -- request shaping
    def build_request(self, context, context_tokens, turn_index):
        penalty = compute_penalty(
            tool_count=int(self.policy.get("tool_count", 1)),
            prompt_words=int(self.policy.get("prompt_words", 204)),
            fixed_timeout=self.policy.get("timeout_regime") == "fixed",
            compaction=self.policy.get("compaction") == "threshold",
        )
        harness = dict(self.policy)
        harness["capability_penalty"] = penalty["total"]
        harness["penalty_terms"] = penalty["terms"]
        harness["waste_prob"] = 0.10 if self.policy.get("meter", True) else 0.90
        return Request(
            context=context,
            task=self.task,
            task_spec=self.task_spec,
            turn_index=turn_index,
            context_tokens=context_tokens,
            harness=harness,
            run_key=self.paired_key(),
            messages=[{"role": "user", "content": context}],
            budget_hint=self.guard.remaining(self.state.readings[-1]).__repr__()
            if self.state.readings else "",
        )

    # -- execution
    def execute(self, calls):
        self.hooks.emit("before_tool", calls=calls)
        results = interpreter.run_batch(self.registry, calls, self.tool_ctx)
        self.hooks.emit("after_tool", results=results)
        return results

    def persist_turn(self, turn):
        """Results are attached after the append; rewrite that last row."""
        self.store.replace_last(turn)

    def auto_maintain(self, turn, results):
        if self.policy.get("compaction") == "threshold":
            return
        if turn.index == 1:
            self.editor.note("- task: %s" % self.task[:200])
        if results and any(r.blocked for r in results):
            self.editor.note("- blocked: %s" % interpreter.blocked_reason(results)[:200])

    def emit_meter(self, reading):
        line = reading.line()
        self.log.info(line)
        if self.show_meter:
            print(line)
        self.events.meter(reading) if hasattr(self, "events") else None

    def paired_key(self):
        """Key for paired comparisons: task + seed, never the run id.

        Two harness variants run with the same key draw the *same* random
        numbers per step, so a score difference is attributable to the harness
        rather than to a different sample path.
        """
        name = (self.task_spec or {}).get("name") or (self.task or "task")[:40]
        seed = int((self.config.get("run", {}) or {}).get("seed", 7))
        return "%s:%d" % (name, seed)

    def task_kind_hint(self):
        return (self.task_spec or {}).get("kind", "")

    # -- main entry
    def run(self, task_spec=None, max_turns=None):
        if task_spec:
            self.task_spec = task_spec
            self.task = task_spec.get("goal", self.task)
        if max_turns:
            self.budget.max_turns = int(max_turns)
        reason = None
        try:
            while reason is None:
                reason = loop_mod.one_turn(self, self.provider)
        except KeyboardInterrupt:
            reason = Stop.ABORTED
        except Exception as exc:  # noqa: BLE001 - a runtime must report, not crash silently
            self.log.error("run failed: %s" % exc)
            self.state.extra["error"] = str(exc)
            reason = Stop.ERROR
        self.state.finish(reason)
        return self.result()

    def result(self):
        digest = transcript.trajectory_digest(self.state.turns)
        elapsed = self.timer.elapsed()
        result = RunResult(
            run_id=self.run_id,
            task=self.task,
            variant=self.policy.get("name", "minimal"),
            stop=self.state.stop or Stop.DONE,
            turns=list(self.state.turns),
            cost=round(self.cost_model.cumulative, 8),
            elapsed=round(elapsed, 4),
            digest=digest,
            context_tokens=self.state.context_tokens,
        )
        transcript.write_result(self.out_dir, result, self.store)
        return result

    # -- convenience
    def clip_context(self):
        """Apply threshold compaction when the variant asks for it."""
        if self.policy.get("compaction") != "threshold":
            return None
        turns = self.store.turns()
        tokens = self.state.context_tokens
        if tokens < int(self.budget.max_context * 0.82):
            return None
        compacted, stats = compact(turns, keep_last=2)
        return stats


def run_session(task, task_spec=None, config=None, workspace=None, variant=None,
                provider=None, plan=None, run_dir=None, show_meter=None):
    session = Session(task=task, config=config, workspace=workspace, variant=variant,
                      provider=provider, plan=plan, run_dir=run_dir, show_meter=show_meter)
    return session.run(task_spec=task_spec)
