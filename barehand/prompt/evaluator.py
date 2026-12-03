"""Audit a runtime prompt: is it describing a machine, or prescribing a mind?"""
import re
from ..core.text import word_count

RECIPE_MARKERS = [
    "step 1", "step 2", "first,", "then,", "finally,", "workflow",
    "always begin", "you must follow", "call finish", "summarise the change",
]
EXAMPLE_MARKERS = ["for example, the user", "example 1", "few-shot", "<example>"]
RULE_MARKERS = ["never ", "always ", "do not ", "must not ", "you should"]


def audit_prompt(text, budget=260):
    low = text.lower()
    recipes = [m for m in RECIPE_MARKERS if m in low]
    examples = [m for m in EXAMPLE_MARKERS if m in low]
    rules = [m for m in RULE_MARKERS if m in low]
    counts = word_count(text)
    findings = []
    if counts > budget:
        findings.append("prompt is %d words, budget is %d" % (counts, budget))
    if recipes:
        findings.append("workflow recipes present: %s" % ", ".join(recipes))
    if examples:
        findings.append("worked examples present: %s" % ", ".join(examples))
    if len(rules) >= 4:
        findings.append("%d imperative rules - policy is being pre-empted" % len(rules))
    contracts = {
        "tool": "one tool" in low or "exactly one tool" in low,
        "timeout": "timeout" in low,
        "history": "history" in low,
        "meter": "meter" in low,
        "done": "<<done>>" in low,
    }
    missing = [k for k, v in contracts.items() if not v]
    if missing:
        findings.append("missing contracts: %s" % ", ".join(missing))
    score = 100
    score -= max(0, counts - budget) // 5
    score -= 8 * len(recipes) + 8 * len(examples) + 3 * max(0, len(rules) - 3)
    score -= 10 * len(missing)
    return {
        "words": counts,
        "recipes": recipes,
        "examples": examples,
        "rules": rules,
        "contracts": contracts,
        "missing": missing,
        "findings": findings,
        "score": max(0, score),
        "verdict": "runtime" if not findings else "prescriptive",
    }
