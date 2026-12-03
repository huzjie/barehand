# Triage an unfamiliar repo in six turns

```
1  ls -la && git log --oneline -5                 timeout 10
2  find . -name '*.py' | head -40 | wc -l         timeout 10
3  grep -rn "TODO\|FIXME" --include=*.py . | wc -l timeout 30
4  sed -n '1,60p' README.md                       timeout 5
5  python -m compileall -q <pkg>                  timeout 300
6  echo "..." > triage.md
```

Each turn buys a different kind of information: shape, size, debt, intent,
buildability, conclusion. Nothing reads a whole file.

The temptation is turn 2 as `cat $(find ...)`. That is one turn and ~200k
tokens, and every later turn pays for it again.
