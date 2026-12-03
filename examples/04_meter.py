import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""The meter is an observation, not a report: build one and read it."""
from barehand.core.types import Budget, MeterReading
from barehand.meter.report import table, summary
from barehand.meter.pricing import price_for


def main():
    budget = Budget(max_turns=10, max_cost=0.50, max_wall=300)
    readings = []
    cumulative = 0.0
    for turn in range(1, 7):
        context = 210 + turn * 340
        cumulative += (context * 3.0 + 120 * 15.0) / 1e6
        reading = MeterReading(turn=turn, context_tokens=context, prompt_tokens=context,
                               completion_tokens=120, turn_cost=cumulative / turn,
                               cumulative_cost=cumulative, elapsed=turn * 4.5, budget=budget)
        readings.append(reading)
        print(reading.line())
    print("\n" + table(readings))
    print("\nsummary: %s" % summary(readings))
    print("price for claude-opus-5.5: %s" % price_for("claude-opus-5.5"))


if __name__ == "__main__":
    main()
