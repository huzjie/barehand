# Recipe: guardrails belong in the sandbox, not the prompt

Do not write "never delete files". Write this:

```python
SandboxPolicy(
    workspace=".",
    allow_write=["."],                     # writes resolve inside here only
    deny_read=[".env", "*.pem", "id_rsa*"],
    deny_network=True,
    extra_patterns=[r"\bhistory\b"],
)
```

and it is enforced before `exec`, with an audit line either way.

## The mapping

| concern | prompt rule (suggested) | sandbox rule (enforced) |
|---|---|---|
| destructive delete | "be careful" | 19 deny patterns |
| writing outside the repo | "stay inside" | path containment |
| leaking secrets | "don't print keys" | env scrubbing + deny_read |
| network exfiltration | "don't call the internet" | network markers + NetworkPolicy |
| runaway cost | "be efficient" | `max_cost` + projected check |

If a rule cannot be enforced, it is not a control - it is a wish. Put it in the
deployment (network namespace, read-only rootfs) instead.
