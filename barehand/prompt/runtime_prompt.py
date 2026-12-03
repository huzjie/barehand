"""The runtime prompt: describes the machine, never the workflow.

Deliberate omissions (each one is a decision the model gets to make):
  * no step-by-step recipes          -> strategy is not pre-baked
  * no "always/never" behavioural rules -> policy is derived from the task
  * no few-shot examples              -> examples are implicit priors, and
                                         priors are exactly what a capable
                                         model does not need
  * no tool descriptions beyond bash  -> no selection ambiguity to resolve
"""
from ..version import PROMPT_WORD_BUDGET
from ..core.text import word_count
from . import fragments

RUNTIME_TEMPLATE = """You are operating a shell.

Workspace: {workspace}. History: {history_dir}.

{l_tool}

{l_timeout}

{l_history}

{l_meter}

{l_done}

{l_scratch}
"""


def build_runtime_prompt(workspace=".", history_dir=".barehand/history",
                         include_meter=True, extra=""):
    body = fragments.all_fragments(workspace, history_dir)
    if not include_meter:
        body = [f for f in body if f is not fragments.METER_CONTRACT]
    text = RUNTIME_TEMPLATE.format(
        workspace=workspace,
        history_dir=history_dir,
        l_tool=body[0],
        l_timeout=body[1],
        l_history=body[2],
        l_meter=body[3] if include_meter else "",
        l_done=body[-2],
        l_scratch=body[-1],
    )
    text = "\n".join(line for line in text.splitlines() if line.strip())
    if extra:
        text = text + "\n" + extra.strip() + "\n"
    return text.strip() + "\n"


def prompt_stats(text, budget=PROMPT_WORD_BUDGET):
    count = word_count(text)
    return {
        "words": count,
        "chars": len(text),
        "budget": budget,
        "within_budget": count <= budget,
        "headroom": budget - count,
    }
