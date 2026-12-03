# Recipe: check the evidence before accepting "done"

The model prints `<<DONE>>` plus one sentence of evidence. The runtime does not
trust the sentence; it checks that *something* was observed.

```python
evidence_check(final_text, observations, pattern=None)
# -> {"ok": False, "reason": "claimed done with no observation"}
```

Use it when:

* the task has a machine-checkable artifact (`answer.txt` contains X) - pass a
  `pattern` and the check becomes a regex against the transcript
* the task is exploratory - check only that at least one command succeeded

What this is not: a grader. Grading needs the task's verifier (`eval/verifiers.py`),
which reads the workspace, not the transcript. A model can describe evidence it
did not produce; it cannot fake a file the verifier reads.
