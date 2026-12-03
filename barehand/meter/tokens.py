"""Token accounting for prompt assembly."""
from ..core.text import estimate_tokens


def count_text(text):
    return estimate_tokens(text)


def count_messages(messages):
    total = 0
    for message in messages:
        content = message.get("content", "") if isinstance(message, dict) else str(message)
        total += estimate_tokens(content) + 4  # role + delimiters
    return total


def count_turns_context(blocks):
    return sum(estimate_tokens(b) for b in blocks)


def growth(series):
    """Marginal tokens per turn - the number that predicts context blowup."""
    if len(series) < 2:
        return 0.0
    deltas = [series[i + 1] - series[i] for i in range(len(series) - 1)]
    return round(sum(deltas) / float(len(deltas)), 2)
