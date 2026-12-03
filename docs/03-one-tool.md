# One tool: bash is already a composition language

A named-tool harness is a DSL. `read_file`, `write_file`, `edit_file`,
`list_dir`, `search_text`, `run_tests`, `git_status`, `git_diff`, `finish` -
each is a verb the model must learn, choose and parameterise correctly. Bash is
also a DSL, but one the model has seen billions of times, and one that composes:
pipes, globs, redirection, `&&`, subshells, `xargs`, `sed`, `awk`, `python -c`.

## The two costs of a tool menu

1. **Schema tokens, every turn.** Each tool spec is ~18 tokens plus its
   parameters. `tools/menu.py` computes the menu's cost; the ten-tool preset is
   ~230 tokens of schema per turn, before the model has done anything.
2. **Selection decisions.** Every extra tool is a chance to pick the wrong one.
   `harness/penalty.py` models this at 0.012 per extra tool, capped at 0.14 -
   a small, documented coefficient, not a law.

## What bash costs you

* Portability: `find -printf` is GNU, `sed -i` differs on BSD. The runtime's
  own tasks use POSIX-ish commands; the docs say where the edges are.
* Safety: a shell can do anything. That is why the sandbox (`docs/07`) is not
  optional - a single tool makes the guardrail *more* important, not less.
* Output size: `cat` on a 40 MB log is a foot-gun. Truncation is head+tail with
  an explicit `[... N chars dropped ...]` marker so the model knows it lost data.

## The composition patterns the prompt relies on

```bash
# locate before read
grep -rn "TIMEOUT" src | head -20

# read a window, not a file
sed -n '120,180p' logs/app.log

# one python block instead of six seds
python - <<'PY'
import io, re
p = "config.ini"
t = io.open(p, encoding="utf-8").read()
io.open(p, "w", encoding="utf-8").write(re.sub(r"^token=.*$", "token=REPLACED", t, flags=re.M))
PY

# batch: count by group without loading everything
grep -o 'ERROR [a-z]*' logs/app.log | sort | uniq -c | sort -rn | head
```

## When a menu is the right call

Weak models, narrow domains, and audited environments where a small verb set is
a feature. The paper's own finding is symmetric: presets help weaker models and
hurt stronger ones. `harness/variants.py` keeps `menu10` as a variant precisely
so you can measure which side of that line your model is on.
