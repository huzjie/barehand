"""Where the capability penalty comes from - stated explicitly, not hidden.

Each term is a *hypothesis* about harness overhead with a small, documented
coefficient.  They add up to the `capability_penalty` used by the mock model.
"""

TERMS = {
    "tool_ambiguity": {
        "why": "each extra tool adds a selection decision the model can get wrong",
        "per_tool": 0.012,
        "cap": 0.14,
    },
    "prompt_dilution": {
        "why": "long prescriptive prompts crowd out the task statement",
        "per_100_words_over_300": 0.015,
        "cap": 0.14,
    },
    "fixed_timeout": {
        "why": "one timeout for all steps kills long steps and waits on hung ones",
        "flat": 0.05,
        "cap": 0.05,
    },
    "compaction_loss": {
        "why": "threshold compaction drops evidence the model still needs",
        "flat": 0.10,
        "cap": 0.10,
    },
}


def compute(tool_count=1, prompt_words=204, fixed_timeout=False, compaction=False):
    parts = {}
    parts["tool_ambiguity"] = min(TERMS["tool_ambiguity"]["cap"],
                                  max(0, tool_count - 1) * TERMS["tool_ambiguity"]["per_tool"])
    over = max(0, prompt_words - 300)
    parts["prompt_dilution"] = min(TERMS["prompt_dilution"]["cap"],
                                   (over / 100.0) * TERMS["prompt_dilution"]["per_100_words_over_300"])
    parts["fixed_timeout"] = TERMS["fixed_timeout"]["flat"] if fixed_timeout else 0.0
    parts["compaction_loss"] = TERMS["compaction_loss"]["flat"] if compaction else 0.0
    total = round(min(0.45, sum(parts.values())), 4)
    return {"terms": {k: round(v, 4) for k, v in parts.items()}, "total": total}


def explain():
    return "\n".join("- %s: %s (cap %.2f)" % (name, term["why"], term["cap"])
                     for name, term in TERMS.items())
