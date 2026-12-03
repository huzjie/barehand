# Runbook

## The run will not start

```bash
python -m barehand doctor
```

`doctor` fails on: no `bash`, no prompt contracts, a sandbox that does not block
`rm -rf /`, a broken history roundtrip, a missing price, and an end-to-end task
that does not pass. Fix in that order.

## A run spends more than expected

1. read the meter lines in `<run_dir>/transcript.md` - context growth per turn
2. if context grows ~1k tokens/turn, the model is reading whole files
3. check `max_turns` and `max_cost` are set; `max_cost` alone is not enough if a
   single turn is expensive - the projected check needs `mean_turn_cost`
4. re-run with `--variant minimal` to confirm the harness is not the cause

## A run is blocked

```bash
python -m barehand history <run_dir>/history --markdown | head -40
grep blocked <run_dir>/audit.jsonl
```

Blocked ends the run by design. Read the command, decide whether it was the model
(keep the sandbox) or the task (the task asked for something the sandbox forbids).

## A run stalls

Three identical commands. Usually a command whose output the model did not read,
or a path that does not exist. Open the transcript, look at the observation: if
it is empty, the model is retrying blind.

## Replay a bad run

See `recipes/replay-bug.md`. Extract the plan, replay, change one field, replay.

## Rotate a key

1. rotate at the provider
2. update the k8s secret (`kubectl -n barehand create secret generic ... --dry-run=client -o yaml | kubectl apply -f -`)
3. restart the deployment; runs in flight fail fast with `ProviderError`
4. confirm `audit.jsonl` has no plaintext key (it should not - commands are
   redacted at write time by `obs/redact.py`)

## Emergency stop

```bash
kubectl -n barehand scale deploy/barehand --replicas=0
```

Local: `Ctrl-C` ends the current run with stop reason `aborted`; the transcript
up to that turn is on disk.
