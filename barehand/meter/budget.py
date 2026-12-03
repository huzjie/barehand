"""Stop conditions.  Checked *after* every turn and *before* every call."""
from ..core.types import Stop


class BudgetGuard(object):
    def __init__(self, budget):
        self.budget = budget

    def after_turn(self, reading):
        if self.budget.max_turns and reading.turn >= self.budget.max_turns:
            return Stop.MAX_TURNS
        if self.budget.max_cost and reading.cumulative_cost >= self.budget.max_cost:
            return Stop.MAX_COST
        if self.budget.max_wall and reading.elapsed >= self.budget.max_wall:
            return Stop.MAX_WALL
        return None

    def before_call(self, projected_tokens, mean_turn_cost):
        if not self.budget.max_cost:
            return None
        projected = mean_turn_cost * (1.0 + projected_tokens / 20000.0)
        if mean_turn_cost and projected > self.budget.max_cost:
            return Stop.MAX_COST
        return None

    def remaining(self, reading):
        return {
            "turns": max(0, self.budget.max_turns - reading.turn),
            "cost": max(0.0, round(self.budget.max_cost - reading.cumulative_cost, 6)),
            "wall": max(0.0, round(self.budget.max_wall - reading.elapsed, 1)),
        }

    def pressure(self, reading):
        """0..1 - how close to any limit, used to phrase the meter hint."""
        values = []
        if self.budget.max_turns:
            values.append(reading.turn / float(self.budget.max_turns))
        if self.budget.max_cost:
            values.append(reading.cumulative_cost / float(self.budget.max_cost))
        if self.budget.max_wall:
            values.append(reading.elapsed / float(self.budget.max_wall))
        return round(max(values) if values else 0.0, 3)
