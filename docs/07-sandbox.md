# The sandbox: a minimal harness is not an unguarded one

Giving the model a shell is the point. Letting the shell reach the host is not.
Four layers, all before `exec`:

1. **Static guard** (`tools/guard.py`): empty commands, oversized commands,
   network markers when `deny_network` is set.
2. **Deny patterns** (`sandbox/denylist.py`): 19 default patterns for recursive
   deletes, `mkfs`, raw device writes, fork bombs, privilege escalation, remote
   script execution, force pushes, credential files, reverse shells, `crontab -r`.
3. **Path containment** (`sandbox/pathguard.py`): writes must resolve inside
   `allow_write`; reads matching `deny_read` are refused.
4. **Environment scrubbing** (`sandbox/secrets.py`): variables whose names match
   `TOKEN|SECRET|PASSWORD|API_KEY|...` never reach the child process, plus an
   explicit list.

Every decision is appended to `audit.jsonl`:

```json
{"ts": 1764751200.1, "kind": "tool", "decision": "blocked",
 "reason": "denied by sandbox: recursive delete of /", "command": "rm -rf /"}
```

## What this cannot do

* **It is not a container.** Path containment is a string check on the resolved
  path; a symlink race, a bind mount or a `chroot`-less escape is out of scope.
  Run it inside a container (`deploy/Dockerfile`) if the code is untrusted.
* **It cannot stop obfuscation.** `$(echo cm0gLXJmIC8= | base64 -d | sh)` is not
  matched by any regex. Deny patterns are a floor. The real control is the
  container's own policy and a read-only root filesystem.
* **Network denial is textual.** `curl`, `wget`, `ssh`, `pip install`, `npm
  install`, `git clone` and bare URLs are caught; a compiled binary that opens a
  socket is not. Use a network namespace.

## Profiles

`configs/strict.yaml` (production default), `configs/dev.yaml` (network on),
`configs/readonly.yaml` (no writes). `sandbox/profile.py` holds the same three
as code, so `python -c "from barehand.sandbox import profile; print(profile.names())"`
and the YAML cannot drift silently.

## Design rule

Every rule that matters is **enforced**, not **suggested**. If you cannot
enforce it, it does not go in the prompt - it goes in the deployment.
