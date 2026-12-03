"""Prompt templates shipped in prompts/ - kept here so code and docs agree."""

TASK_ENVELOPE = """Task: {task}

Workspace: {workspace}
Acceptance evidence: {evidence}

Remember: one shell, your own timeouts, your own history. Print <<DONE>> with
the proving output when finished.
"""

TRIAGE_ENVELOPE = """Task: find the root cause of the failure described in
{log_path} and write the cause to {out_path}.

Workspace: {workspace}
Acceptance evidence: {out_path} contains the failing component name.
"""

BUDGET_NOTE = """Turn budget: {turns}. Cost budget: {cost}. If you exceed either
the runtime stops you mid-task. Plan the cheapest path to evidence.
"""


def task_envelope(task, workspace, evidence):
    return TASK_ENVELOPE.format(task=task, workspace=workspace, evidence=evidence)
