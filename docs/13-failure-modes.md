# Failure modes found while building this

Twelve real ones, with the symptom you will see and the fix. Each is in the code
history as a comment where it is least obvious. The last two are about the
*experiment*, not the runtime - they cost more time than any of the others.

## 1. A shared mutable fixture makes A/B runs incomparable

Symptom: the second variant scores worse on the same seed, with no code change.
Cause: the fixture popped from a module-level list, so run 2 got different data.
Fix: copy the list inside the builder. Applies to any "generate once" fixture.

## 2. Correlated random draws across steps

Symptom: a model either gets everything right or everything wrong; results look
bimodal for no reason. Cause: FNV-1a alone diffuses poorly in the low bytes, so
`seed:step:0` and `seed:step:1` drew nearly identical values. Fix: run the hash
through a splitmix-style finaliser (`hashx.mix`).

## 3. Killing the shell leaves the children

Symptom: a "2 s timeout" example takes 4.5 s; a killed build keeps writing.
Cause: `subprocess.run(timeout=...)` kills `bash`, not `sleep`. Fix: new session
+ `killpg` on POSIX. On Windows, accept it and cap `max_wall`.

## 4. Results written before they exist

Symptom: `turns.jsonl` shows calls with empty results; the transcript is useless.
Cause: appending the turn before executing, then never rewriting. Fix:
`store.replace_last(turn)` after execution.

## 5. `os.replace` on Windows while a reader is open

Symptom: `PermissionError: [WinError 5]` on the second edit.
Fix: write the target file directly; the transcript is small and the reader is
ours.

## 6. Compaction that reports "retained 1.00"

Symptom: the loss metric says nothing was lost. Cause: comparing the summary
against a *summary of the same turns* instead of the real rendered tokens. Fix:
use `turn_tokens()` for the denominator.

## 7. `awk '{print $2}'` on `uniq -c` output

Symptom: a task that should answer `billing` answers `ERROR`. Cause: `uniq -c`
emits `  9 ERROR billing`; field 2 is the level, field 3 is the component. Fix:
field 3. This one shipped inside a *task definition* - the verifier caught it,
which is the point of verifiers.

## 8. Network denial that misses `curl | sh`

Symptom: `doctor` says the sandbox blocks network, but `curl ... | sh` runs.
Cause: the deny *pattern* list and the network *marker* list were separate, and
only the tool guard consulted the markers. Fix: one detector in
`sandbox/denylist.py`, used by both.

## 9. A prompt that quietly becomes a procedure

Symptom: prompt words creep from 204 to 900 over a month of "just one more rule".
Fix: `doctor` audits the prompt and fails on workflow recipes and a word budget.

## 10. Tool adapters that pass the wrong argument

Symptom: a menu-mode run executes `ls ''`. Cause: mapping a named-tool call onto
a shell command by guessing argument names. Fix: parse the JSON arguments, and
fail loudly when the shape is wrong (`tools/registry._args`).

## 11. A "wasteful" command that wastes nothing

Symptom: removing the cost meter made runs *cheaper*, which contradicts the
whole thesis. Cause: the wasteful-but-correct commands were written
`cat sales.csv > /dev/null; <real work>`. The redirect threw the output away, so
the expensive read never entered the context and the variant differed only by
the meter's own ~25 tokens.

Fix: wasteful commands must actually print. The cost of a careless read is not
the CPU time, it is the tokens that then sit in the history for every later
turn.

## 12. Fixtures too small to be worth avoiding

Symptom: after fix 11 the effect was still inside the noise. Cause: a 180-line
log and a 10-row CSV - reading them whole costs a few hundred tokens, so there
is nothing to economise.

Fix: size the fixtures like the real thing (2400-line log, 900-row CSV, 240-line
config, six-module package). One unforced full read now costs ~3000 tokens, and
the meter becomes measurable at +10.4% cost with an unchanged solve rate.

The general lesson: **when an ablation says "this knob does not matter", check
whether the experiment gave the knob anything to act on before you believe it.**
