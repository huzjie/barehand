# A strict profile you can defend in review

```yaml
sandbox:
  deny_network: true
  allow_write: [.]
  deny_read: [.env, "*.pem", "*.key", "*.p12", "id_rsa*", "secrets/**", ".aws/**"]
  deny_patterns: ["\\bhistory\\b", "\\bsystemctl\\b"]
  max_output_bytes: 500000
  scrub_env: [GITHUB_TOKEN, OPENAI_API_KEY, AWS_SECRET_ACCESS_KEY, SSH_AUTH_SOCK]
```

Plus the deployment controls the runtime cannot provide:

* container with read-only root filesystem, workspace as the only volume
* no egress NetworkPolicy
* non-root user, no `sudo` binary in the image
* `audit.jsonl` shipped to the log sink

Say this out loud in review: **text-level denial is a guard, not a control.** The
control is the container and the network policy.
