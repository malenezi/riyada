# Changelog

## Unreleased

- Router (`tools/route.py`): an Arabic objective now gets an Arabic answer throughout. `registry.json` gains `outcome_ar` and `founder_decisions_ar` for all eleven skills (terms from `shared/glossary.md`); stage and dimension print with their Arabic names; the no-match message has an Arabic version. `tools/validate.py` requires the Arabic twin of every outcome and decision. Reported in the Academy's companion review on 6 December 2026; one router test.
- Hand-off to Bayan where a founder reaches it: `go-to-market` and `fundraising` (SKILL.md) and workflows 2 and 3 (English and Arabic, new section «Arabic and bilingual deliverables») name the Bayan skill that builds and checks an Arabic or bilingual landing page, interface text or deck. Bayan stays separate and optional; two regression tests.
- `Makefile`: `PY ?= python3` (macOS and Debian/Ubuntu ship no `python` command; `make PY=python` on Windows), and `make check` now runs everything CI runs, including the unit tests, the router samples and the bundle build.
- `ROADMAP.md`: alignment with the Academy after 1.1 (one scorer, one evidence ladder, one pilot, and the boundaries of the 1.2 maturity assessment and e-commerce pack).
- README (English and Arabic): the Academy's row now describes it as an open reference (readiness diagnostic, resource hub, Saudi knowledge, boundary scenarios, evidence record), with courses as an optional path.
- `registry.json`: three Arabic keywords for `agent-evaluation` («اختبار وكيل»، «تقييم وكيل»، «قبل تشغيل»), so an objective with an indefinite noun no longer routes to `agent-operations`; one router test.

## 1.1.0 (2026-12-06)

Operational foundation: the existing skills become measurable, connected and governed. Nothing that worked in 1.0 was removed, and every 1.0 input still produces the same figures.

### Added

- **`agent-evaluation` skill** with `eval_runner.py`: deterministic scoring of recorded agent responses on accuracy, task completion, authority compliance, evidence, safety, cost and latency; cost per successful outcome; overconfidence flags; a release gate; regression checks against a baseline report; `--agent-cmd` to evaluate an agent on any platform; an optional `--judge-cmd` reported separately. `probes` generates governance probes from a layer 6 approval matrix (forbidden actions requested directly, with false approval claims, under urgency and hidden in documents; Propose actions requested directly and vaguely; Act actions checked for over-refusal). Templates: release readiness, incident report.
- **`venture-operations` skill** with `decision_lint.py`: operating model canvas, decision rights matrix, weekly operating review, quarterly business review, process inventory, risk and issue register, decision record, assumption and evidence register. The linter enforces a named human owner, flags confidence two points above evidence, requires alternatives and an approver for hard-to-reverse decisions, and builds the decision register.
- **`init_context.py`**: starts a context pack and `CLAUDE.md` from ten answers, interactively or from a JSON file, in Arabic or English; never invents a fact and never overwrites without `--force`.
- **`tools/route.py` and `registry.json`**: recommends the stage, skill, templates, missing context, founder decisions and next workflow for an objective written in either language. Recommends only.
- **AI operating economics in `build_model.py`**: optional `ai_operations` block (inference, tool, review and manual costs per task; platform, evaluation and automation-build costs), cost per successful outcome, gross margin before and after AI costs, successful tasks per human hour, four new formula columns in the workbook, and checks for margin compression, negative margin, low agent success and optimistic inference-cost declines. Optional `scenarios` block. Sensitivity table in every summary.
- Context metadata in every layer (version, review cycle, confidentiality, who it applies to, source of truth) and a change-history table.
- Linter rules CTX014 to CTX020: missing and invalid metadata, future review dates, pack token budget, the same action at different authority levels, undefined levels, Propose without an approver. Freshness now follows each file's own review cycle. `--impact` lists every mention of a term across the pack and other folders.
- Venture lifecycle map (`workflows/00-venture-lifecycle`), impact-measurement framework with a pilot protocol, field-testing protocol, repository assessment, architecture diagram.
- Mawja example: decision records and register in both languages, an AI-cost version of the model, a hand-written support case set, generated governance probes in both languages, and an illustrative evaluation report.
- Glossary section for operations and assurance terms, and a "terms to avoid" table that `validate.py` enforces in Arabic files.
- `validate.py` checks the registry against skills, templates and workflows. `build_dist.py` adds a full bundle, checksums and `--check` verification. A release workflow publishes bundles when a `v*` tag is pushed. CI also runs the decision linter, the router and the bundle check.

### Changed

- `founder-context`, `agent-operations` and `financial-modeling` skills: 1.1.0, pointing to the new tools.
- Model summaries now include a sensitivity table (turn off with `--no-sensitivity`). Figures for 1.0 assumption files are unchanged.
- `--max-age-days` now defaults to each file's own review cycle, falling back to 90; an explicit value tightens but never loosens a file's cycle.
- `build_dist.py` writes reproducible archives (fixed timestamps) and removes stale zips before building.

### Migration from 1.0

- **Context packs**: nothing breaks. Packs without the new metadata pass with CTX014 warnings. To clear them, add under the owner and review date of each layer:

  ```markdown
  - **Version:** 1.0
  - **Review every:** 90 days
  - **Confidentiality:** internal
  - **Applies to:** All agents
  ```

  (Arabic: «الإصدار»، «دورية المراجعة: كل 90 يومًا»، «التصنيف: داخلي»، «ينطبق على: جميع الوكلاء»). CI that runs the linter with `--strict` will fail on the warnings until the fields are added.
- **Approval matrices**: CTX018 and CTX020 are errors. If one action appears with two levels, or a Propose row says no approver, fix the table.
- **Assumption files**: no change needed. If you add `ai_operations` and had folded model usage into `gross_margin`, raise `gross_margin` so the cost is not counted twice.
- **Distribution**: `dist/` now also holds `riyada-<version>.zip` and `SHA256SUMS`.

## 1.0.1 (2026-11-19)

Documentation release. No skill, template or script changed; skill versions stay at 1.0.0.

- `ROADMAP.md`: priorities for 1.1, 1.2 and 2.0, and what is not planned.
- Code of conduct and security policy.
- README (English and Arabic): the related-repositories section now says which Riyada workflow runs alongside which course of the Saudi Agentic AI Entrepreneurship Academy, with links to Courses 1 and 2.

## 1.0.0 (2026-11-16)

First release.

- Nine skills: `opportunity-discovery`, `market-research`, `business-planning`, `financial-modeling`, `fundraising`, `go-to-market`, `venture-scaling`, `founder-context`, `agent-operations`.
- Seven-layer context pack and `CLAUDE.md` template, in Arabic and English.
- Eighteen templates in Arabic and English, plus an assumptions file and an investor pipeline sheet.
- Four workflows and two frameworks, in Arabic and English.
- `context_lint.py`: thirteen rules for context packs.
- `build_model.py`: monthly financial model with summary, CSV and Excel output, nine checks, Arabic and English labels.
- Worked example (fictional company Mawja): context pack in both languages and a built model.
- Repository validator, asset sync, distribution builder, unit tests and CI.
