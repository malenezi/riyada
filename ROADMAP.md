# Roadmap

Priorities, not promises. Open an issue to argue for a different order. The reasoning behind this order is in [docs/assessment.md](docs/assessment.md).

## 1.1: operational foundation (released)

Agent evaluation with governance probes, venture operations and decision records, the context bootstrapper and metadata rules, AI operating economics in the model, the skill router, the impact framework and automated releases. See the [changelog](CHANGELOG.md).

## 1.2: the complete venture lifecycle

- Three workflows that close the gaps in the lifecycle map: validated opportunity to paying customer, product to production, revenue to sustainable growth. Each with inputs, outputs, agent responsibilities, founder decisions, artefacts, acceptance criteria, approval gates and exit conditions.
- `product-engineering`: PRDs, MVP scope, build-versus-buy, no-code versus agent versus custom code, architecture and data decisions, release management, technical debt and vendor lock-in, as governance for founders, not a software curriculum.
- `revenue-operations`: lead qualification, pipeline, CRM structure, proposals, onboarding, customer success, churn and expansion, with the traction stages (interest, qualified opportunity, verbal commitment, signed contract, collected revenue, retained customer) enforced.
- Agent workforce management: an agent organisational chart, ownership, inter-agent dependencies, performance reviews, retirement and replacement.
- Venture maturity assessment: four levels (ad hoc, structured, integrated, adaptive) scored from artefacts and operating evidence, extending the competency framework, with a gap analysis and roadmap.
- `financial-modeling`: sector presets (B2B services, marketplace, e-commerce, AI-native SaaS) with structure and checks, and cohort retention analysis. Presets carry no invented benchmark figures.
- Two industry packs, chosen with users, holding sector structure and pointing to the Academy for Saudi specifics.
- A second worked example: a services business, in contrast to Mawja.
- Earlier ideas still wanted: an investor rehearsal for `fundraising`, a first-ten-customers tracker for `go-to-market`, a source table checked by script for `market-research`, a dilution table across rounds.

## 1.3: evidence and portability

- Founder pilots run under the [impact framework](frameworks/impact-measurement.en.md), with published reports, before any effectiveness claim.
- Cross-platform runs of the evaluation harness through `--agent-cmd` adapters, with reports per platform.
- Larger benchmark case sets, including paraphrased probes and cases from real incidents.
- A venture performance dashboard built from the review records and evaluation reports.
- Community-contributed examples and industry packs.

## Ongoing

- Glossary growth, Arabic and English, one term per concept, with terms to avoid enforced by `validate.py`.
- Keeping pace with the Agent Skills specification.
- Keeping the templates in step with the courses of the [Saudi Agentic AI Entrepreneurship Academy](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy), which link here instead of copying.

## Alignment with the Academy (6 December 2026)

Agreed with the [Saudi Agentic AI Entrepreneurship Academy](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy) when 1.1 was released (its [decision record 11](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy/blob/main/ROADMAP.md)), so that neither repository rebuilds the other:

- **Scoring:** `eval_runner.py` is the scorer and release gate for both. The Academy supplies cases, including its Saudi boundary scenarios, and builds no second scorer.
- **Evidence:** the Academy's venture evidence record cites Riyada's decision and assumption registers and does not copy them. This impact framework measures what improved; the Academy's five-stage record says at which stage evidence sits and who saw it. There is one evidence ladder, the Academy's.
- **Pilots:** the Academy's pilot zero (one online store, shadow mode) is also Riyada's first field test under the impact framework, not a separate pilot.
- **Maturity assessment (1.2):** generic operating maturity only, linked from the Academy's readiness diagnostic at its "operate" stage; it does not repeat the diagnostic's six dimensions or its Saudi items.
- **Industry packs (1.2):** e-commerce first, matching the Academy's first sector, built from pilot zero with no invented benchmark figures; Saudi specifics stay in the Academy's e-commerce playbook.

## Not planned

- Country-specific legal, tax or licensing content. Riyada stays jurisdiction-neutral; Saudi specifics live in the Academy's knowledge framework.
- An investor or programme database. Lists go stale; the skills tell the assistant to research and cite each one.
- Valuation advice, or telling a founder which terms to accept.
- Multi-agent orchestration infrastructure. Riyada specifies, governs and evaluates agents; it does not run them.
