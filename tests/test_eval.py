import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.eval import tasks as task_mod, verifiers, fixtures
from barehand.eval.runner import run_task
from barehand.eval.compare import aggregate, deltas
from barehand.eval.scoring import pareto
from barehand.eval.harness_bench import measure
from barehand.harness.variants import build_policy, VARIANTS, build_policy as bp
from barehand.harness.penalty import compute
from barehand.harness.ablation import single_axis


class TestTasks(unittest.TestCase):
    def test_six_tasks(self):
        self.assertEqual(len(task_mod.names()), 6)

    def test_every_task_has_good_bad_and_verifier(self):
        for task in task_mod.TASKS:
            self.assertIn(task["verify"], verifiers.VERIFIERS)
            self.assertIn(task["fixture"], fixtures.BUILDERS)
            for step in task["steps"]:
                self.assertIn("good", step)
                self.assertIn("bad", step)

    def test_unknown_lookup(self):
        with self.assertRaises(KeyError):
            task_mod.by_name("nope")


class TestRunner(unittest.TestCase):
    def test_one_task_scores(self):
        row = run_task(task_mod.by_name("patch"), build_policy("minimal"), seed=1)
        self.assertGreaterEqual(row["score"], 0.5)
        self.assertGreater(row["tokens"], 0)
        self.assertGreater(row["turns"], 0)

    def test_paired_seed_is_reproducible(self):
        a = run_task(task_mod.by_name("patch"), build_policy("minimal"), seed=5)
        b = run_task(task_mod.by_name("patch"), build_policy("minimal"), seed=5)
        self.assertEqual(a["digest"], b["digest"])
        self.assertEqual(a["score"], b["score"])


class TestHarness(unittest.TestCase):
    def test_minimal_has_no_penalty(self):
        self.assertEqual(compute(tool_count=1, prompt_words=204)["total"], 0.0)

    def test_preset_penalty_is_large(self):
        self.assertGreater(compute(tool_count=10, prompt_words=950, fixed_timeout=True,
                                   compaction=True)["total"], 0.3)

    def test_variants_present(self):
        for name in ("minimal", "preset", "no_meter", "no_editable_history"):
            self.assertIn(name, VARIANTS)

    def test_ablation_axes(self):
        for axis in ("tools", "prompt", "timeout", "history", "meter"):
            specs = single_axis(axis)
            self.assertEqual(len(specs), 2)
            names = {s["name"] for s in specs}
            self.assertEqual(len(names), 2)

    def test_policy_has_prompt_spec(self):
        self.assertIn("prompt_spec", bp("minimal"))


class TestAggregate(unittest.TestCase):
    def test_aggregate_and_delta(self):
        rows = [
            {"variant": "a", "score": 1.0, "cost": 1.0, "tokens": 100, "turns": 2, "context_peak": 50},
            {"variant": "b", "score": 0.5, "cost": 2.0, "tokens": 200, "turns": 4, "context_peak": 90},
        ]
        agg = aggregate(rows)
        self.assertEqual(len(agg), 2)
        d = deltas(rows, baseline="a")
        self.assertIn("b", d)
        self.assertGreater(d["b"]["cost_delta_pct"], 0)

    def test_pareto(self):
        rows = [{"score": 1.0, "cost": 1.0}, {"score": 0.5, "cost": 2.0}]
        self.assertEqual(len(pareto(rows)), 1)

    def test_measure_ratios(self):
        data = measure()
        self.assertGreater(data["preset"]["fixed_overhead"], data["minimal"]["fixed_overhead"])


if __name__ == "__main__":
    unittest.main()
