# Recall without re-reading

The transcript is a file. When you need something from 12 turns ago, do not
scroll - grep.

```bash
grep -c . .barehand/history/turns.jsonl        # how many turns
grep -n "ERROR billing" .barehand/history/turns.jsonl | head -3
```

In-process, the editor does the same with structure:

```python
hits = editor.grep("ERROR billing")   # [{turn, line, chunk}]
editor.drop([2, 3, 4])                # forget what you already decided
editor.note("- billing is the root cause")
```

Cost comparison: one grep hit is ~8 tokens of snippet; the same turn rendered in
full is ~1200. After 20 turns the difference is the whole context window.
