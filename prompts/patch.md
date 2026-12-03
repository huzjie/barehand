# Recipe: replace one value without collateral damage

```
Task: in {file} replace the auth token value with {value}, leaving every other
setting intact.

Workspace: {workspace}
Acceptance evidence: {file} has the new value and still has its other sections.
```

```bash
grep -n 'token' {file}                                   # timeout 5
sed -i 's/^token=.*/token={value}/' {file} && grep -n token {file}
```

Failure to avoid: `echo 'token=...' > {file}` - it replaces the file, so the
verifier's "other keys preserved" check fails. The verifier is weighted 3/2/1
(value, section, other keys), so the score drops to 0.5 instead of 0 - partial
credit for a partial edit is the honest result.
