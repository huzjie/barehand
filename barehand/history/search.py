"""Search across a run's history without loading everything into context."""
import re

from .turns import render_turn


def find(store, pattern, limit=10, window=3):
    regex = re.compile(pattern, re.I)
    out = []
    for turn in store.turns():
        text = render_turn(turn, result_limit=8000)
        for match in regex.finditer(text):
            start = max(0, match.start() - 200)
            out.append({
                "turn": turn.index,
                "offset": match.start(),
                "snippet": text[start:match.end() + 200],
            })
            if len(out) >= limit:
                return out
    return out


def turns_matching(store, pattern):
    regex = re.compile(pattern, re.I)
    return [t.index for t in store.turns() if regex.search(render_turn(t, 4000))]
