"""Task suites: smoke for CI, full for the report."""
from . import tasks as task_mod

SMOKE = ["triage", "patch"]
CORE = ["triage", "inventory", "aggregate", "patch"]
FULL = task_mod.names()


def names(suite="smoke"):
    table = {"smoke": SMOKE, "core": CORE, "full": FULL}
    if suite not in table:
        raise KeyError("unknown suite %r" % suite)
    return table[suite]


def describe():
    return {"smoke": SMOKE, "core": CORE, "full": FULL}
