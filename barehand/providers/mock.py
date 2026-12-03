"""A deterministic stand-in for the model.

Why a mock instead of a real endpoint:
  * the harness comparison has to run in CI, offline, for zero dollars
  * a fixed seed makes every claim reproducible (`replay` re-derives decisions)
  * it isolates *harness* overhead from model quality - the only thing a
    harness A/B is allowed to claim

Honesty note, stated in the docs as well: the mock's success probability is a
*modelled* function of harness properties (tool-menu size, prompt length,
timeout regime, compaction).  The numbers demonstrate the mechanism; they are
not a benchmark of any real model.
"""
from ..core.hashx import roll01
from ..core.text import estimate_tokens
from ..core.types import Completion, ToolCall, Usage
from .base import Provider


class MockProvider(Provider):
    name = "mock"

    def __init__(self, skill=0.92, seed=7, verbose=False):
        self.base_skill = float(skill)
        self.seed = int(seed)
        self.verbose = verbose

    def effective_skill(self, harness):
        penalty = float(harness.get("capability_penalty", 0.0))
        return max(0.0, min(1.0, self.base_skill * (1.0 - penalty)))

    def complete(self, request):
        steps = (request.task_spec or {}).get("steps") or []
        index = max(0, request.turn_index - 1)
        skill = self.effective_skill(request.harness or {})
        if index >= len(steps):
            return self._done(request)
        step = steps[index]
        pick = roll01(self.seed, request.run_key, "step", index)
        if pick < skill:
            choice = "good"
        else:
            second = roll01(self.seed, request.run_key, "fallback", index)
            choice = "bad" if second < 0.6 or "wrong" not in step else "wrong"
        # Waste is the *cost* channel, deliberately orthogonal to correctness.
        # The `bad` command produces the identical artifact at a higher token
        # price, so an ablation can move cost without moving the solve rate.
        # Without a per-turn meter the model never sees the price of its own
        # reading, so it starts by dumping the whole file once.  Modelled as a
        # single unforced read on the first step: one decision, priced or not.
        waste_prob = float((request.harness or {}).get("waste_prob", 0.10))
        if index == 0 and choice == "good" and step.get("bad"):
            if roll01(self.seed, request.run_key, "waste", index) < waste_prob:
                choice = "bad"
        command = step.get(choice) or step.get("good") or "true"
        timeout = self._timeout(step, choice, request.harness or {})
        narration = self._narrate(step, choice, request)
        text = narration + "\n\nRUN: " + command
        if timeout:
            text += " [timeout=%d]" % timeout
        usage = Usage(prompt_tokens=max(1, request.context_tokens),
                      completion_tokens=estimate_tokens(text))
        return Completion(text=text, tool_calls=[ToolCall(command=command, timeout=timeout,
                                                         note=choice)], usage=usage)

    def _timeout(self, step, choice, harness):
        regime = harness.get("timeout_regime", "model")
        if regime == "fixed":
            return int(harness.get("fixed_timeout", 30))
        key = "timeout_good" if choice == "good" else "timeout_bad"
        return int(step.get(key) or step.get("timeout_good") or 30)

    def _narrate(self, step, choice, request):
        if not self.verbose:
            return "Next: %s" % step.get("label", "step")
        prefix = {"good": "Proceeding efficiently.", "bad": "Proceeding.", "wrong": "Proceeding."}[choice]
        return "%s Task is: %s. I will now %s." % (prefix, request.task[:80], step.get("label", "act"))

    def _done(self, request):
        evidence = (request.task_spec or {}).get("evidence", "see workspace")
        text = "Work complete. Evidence: %s\n\n<<DONE>> %s" % (evidence, evidence)
        usage = Usage(prompt_tokens=max(1, request.context_tokens),
                      completion_tokens=estimate_tokens(text))
        return Completion(text=text, tool_calls=[], usage=usage, finished=True)

    def describe(self):
        return {"name": self.name, "base_skill": self.base_skill, "seed": self.seed}
