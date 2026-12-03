"""One-line self-check before the model claims completion.

Not a separate model call - a rule the runtime applies to the final turn: did
the last observation actually contain the evidence the task asked for?
"""
import re


def evidence_check(final_text, observations, pattern=None):
    body = "\n".join(observations or [])
    if pattern and not re.search(pattern, body):
        return {"ok": False, "reason": "evidence pattern %r absent" % pattern}
    if "<<DONE>>" in (final_text or "") and not body.strip():
        return {"ok": False, "reason": "claimed done with no observation"}
    return {"ok": True, "reason": "evidence present"}


def needs_more_work(results):
    if not results:
        return True
    return all(not (r.ok and (r.stdout or "").strip()) for r in results)
