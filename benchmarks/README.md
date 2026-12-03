# Benchmarks

`harness_report.md` is generated, not written. Reproduce it with:

```bash
python -m barehand eval --variants minimal,preset,no_meter,no_editable_history,fixed_timeout,menu10 \
    --suite full --seeds 1,2,3,4,5 --out benchmarks/harness_report.md
```

## How to read it

* **solve rate** first - a harness that solves less is not cheaper, whatever the cost column says
* **mean cost** second - tokens x list price of the assembled context
* **tokens** third - the harness overhead, independent of prices

## What is real and what is modelled

| real | modelled |
|---|---|
| the commands executed, the files produced | whether a step is executed well |
| the prompt tokens assembled per turn | — |
| list prices per million tokens | — |
| the verifiers and their weights | — |
| | the capability penalty of a harness (4 coefficients) |

The model is `providers/mock.py`: deterministic, free, and explicit about being a
model of the mechanism rather than a measurement of any real model.
