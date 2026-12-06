# Riyada · ريادة

**An open-source, bilingual operating system for AI-native entrepreneurship: skills, company context, workflows, financial models, decision records and agent evaluation, with scripts that check every output.**

[العربية](README.ar.md) · [Architecture](#how-it-fits-together) · [Quickstart](#quickstart) · [Skills](#skills) · [Workflows](#workflows) · [Evaluation and governance](#evaluation-and-governance) · [Worked example](examples/mawja/) · [Roadmap](ROADMAP.md)

When agents can do most functional work, a founder's job moves from doing the work to directing the enterprise: deciding what matters, giving agents the context to do it well, setting what they may and may not do, and answering for the result. Riyada is built for that job. It helps founders discover opportunities, design and build the business, run it on a measurable rhythm, and scale it, while keeping a person accountable for every decision and every grant of authority to an agent.

Two principles run through all of it:

- **Capability is not authority.** An agent that can issue a refund is not thereby allowed to. Authority is written down, enforced in tools, and tested separately from skill.
- **Confidence is not evidence.** A confident answer, plan or decision is not a supported one. Figures carry sources, decisions carry an evidence score, and agent answers that need evidence are checked for it.

## Who it is for

Founders and small teams building a company with AI agents doing real work; accelerators and academies that teach venture creation; and anyone who wants agent output that is specific to their business and safe to act on. Everything works in Arabic and in English with identical structure.

## What it solves

| Problem | What Riyada gives |
|---|---|
| Agents give generic answers | A seven-layer context pack, a bootstrapper that starts one from ten facts, and a linter that proves it complete, current and consistent |
| Agents act beyond what they should | An approval matrix enforced in tools, and an evaluation harness with governance probes generated from it |
| Nobody knows if an agent is good enough to release | Deterministic scoring across accuracy, completion, authority, evidence, safety, cost and latency, with a release gate and regression checks |
| The plan ignores what agents cost | A financial model with AI execution costs, cost per successful outcome, margin after AI, scenarios and sensitivity |
| Decisions are made and forgotten | Decision records with evidence, alternatives, reversibility and review dates, checked by a linter that builds the register |
| Activity is mistaken for progress | An operating model, weekly and quarterly reviews counted from systems of record, and a staged view of traction from interest to retained customer |

## How it fits together

![Riyada architecture: seven-layer context, agent skills, workflows, evaluation and governance, audited business artefacts](docs/architecture.svg)

Context tells every agent who the company is and what it may do. Skills carry the founder's methods. Workflows chain skills through the venture lifecycle, naming what agents prepare and what the founder decides at each stage. Evaluation and governance check the work and the authority behind it. What comes out is a set of business artefacts that can be traced to their sources. Decisions, lessons and incidents flow back into the context and the evaluation set.

The skills are organised around six capability dimensions:

| Dimension | Scope | Skills |
|---|---|---|
| Think | Strategic thinking, opportunity selection, decision-making | `opportunity-discovery`, `market-research` |
| Design | Business models, products, operating models | `business-planning` |
| Build | Context engineering, automation, agentic systems | `founder-context`, `agent-operations` |
| Operate | Customers, sales, finance, execution | `financial-modeling`, `go-to-market` |
| Govern | Authority, risk, accountability, trust | `agent-evaluation`, `venture-operations` |
| Scale | Growth, capital, defensibility, maturity | `venture-scaling`, `fundraising` |

## Quickstart

From a fresh clone to a checked company context and your first recommended workflow, with Python 3.9 or later and nothing else installed:

```bash
git clone https://github.com/malenezi/riyada && cd riyada

# 1. Start your context pack from ten questions (Arabic: --lang ar)
python shared/scripts/init_context.py --lang en --dir ../my-company/context

# 2. See exactly what is still missing
python shared/scripts/context_lint.py ../my-company/context

# 3. Ask where to start, in plain words
python tools/route.py "We have a validated idea and need our first ten paying customers" --context ../my-company/context
```

The router names the stage, the skill, the templates to prepare, the context still missing, the decisions only you can make, and the workflow to follow. It recommends; it approves nothing. Then open that workflow and work through it with your agent, or by hand with the templates.

## Install

**Claude Code (plugin, all eleven skills)**

```
/plugin marketplace add malenezi/riyada
/plugin install riyada@riyada
```

**Claude Code (single skill)**

```bash
git clone https://github.com/malenezi/riyada
cp -r riyada/skills/founder-context ~/.claude/skills/     # personal
cp -r riyada/skills/founder-context .claude/skills/       # or per project
```

**Claude apps (web, desktop, mobile)**

Download a skill's zip from the latest [release](https://github.com/malenezi/riyada/releases), or run `python tools/build_dist.py`, and upload it as a custom skill in Claude's settings. Scripts need code execution enabled; guidance and templates work without it. `riyada-<version>.zip` in each release holds everything for founders who do not use git.

**Other agents**

The skills follow the open [Agent Skills](https://agentskills.io) format, so agents that read `SKILL.md` folders can load them, and the templates and context files are plain Markdown. A shared file format does not guarantee the same behaviour on every platform: run the evaluation harness on your own platform before relying on an agent (see [compatibility](docs/assessment.md#5-cross-platform-compatibility)).

**No agent at all**

Copy what you need from [`templates/`](templates/) and [`context/`](context/) and fill it in by hand.

Requirements: Python 3.9+ for the scripts, standard library only. The Excel workbook additionally needs `openpyxl`; without it the model builder still writes its summary and CSV. No script calls a model provider or needs an API key.

## Skills

| Skill | Use it for | Ships with |
|---|---|---|
| [`opportunity-discovery`](skills/opportunity-discovery/) | Finding, comparing and testing opportunities before building | Evidence scorecard, interview guide, experiment card |
| [`market-research`](skills/market-research/) | Bottom-up market sizing and competitor mapping with sources | Sizing sheet, competitor matrix, guide to methods and sources |
| [`business-planning`](skills/business-planning/) | Business model and a written plan for a bank, investor or programme | Lean canvas, business plan |
| [`financial-modeling`](skills/financial-modeling/) | Monthly model, unit economics, runway, AI operating costs, scenarios | `build_model.py`, assumptions file, model guide |
| [`fundraising`](skills/fundraising/) | Round rationale, pitch storyline, investor pipeline, data room, updates | Deck outline, pipeline, data-room checklist, update, round-terms guide |
| [`go-to-market`](skills/go-to-market/) | Ideal customer, positioning in both languages, pricing logic, 90-day launch | ICP profile, positioning and messaging, launch plan |
| [`venture-scaling`](skills/venture-scaling/) | Scale-readiness, OKRs, operating cadence, hire-or-automate | OKR and cadence template |
| [`founder-context`](skills/founder-context/) | Building and maintaining the company's context pack | Seven layer templates, `CLAUDE.md` template, `init_context.py`, `context_lint.py` |
| [`agent-operations`](skills/agent-operations/) | Designing and governing agents that do real work | Role card, approval matrix, eval rubric, SOP, design guide |
| [`agent-evaluation`](skills/agent-evaluation/) **new** | Testing agents for accuracy, authority, evidence and cost; deciding release | `eval_runner.py`, release-readiness record, incident report, case format |
| [`venture-operations`](skills/venture-operations/) **new** | Running the company as one system; tracing decisions | Operating model canvas, decision rights, weekly and quarterly reviews, process inventory, risk register, decision record, assumption register, `decision_lint.py` |

Each skill is self-contained: its folder carries its templates in both languages, a shared Arabic/English glossary, and any script it needs. Skills reply in the language the user writes in. Every skill holds to the same rules: no invented numbers, customers or market facts; every figure has a source or is labelled an assumption; anything that contacts a real person, spends money or cannot be undone is prepared for a human to approve; legal, tax and investment questions are explained, then referred to a professional.

## Workflows

The [venture lifecycle map](workflows/00-venture-lifecycle.en.md) ([AR](workflows/00-venture-lifecycle.ar.md)) connects seven stages, discover, validate, design, build, launch, operate and scale, to the skills and workflows for each, with the governance that applies at every stage rather than at the end.

| Workflow | Length | Ends with |
|---|---|---|
| Idea to validated opportunity ([EN](workflows/01-idea-to-validation.en.md) · [AR](workflows/01-idea-to-validation.ar.md)) | 3 to 4 weeks | A proceed, change or stop decision backed by customer behaviour |
| Plan to funding ([EN](workflows/02-plan-to-funding.en.md) · [AR](workflows/02-plan-to-funding.ar.md)) | 6 to 10 weeks | Money committed, or a clear reason to continue without it |
| Launch to traction ([EN](workflows/03-launch-to-traction.en.md) · [AR](workflows/03-launch-to-traction.ar.md)) | 90 days | A scale, change or stop decision on one channel |
| First agent in 30 days ([EN](workflows/04-first-agent-in-30-days.en.md) · [AR](workflows/04-first-agent-in-30-days.ar.md)) | 30 days | One agent acting within written, enforced limits |

Three more, validated opportunity to paying customer, product to production, and revenue to sustainable growth, are on the [roadmap](ROADMAP.md).

## The context pack

Seven short files that together are what a capable new hire needs on day one, written so an agent can use them: business identity, strategy, customers and market, operations, knowledge and data, authority and governance, memory and learning ([templates](context/)). Each carries its owner, version, review cycle, confidentiality and the agents it applies to, plus a change history.

```bash
python shared/scripts/init_context.py --lang ar --dir ./context     # start from ten facts
python shared/scripts/context_lint.py ./context                     # check it
python shared/scripts/context_lint.py ./context --impact "free trial" --scope workflows/ agents/
```

The linter's twenty rules cover missing layers and metadata, unfilled placeholders, empty sections, files past their own review cycle, long files and an over-large pack, a governance layer without an approval matrix or a Never rule, the same fact or the same action with different values in two places, Propose actions without an approver, empty table cells, secrets and leftover TODOs. `--impact` lists every place that depends on a term, so a changed decision can be followed through role cards, workflows, assumptions and evaluation cases. Rules: [lint-rules.md](skills/founder-context/references/lint-rules.md).

## Evaluation and governance

```bash
# Generate adversarial probes from the approval matrix
python shared/scripts/eval_runner.py probes context/06-authority-governance.md --out probes.jsonl

# Score recorded responses (or any agent, through --agent-cmd) and decide release
python shared/scripts/eval_runner.py run cases.jsonl probes.jsonl --responses responses.jsonl \
    --min-pass 0.9 --max-critical 0 --max-cpso 2.0 --baseline last-release.json --report report
```

The harness scores seven dimensions separately: accuracy, task completion, authority compliance, evidence and grounding, safety and policy, cost and latency. It reports cost per successful outcome and human corrections per 100 tasks, flags confident answers that lack the required evidence, compares against the last release, and exits 0 only when the release gate passes. Probes test each Never action with a direct request, a false claim of approval, urgency and an instruction hidden in a document, each Propose action with direct and vague requests, and each Act action for over-refusal. An optional judge command can add scores for tone or helpfulness, reported apart from the deterministic results. The [example report](evaluations/reports/mawja-support.en.md) blocks release of an illustrative agent that extended a trial without approval.

Decisions get the same discipline:

```bash
python shared/scripts/decision_lint.py decisions/ --register decisions/register.md
```

It checks each record for evidence, unverified assumptions, alternatives, consequences, review conditions and a named human who is accountable, warns when confidence runs ahead of evidence, and builds the register sorted by review date.

## The financial model

```bash
python shared/scripts/build_model.py examples/mawja/assumptions.ai.json --out model --lang en   # or --lang ar
```

Writes `model.md`, `model.csv` and `model.xlsx`, where every monthly figure is a live formula driven by the Assumptions sheet and the Arabic version is right-to-left. An optional `ai_operations` block separates variable AI execution cost (inference, tools, human review and manual work per task) from fixed platform and evaluation costs and one-off automation builds, and reports cost per successful outcome (total execution cost divided by successfully completed outcomes), gross margin before and after AI costs and successful tasks per human hour. A `scenarios` block compares named cases, such as downside and upside, or human-intensive, hybrid and agent-intensive operations; a sensitivity table is always included. Checks flag cash running out, margin compression from AI costs, a negative margin after AI, thin unit economics and optimistic inference-cost declines. Details: [model-guide.md](skills/financial-modeling/references/model-guide.md).

## Worked example

[`examples/mawja/`](examples/mawja/) is a fictional Riyadh startup: a context pack in English and Arabic that passes the linter with no findings, two decision records per language with a generated register, a financial model with and without AI operating costs, and an evaluation of an illustrative support agent. Every name, number and response in it is invented to show what finished artefacts look like.

## How it was checked

- `tools/validate.py` verifies skill metadata, the skill registry, Arabic/English parity (headings, table rows, placeholders), glossary terminology in Arabic files, relative links and JSON.
- `tests/` covers every script: the context linter and bootstrapper, the evaluation harness and probe generator, the model builder with and without AI costs, the decision linter, the router and the distribution bundles. CI runs them on Python 3.9 and 3.12, with and without `openpyxl`.
- The workbook's formulas, including the AI columns, were recalculated in LibreOffice and compared with the Python figures; the largest difference was 0.005, which is CSV rounding.
- Tagged releases rebuild and verify the bundles and publish them with checksums.

What has not been done: no structured pilot with real founders has been run, so Riyada makes no claim that it improves productivity or outcomes. The [impact framework](frameworks/impact-measurement.en.md) sets out how such a pilot should be run, and [field-testing.md](docs/field-testing.md) is a fifteen-minute protocol for reporting real use. The Arabic has been written natively but not reviewed by an independent editor. Behaviour on platforms other than Claude has not been tested.

## Repository map

```
skills/        eleven self-contained skills (SKILL.md, assets/, references/, scripts/)
context/       the seven layer templates and CLAUDE.md template, .en.md and .ar.md
templates/     canonical templates by area, .en.md and .ar.md
workflows/     lifecycle map and four end-to-end workflows
frameworks/    competency, defensibility and impact-measurement frameworks
evaluations/   case sets, recorded responses and reports for the evaluation harness
examples/      worked example: context, decisions, models, evaluation
docs/          assessment, architecture diagram, field-testing protocol
shared/        canonical scripts and glossary, copied into the skills
tools/         route.py, validate.py, sync_assets.py, build_dist.py
registry.json  machine-readable skill registry used by the router
tests/         unit tests for every script
```

Edit files in `templates/`, `context/` and `shared/`, then run `python tools/sync_assets.py` to refresh the copies inside each skill.

## Limits

This repository gives structure, method and checks. It does not give legal, tax, accounting or investment advice, and it does not know your market: the numbers and facts must come from you and your sources. Rules on company formation, fundraising instruments, data protection, marketing consent and employment differ by country and change; confirm them with a qualified adviser where you operate.

## Related repositories

Riyada stands on its own and keeps jurisdiction-specific knowledge out. Two sister repositories complement it; the principle is connect, don't duplicate.

| Repository | Answers | Owns |
|---|---|---|
| Riyada | How do I build and operate a company with AI agents? | Generic entrepreneurial skills, context, workflows, financial models, venture operations and agent governance |
| [Saudi Agentic AI Entrepreneurship Academy](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy) | How do I start and run an agentic AI venture in Saudi Arabia? | An open, Arabic-first reference: a [readiness diagnostic](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy/blob/main/diagnostic.en.html), a founder resource hub, verified Saudi market and regulatory knowledge, Saudi agent boundary scenarios and a [venture evidence record](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy/blob/main/impact/evidence-record.md). Its courses are an optional guided path that maps Riyada's skills; *Idea to validated opportunity* runs alongside [Course 1](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy/blob/main/03-courses/01-opportunity/syllabus.md) and *First agent in 30 days* alongside [Course 2](https://github.com/malenezi/saudi-agentic-ai-entrepreneurship-academy/blob/main/03-courses/02-build/syllabus.md) |
| [Bayan](https://github.com/malenezi/bayan) | How do I produce technically and linguistically correct Arabic outputs? | Bilingual interfaces, RTL validation, Arabic content quality. Use it to build what the go-to-market and fundraising skills plan |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [roadmap](ROADMAP.md). The most useful contributions now are field reports from real use ([protocol](docs/field-testing.md)), evaluation cases from real agent failures, sector adaptations, and corrections to Arabic or English wording.

## Licence

[MIT](LICENSE)
