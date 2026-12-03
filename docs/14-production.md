# Running it for real

## Container

```bash
docker build -t barehand:1.0 -f deploy/Dockerfile .
docker run --rm -v "$PWD/ws:/work" -e OPENAI_API_KEY barehand:1.0 \
  python -m barehand run patch --workspace /work --config configs/strict.yaml
```

The image is `python:3.12-slim` plus `bash`, `grep`, `sed`, `find`. Non-root,
read-only root filesystem, workspace as a volume.

## Kubernetes

`deploy/k8s/` is a plain manifest set (namespace, configmap, deployment, service,
pvc, hpa, networkpolicy, ingress); `deploy/helm/` is the same thing parameterised.
The NetworkPolicy is not optional: text-level network denial is a guard, not a
control (`docs/07`).

## Secrets

* the model's key comes from the environment (`provider.api_key_env`)
* the sandbox scrubs token-shaped variables from the child process
* `.env`, `*.pem`, `*.key`, `id_rsa*` and `secrets/**` are denied reads
* `audit.jsonl` records every refusal; ship it to your log sink

## Limits that actually bound cost

| knob | effect |
|---|---|
| `run.max_turns` | hard stop, checked after every turn |
| `run.max_cost` | hard stop + projected check before a call |
| `run.max_wall` | wall clock, the backstop |
| `tools.max_timeout` | per-command ceiling |
| `sandbox.max_output_bytes` | per-command output ceiling |

Set all five. A run that only has `max_turns` can still spend a lot in 40 turns.

## What to monitor

* `meter` cumulative cost per run (p50/p95, not mean)
* `blocked` rate - a spike means the prompt or the task changed
* `stalled` rate - a spike means the model is looping
* `ops.jsonl` drop counts - a model dropping evidence is a warning sign
* `context_peak` trend - growth means clipping is not keeping up

## Multi-tenant note

`run_dir` must be per-tenant, and the workspace must not be shared. The runtime
does not sandbox filesystem *namespaces*; it sandboxes paths inside one root.
