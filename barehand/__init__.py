"""barehand - a minimal agent harness runtime.

One shell tool, a short runtime prompt, self-editable history, and a per-turn
cost meter.  Everything else is a decision the model is allowed to make.
"""
from .version import __version__, CODENAME

__all__ = ["__version__", "CODENAME"]
