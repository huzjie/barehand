"""Threshold compaction - the thing we are arguing against.

Kept because the ablation needs it, and because you cannot claim a design is
better without running the alternative.  `information_retained` makes the loss
measurable instead of anecdotal.
"""
from ..core.text import estimate_tokens, one_line
from .turns import compact_line, turn_tokens


def compact(turns, keep_last=2, summary_chars=200):
    if len(turns) <= keep_last:
        return list(turns), {"summarised": 0, "retained": 1.0}
    head = turns[:-keep_last]
    tail = turns[-keep_last:]
    summary_turn = _summary(head, summary_chars)
    before = sum(turn_tokens(t) for t in head)
    after = estimate_tokens(summary_turn)
    return [summary_turn] + list(tail), {
        "summarised": len(head),
        "tokens_before": before,
        "tokens_after": after,
        "retained": round(min(1.0, float(after) / max(1, before)), 4),
    }


def _summary(turns, limit):
    class _Turn(object):
        pass

    turn = _Turn()
    turn.index = -1
    turn.text = "[compacted %d turns]" % len(turns)
    turn.calls = []
    turn.results = []
    body = " | ".join(one_line(compact_line(t, limit), limit) for t in turns)[:limit * 2]
    turn.text = turn.text + "\n" + body
    turn.usage = None
    turn.cost = 0.0
    turn.elapsed = 0.0
    turn.meter = None
    return turn


def should_compact(context_tokens, max_context, threshold):
    return context_tokens >= int(max_context * threshold)
