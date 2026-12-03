# Reproduce a bad run in one command

A bad run is a sequence of decisions. Record it, replay it, change one field,
replay again.

```bash
# 1. the run wrote its history; extract the plan
python - <<'PY'
import json, glob
run = sorted(glob.glob("runs/run-*/history/turns.jsonl"))[-1]
plan = []
for line in open(run, encoding="utf-8"):
    turn = json.loads(line)
    for call in turn["calls"]:
        plan.append({"command": call["command"], "timeout": call["timeout"]})
json.dump({"plan": plan}, open("plan.json", "w"), indent=2)
PY

# 2. replay it
python -m barehand replay plan.json --task "the original task"

# 3. now change the harness (timeout regime, tool count) and replay again;
#    the first divergence tells you which decision changed
```

If the digest matches but the score does not, the harness is fine and the
environment is not - diff the workspace, not the transcript.
