import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.core.types import Budget, MeterReading, Usage, Stop
from barehand.meter.cost import CostModel
from barehand.meter.budget import BudgetGuard
from barehand.meter.pricing import price_for
from barehand.meter import projection
from barehand.meter.report import summary


class TestCost(unittest.TestCase):
    def test_zero_for_mock(self):
        model = CostModel("mock-minimal")
        self.assertEqual(model.turn_cost(Usage(1000, 500)), 0.0)

    def test_opus_costs_more_than_deepseek(self):
        opus = CostModel("claude-opus-5.5").turn_cost(Usage(100000, 10000))
        cheap = CostModel("deepseek-v4-pro").turn_cost(Usage(100000, 10000))
        self.assertGreater(opus, cheap)

    def test_unknown_model_is_free(self):
        self.assertEqual(price_for("nope")["in"], 0.0)

    def test_override_wins(self):
        price = price_for("custom-model", {"custom-model": {"in": 1.0, "out": 2.0}})
        self.assertEqual(price["in"], 1.0)

    def test_cumulative_accumulates(self):
        model = CostModel("claude-opus-5.5")
        model.turn_cost(Usage(10000, 1000))
        first = model.cumulative
        model.turn_cost(Usage(10000, 1000))
        self.assertAlmostEqual(model.cumulative, first * 2, places=9)


class TestBudget(unittest.TestCase):
    def test_turn_cap(self):
        guard = BudgetGuard(Budget(max_turns=2))
        reading = MeterReading(turn=2, budget=Budget(max_turns=2))
        self.assertEqual(guard.after_turn(reading), Stop.MAX_TURNS)

    def test_cost_cap(self):
        guard = BudgetGuard(Budget(max_turns=10, max_cost=1.0))
        reading = MeterReading(turn=1, cumulative_cost=1.5, budget=Budget(max_turns=10, max_cost=1.0))
        self.assertEqual(guard.after_turn(reading), Stop.MAX_COST)

    def test_no_stop_under_budget(self):
        budget = Budget(max_turns=10, max_cost=1.0)
        guard = BudgetGuard(budget)
        self.assertIsNone(guard.after_turn(MeterReading(turn=1, cumulative_cost=0.1, budget=budget)))

    def test_pressure(self):
        budget = Budget(max_turns=10, max_cost=1.0, max_wall=100)
        guard = BudgetGuard(budget)
        reading = MeterReading(turn=5, cumulative_cost=0.5, elapsed=50, budget=budget)
        self.assertAlmostEqual(guard.pressure(reading), 0.5)


class TestReport(unittest.TestCase):
    def test_line_contains_fields(self):
        line = MeterReading(turn=3, context_tokens=1234, prompt_tokens=1200, completion_tokens=80,
                            turn_cost=0.01, cumulative_cost=0.02, elapsed=12.0,
                            budget=Budget()).line()
        for token in ("turn=3", "ctx=1234", "cum=$0.02000"):
            self.assertIn(token, line)

    def test_summary(self):
        rows = [MeterReading(turn=i, cumulative_cost=i * 0.1, context_tokens=i * 100)
                for i in range(1, 4)]
        stats = summary(rows)
        self.assertEqual(stats["turns"], 3)
        self.assertEqual(stats["context_peak"], 300)

    def test_cost_per_solve(self):
        rows = [{"score": 1.0, "cost": 0.1, "tokens": 100}, {"score": 0.0, "cost": 0.3, "tokens": 300}]
        self.assertAlmostEqual(projection.cost_per_solve(rows), 0.4)

    def test_breakeven(self):
        self.assertGreater(projection.breakeven(1.0, 2.0, 10.0), 0)


if __name__ == "__main__":
    unittest.main()
