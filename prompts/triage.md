# Recipe: triage a log bundle

```
Task: find which component produced the most ERROR lines in {log} and write its
name to {out}.

Workspace: {workspace}
Acceptance evidence: {out} contains the component name.
```

Commands the shape encourages (the model writes them, the harness never does):

```bash
grep -o 'ERROR [a-z]*' {log} | sort | uniq -c | sort -rn | head -5   # timeout 10
grep -o 'ERROR [a-z]*' {log} | sort | uniq -c | sort -rn | head -1 \
  | awk '{print $3}' > {out}                                          # timeout 10
```

Notes:

* `uniq -c` output is `  9 ERROR billing` - the component is field **3**
* counting 180 lines is not reading them; `cat` would cost ~40k tokens
* one pass to locate, one pass to write: two turns, ~1.2k prompt tokens
