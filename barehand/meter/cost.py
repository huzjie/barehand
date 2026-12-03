"""Turn cost from usage and a price table."""
from .pricing import price_for


class CostModel(object):
    def __init__(self, model="mock-minimal", overrides=None):
        self.model = model
        self.price = price_for(model, overrides)
        self.cumulative = 0.0
        self.turns = 0

    def turn_cost(self, usage):
        cached = getattr(usage, "cached_tokens", 0) or 0
        prompt = max(0, getattr(usage, "prompt_tokens", 0) - cached)
        out = getattr(usage, "completion_tokens", 0)
        cost = (prompt * self.price["in"] + cached * self.price.get("cached", self.price["in"])
                + out * self.price["out"]) / 1000000.0
        self.cumulative += cost
        self.turns += 1
        return cost

    def reset(self):
        self.cumulative = 0.0
        self.turns = 0

    @property
    def mean_turn_cost(self):
        return self.cumulative / self.turns if self.turns else 0.0

    def describe(self):
        return "%s in=$%.2f out=$%.2f per Mtok" % (
            self.model, self.price["in"], self.price["out"])
