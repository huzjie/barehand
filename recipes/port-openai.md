# Point it at a real model

```bash
export OPENAI_API_KEY=sk-...
export OPENAI_BASE_URL=https://api.openai.com/v1   # or your gateway

python -m barehand run patch --config configs/openai.yaml --task patch
```

The request carries one tool:

```json
{"type": "function", "function": {"name": "bash",
  "parameters": {"properties": {"command": {"type": "string"},
                                "timeout": {"type": "integer"}}}}}
```

Three things to check on a new endpoint:

1. does it return `tool_calls`, or does it inline `RUN:` in the text? Both parse.
2. does it report `usage`? If not, tokens are estimated from text.
3. does it honour a 600 s timeout? Some gateways cut at 60 s - lower
   `tools.max_timeout` and let the model narrow its steps.

Watch the meter for the first ten turns: if context grows faster than the work,
the model is reading too much, and that is a prompt problem, not a provider one.
