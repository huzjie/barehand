"""Replay a recorded plan through a fresh session and compare digests."""
from ..providers.scripted import ScriptedProvider


def replay_script(plan, task="replay", config=None, workspace=None, variant=None):
    from ..agent.session import Session
    provider = ScriptedProvider(plan)
    session = Session(task=task, config=config, workspace=workspace, variant=variant,
                      provider=provider, show_meter=False)
    return session.run(task_spec={"goal": task, "steps": [], "evidence": "replay"})


def replay_record(record, **kwargs):
    plan = []
    for entry in record.get("plan", record if isinstance(record, list) else []):
        if "calls" in entry:
            for call in entry["calls"]:
                plan.append({"command": call["command"], "timeout": call.get("timeout")})
        else:
            plan.append({"command": entry.get("command"), "timeout": entry.get("timeout")})
    return replay_script(plan, **kwargs)
