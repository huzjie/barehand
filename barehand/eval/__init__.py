"""A small, offline task suite.  Six tasks, real files, real verifiers."""
from .tasks import TASKS, by_name, names
from .runner import run_task
from .compare import compare

__all__ = ["TASKS", "by_name", "names", "run_task", "compare"]
