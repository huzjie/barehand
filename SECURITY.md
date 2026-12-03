# Security

## Supported versions

| version | supported |
|---|---|
| 1.x | yes |

## Reporting

Open a private security advisory on the repository. Do not file a public issue
for anything that lets a command escape the sandbox policy or leak a secret into
a transcript.

## Threat model

The runtime executes model-authored shell commands. It assumes:

* the model may be adversarial or confused
* the workspace may contain untrusted files
* the host may hold credentials in the environment

It defends with: deny patterns, path containment, environment scrubbing, output
truncation, wall-clock and cost limits, and an audit log.

It does **not** provide:

* a filesystem namespace - use a container
* a network namespace - use a NetworkPolicy or a container with no egress
* protection from obfuscated commands - regex denial is a floor
* multi-tenant isolation - one run dir and one workspace per tenant, or one pod

## Known limitations

* process-group kill on timeout is POSIX-only (`docs/04`)
* `deny_read` is a glob on the resolved path; a symlink created *during* a run is
  a race the runtime does not win
* the HTTP control plane has no authentication: bind it to loopback or put it
  behind an authenticating proxy
