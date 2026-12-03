"""Heuristic used by docs/benchmarks: prompt tokens vs decision freedom."""


def freedom_index(prompt_tokens, tool_count, fixed_timeout, compaction):
    """0..1 - how much strategy the harness leaves to the model."""
    score = 1.0
    score -= min(0.45, prompt_tokens / 8000.0)
    score -= min(0.30, max(0, tool_count - 1) * 0.03)
    score -= 0.10 if fixed_timeout else 0.0
    score -= 0.10 if compaction else 0.0
    return round(max(0.0, score), 4)
