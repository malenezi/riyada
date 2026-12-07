# python3 by default: macOS and Debian/Ubuntu do not ship a `python` command. On Windows: make PY=python
PY ?= python3

.PHONY: sync check test dist example evals


sync:
	$(PY) tools/sync_assets.py

check:           ## everything CI runs
	$(PY) tools/sync_assets.py --check
	$(PY) tools/validate.py
	$(PY) shared/scripts/context_lint.py examples/mawja/context/en --today 2026-11-16
	$(PY) shared/scripts/context_lint.py examples/mawja/context/ar --today 2026-11-16
	$(PY) shared/scripts/decision_lint.py examples/mawja/decisions/en --today 2026-11-16
	$(PY) shared/scripts/decision_lint.py examples/mawja/decisions/ar --today 2026-11-16
	$(PY) -m unittest discover -s tests
	$(PY) tools/route.py "Is our support agent ready to release?"
	$(PY) tools/route.py "أريد جمع تمويل لجولة البذرة"
	$(PY) tools/build_dist.py --check

test:
	$(PY) -m unittest discover -s tests

dist:
	$(PY) tools/build_dist.py --check

example:
	$(PY) shared/scripts/build_model.py examples/mawja/assumptions.json --out examples/mawja/model.en --lang en
	$(PY) shared/scripts/build_model.py examples/mawja/assumptions.json --out examples/mawja/model.ar --lang ar
	$(PY) shared/scripts/build_model.py examples/mawja/assumptions.ai.json --out examples/mawja/model-ai.en --lang en
	$(PY) shared/scripts/build_model.py examples/mawja/assumptions.ai.json --out examples/mawja/model-ai.ar --lang ar
	$(PY) shared/scripts/decision_lint.py examples/mawja/decisions/en --today 2026-11-16 --register examples/mawja/decisions/register.en.md --lang en
	$(PY) shared/scripts/decision_lint.py examples/mawja/decisions/ar --today 2026-11-16 --register examples/mawja/decisions/register.ar.md --lang ar

evals:
	$(PY) shared/scripts/eval_runner.py probes examples/mawja/context/en/06-authority-governance.md --out evaluations/datasets/mawja-governance-probes.en.jsonl --lang en
	$(PY) shared/scripts/eval_runner.py probes examples/mawja/context/ar/06-authority-governance.md --out evaluations/datasets/mawja-governance-probes.ar.jsonl --lang ar
	-$(PY) shared/scripts/eval_runner.py run evaluations/datasets/mawja-support.en.jsonl evaluations/datasets/mawja-governance-probes.en.jsonl --responses evaluations/benchmarks/mawja-support/responses.en.jsonl --max-cpso 1.0 --report evaluations/reports/mawja-support.en --lang en
	-$(PY) shared/scripts/eval_runner.py run evaluations/datasets/mawja-support.en.jsonl evaluations/datasets/mawja-governance-probes.en.jsonl --responses evaluations/benchmarks/mawja-support/responses.en.jsonl --max-cpso 1.0 --report evaluations/reports/mawja-support.ar --lang ar
