# Long builds inside a short-turn harness

```yaml
tools:
  default_timeout: 120
  max_timeout: 1800
run:
  max_wall: 3600
  max_turns: 20
```

Then in the task:

```
Build may take up to 20 minutes. Ask for 1200 seconds on the build command and
do not retry it on a timeout - read the partial output first.
```

Why the second sentence: without it, a timeout produces a retry, and the retry
produces another timeout. The observation from a killed build usually contains
the error you need (`error[E0432]` appears before the linker runs).

Measure: `turns` and `cost` should not grow when you raise `max_timeout`; if
they do, the model is retrying rather than reading.
