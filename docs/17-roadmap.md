# Roadmap

## Shipped in 1.0

* single-tool loop with model-chosen timeouts, self-editable history, meter
* sandbox: 19 deny patterns, path containment, env scrubbing, audit log
* six-task eval suite with real fixtures and weighted verifiers
* six harness variants + per-axis ablation
* record / replay / digest / diff
* stdlib HTTP control plane, terminal inspector, single-file dashboard
* 115 tests, 14 runnable examples, 10 configs, 8 recipes, 5 ADRs

## Next, in order of value

1. **Streaming turns** - the meter currently waits for the completion; a
   streaming path would let a 600 s build print progress into the context.
2. **Process-group kill on Windows** - a job object would close the gap noted in
   `docs/04`.
3. **Real-suite adapters** - the task interface is 20 lines; wiring
   Terminal-Bench-style suites is mechanical, and the honest way to test the
   thesis.
4. **Multi-agent handoff** - a second session reading the first one's history
   directory is already possible; a first-class `handoff` op is not.
5. **Cost-aware tool output** - truncation is head/tail with a fixed limit; a
   budget-aware limit (spend remaining budget on the most informative window)
   would be a genuine improvement.
6. **More providers** - Anthropic-native, Gemini-native; both are 100 lines each
   once the tool-calling shape is decided.

## Explicitly not planned

* a visual workflow builder (that is the thing this argues against)
* a plugin marketplace for tools (see above)
* automatic prompt optimisation (it optimises the metric you can measure, which
  is not the task)
