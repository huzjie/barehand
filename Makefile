.PHONY: help doctor test eval smoke examples bench prompt serve clean

help:
	@echo "make doctor    - self-check (14 assertions)"
	@echo "make test      - 115 unit tests"
	@echo "make smoke     - two-task eval"
	@echo "make eval      - full harness comparison"
	@echo "make examples  - run every example"
	@echo "make bench     - prompt/schema overhead only"
	@echo "make prompt    - print the runtime prompt + audit"
	@echo "make serve     - HTTP control plane on :8787"

doctor:
	python -m barehand doctor

test:
	python tests/run_all.py

smoke:
	python -m barehand eval --variants minimal --tasks triage,patch --seeds 1 --suite smoke

eval:
	python -m barehand eval --variants minimal,preset,no_meter,no_editable_history,fixed_timeout,menu10 \
	  --suite full --seeds 1,2,3,4,5 --out benchmarks/harness_report.md

examples:
	@for f in examples/*.py; do echo "== $$f"; python $$f >/dev/null || exit 1; done; echo "all examples ok"

bench:
	python -m barehand bench

prompt:
	python -m barehand prompt

serve:
	python -m barehand serve --port 8787

clean:
	rm -rf runs __pycache__ */__pycache__ */*/__pycache__
