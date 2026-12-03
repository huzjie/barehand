"""Record and replay trajectories.  Replay is how a claim becomes a fact."""
from .recorder import Recorder
from .player import replay_script
from .diff import compare_runs

__all__ = ["Recorder", "replay_script", "compare_runs"]
