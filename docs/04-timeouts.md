# Timeouts: one number for all commands is a structural bug

A fixed 30 s cap has two failure modes at once:

* a legitimate 300 s build is killed mid-way, wasting the tokens already spent
  and forcing a retry that will also be killed;
* a hung `sleep 300` is allowed to burn 30 s of wall clock per turn, and the
  model has no signal that it chose badly.

With per-command timeouts the model states intent: 5 s to probe, 30 s to scan,
600 s to build. The runtime clamps to `tools.max_timeout` and reports the value
it used in the transcript (`[timeout=5s]`).

## See it

```bash
python examples/02_timeout_regimes.py
```

```
fixed 2s : ok=False timed_out=True elapsed=2.02s
model 8s : ok=True  timed_out=False elapsed=3.01s
```

## Kill the group, not the shell

`bash -lc "sleep 300"` spawns `bash` which spawns `sleep`. Killing the shell
leaves `sleep` orphaned, holding the pipe open, and `communicate()` blocks until
it exits anyway. `tools/shell.py` therefore starts a new session on POSIX and
kills the process group:

```python
start_new_session=detached            # posix only
os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
```

On Windows the child tree is not addressable this way - a documented limitation,
not a silent one. If you deploy on Windows, keep `max_wall` tight and prefer
commands that finish on their own.

## The mismatch score

`tools/timeouts.mismatch_score()` flags structurally wrong timeouts: a build
with a 30 s cap, a `ls` with a 300 s cap. It is used by the report, not to
punish the model, but to show how often a *fixed* regime produces them - which
is every time, by construction.

## Choosing `max_timeout`

Set it to the longest command you are willing to have running unattended. 600 s
is a reasonable default for a REPL-style agent; 1800 s for CI migration jobs
(`configs/long_build.yaml`). The wall clock cap (`run.max_wall`) is the real
backstop: a model that keeps asking for 600 s will hit it, and the stop reason
says so.
