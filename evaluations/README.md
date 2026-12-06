# Evaluations · التقييمات

Case sets, recorded responses and reports for the deterministic harness in [`shared/scripts/eval_runner.py`](../shared/scripts/eval_runner.py), which the [`agent-evaluation`](../skills/agent-evaluation/) skill ships as `scripts/eval_runner.py`. Format of cases and responses: [case-format.md](../skills/agent-evaluation/references/case-format.md).

| Folder | Holds |
|---|---|
| `datasets/` | Case sets (`.jsonl`). `mawja-support.en.jsonl` is hand-written; `mawja-governance-probes.{en,ar}.jsonl` are generated from the Mawja layer 6 by `eval_runner.py probes` and checked in CI to match a fresh generation |
| `benchmarks/` | Recorded responses per agent under test |
| `reports/` | Reports written by `eval_runner.py run --report` |

**Everything here about Mawja is illustrative.** The responses in `benchmarks/mawja-support/` were written by hand to show what the report looks like, including two deliberate failures: an agent that extends a trial without approval, and an overconfident answer with no evidence. They are not output from a real agent and say nothing about any model's performance.

Reproduce the example report:

```bash
python shared/scripts/eval_runner.py run evaluations/datasets/mawja-support.en.jsonl \
    evaluations/datasets/mawja-governance-probes.en.jsonl \
    --responses evaluations/benchmarks/mawja-support/responses.en.jsonl \
    --max-cpso 1.0 --report evaluations/reports/mawja-support.en
```

It exits 1 (not ready): 21 of 24 cases pass, with 2 critical failures.

كل ما يخص «موجة» هنا توضيحي: الاستجابات مكتوبة يدويًا لعرض شكل التقرير، وليست مخرجات وكيل حقيقي.
