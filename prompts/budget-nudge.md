# Recipe: the nudge, when the meter is nearly spent

Appended to the last meter line when `budget_left_turns <= 5` or projected cost
exceeds the remainder:

```
only 4 turns left - converge now; budget nearly spent - one decisive command
```

Why a nudge and not a rule: a rule ("always converge by turn 30") is wrong for
the task that needs 35. A nudge derived from the *actual* budget is right in
both cases.

Where it lives: `prompt/budget_hint.py`, called by the loop, printed after the
meter. It never enters the system prompt - the system prompt describes the
machine, and the machine's remaining budget is a fact, not a contract.
