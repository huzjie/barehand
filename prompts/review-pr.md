# Recipe: review a diff with one shell

```
Task: summarize the risk in `git diff main...HEAD` and write it to review.md:
one bullet per risky hunk, each with file:line and a one-clause reason.

Workspace: {workspace}
Acceptance evidence: review.md has at least one bullet per changed file.
```

```bash
git diff --stat main...HEAD                        # timeout 30
git diff main...HEAD | grep -n '^@@' | head -40    # timeout 30
git diff main...HEAD -- path/to/file               # timeout 30
```

Rules of thumb the meter makes visible:

* `--stat` first: it tells you whether the diff is 20 lines or 20k
* never `cat` a full diff before `--stat`
* one turn per file once the stat says where the risk is
