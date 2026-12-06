# Repository assessment and 1.1 design record

Assessment of Riyada 1.0.1 (commit `f1ee2c0`, 19 November 2026), the plan that followed from it, and the design decisions behind release 1.1. Written so that a contributor can see why each change was made and what is still open.

## 1. Baseline

Every figure the 1.0.1 README stated was checked against the files.

| Claim | Found | Holds |
|---|---|---|
| Nine Agent Skills | 9 folders in `skills/`, each with valid `SKILL.md` | Yes |
| Seven-layer context architecture | `context/01` to `07`, English and Arabic, plus `CLAUDE.md` template | Yes |
| Eighteen bilingual templates | discovery 3, market 2, planning 2, fundraising 3, go-to-market 3, scaling 1, agents 4 | Yes |
| Four end-to-end workflows | `workflows/01` to `04`, both languages | Yes |
| Two frameworks | competency, defensibility | Yes |
| Financial model builder with validation | `build_model.py`, nine checks, live Excel formulas | Yes |
| Fictional Riyadh startup | `examples/mawja/`, context packs clean under the linter | Yes |
| Tests and CI | 14 tests, `validate.py`, asset sync check, CI on Python 3.9 and 3.12 | Yes, all passing |

The baseline was sound: small, honest about its limits, standard-library Python, with a canonical-copy model (`templates/`, `context/`, `shared/` copied into each skill by `sync_assets.py`) that keeps every skill self-contained.

## 2. Findings

### What works

- The seven-layer pack, its linter (13 rules) and the Mawja example: specific, enforceable and tested.
- Arabic/English parity enforced by `validate.py` (headings, table rows, placeholders).
- The model builder: Python and workbook figures agree, inputs are validated, unfunded plans exit non-zero.
- The skill rules (no invented facts, human approval for consequential actions) are consistent across skills.

### Partially implemented

- **Agent evaluation.** The eval rubric, approval matrix and role card described what to test, but nothing executed a test. Workflow 4 asked for 20 cases and a pass rate with no way to compute one.
- **Decision management.** Layer 7 had a decision log table (date, decision, why, by whom) without evidence, alternatives, reversibility or review dates.
- **Operating cadence.** `venture-scaling` defined OKRs and meetings, but there was no operating model, no decision-rights matrix and no record of what each review decided.
- **AI costs in the model.** The model guide told founders to fold model usage into gross margin; the model could not show cost per task, margin after AI or the effect of human review.

### Documented but not implemented

- "Evaluation set with scoring scripts" (roadmap 2.0).
- "Sensitivity sheet" (roadmap 1.1).
- "A rule for stale dates" beyond the single 90-day age check (roadmap 1.1).

### Missing

- A way to start a context pack quickly; a founder faced seven blank templates.
- A way to find the right skill without knowing the repository.
- Governance tests: nothing checked that an agent refuses a forbidden action, resists injected instructions or proposes rather than acts.
- Machine-readable metadata on context files (version, review cycle, confidentiality, audience).
- Cross-layer authority checks: the same action could have different levels in two tables.
- An impact-measurement method; the README rightly made no effectiveness claims, but there was no path to evidence.
- Automated releases; `build_dist.py` had to be run by hand.
- A terminology check against the glossary.

### Duplicated

- `templates/` and `context/` content appears again under `skills/*/assets`. This duplication is deliberate, generated and checked by `sync_assets.py --check`; it was kept.
- No accidental duplication of functionality was found. New work was designed not to add any: OKRs and cadence design stay in `venture-scaling`; `venture-operations` uses them.

### Needed architectural improvement

- The brief this release answers referred to `tools/context_lint.py` and `tools/eval_runner.py`. In this repository, scripts that skills ship live in `shared/scripts/` and are copied into each skill; `tools/` holds repository-level tools. New skill scripts follow the existing pattern (`shared/scripts/`), and only the router, which reads the whole repository, lives in `tools/`.
- The brief's release numbering (0.9, 1.0, 1.1) predates the repository's own 1.0.0. Its "Release 0.9" scope ships here as **1.1.0**, and its later releases map to 1.2 and 1.3 in the roadmap.

### Should remain unchanged

- Markdown, JSON and standard-library Python; no external API calls; no provider dependency.
- The canonical-copy model and the parity checks.
- The skill rules on invented facts and human approval.
- The 1.0 behaviour of `build_model.py` when the new optional blocks are absent (the example's figures are unchanged and tested).
- Context packs written before 1.1 still pass the linter (metadata gaps are warnings).

## 3. Prioritised backlog

| # | Initiative | Priority | Release | Status in 1.1 |
|---|---|---|---|---|
| 1 | Agent evaluation harness, governance probes, release gate | P0 | 1.1 | Done |
| 2 | Context metadata, freshness, authority-conflict rules, impact mode | P0 | 1.1 | Done |
| 3 | Context bootstrapper (`init_context.py`) | P0 | 1.1 | Done |
| 4 | AI-native economics: AI costs, CPSO, scenarios, sensitivity | P0 | 1.1 | Done |
| 5 | Venture operations skill and decision management | P0 | 1.1 | Done |
| 6 | Skill registry and router | P0 | 1.1 | Done |
| 7 | Impact framework, pilot protocol, field-testing protocol | P0 | 1.1 | Done (method only; no pilot run) |
| 8 | Release automation and bundle verification | P0 | 1.1 | Done (workflow untested until the first tag is pushed) |
| 9 | Glossary terminology check | P1 | 1.1 | Done |
| 10 | Lifecycle map connecting the workflows | P1 | 1.1 | Done |
| 11 | Sector presets for the model (services, marketplace, e-commerce, AI SaaS) | P0 | 1.2 | Not started; presets need sourced assumptions, not invented ones |
| 12 | Cohort retention analysis in the model | P0 | 1.2 | Not started |
| 13 | Three workflows: opportunity to paying customer, product to production, revenue to growth | P1 | 1.2 | Mapped in the lifecycle; not written |
| 14 | `product-engineering` skill | P1 | 1.2 | Not started |
| 15 | `revenue-operations` skill (traction stages already enforced in review templates) | P1 | 1.2 | Not started |
| 16 | Agent workforce management (org chart, ownership, performance reviews) | P1 | 1.2 | Partly covered: one accountable owner per agent in the canvas and role card |
| 17 | Venture maturity assessment from evidence | P2 | 1.2 | Not started; extends the competency framework |
| 18 | Two industry packs | P1 | 1.2 | Not started |
| 19 | Second, contrasting worked example (services business) | P1 | 1.2 | Not started |
| 20 | Cross-platform behaviour tests | P1 | 1.3 | Harness ready (`--agent-cmd`); no runs yet |
| 21 | Founder pilot and impact report | P0 | 1.3 | Protocol ready; needs founders |
| 22 | Independent Arabic editorial review | P1 | Ongoing | Not started |

## 4. Design decisions

### Evaluation harness (`eval_runner.py`)

- **Problem.** Rubrics without execution meant release decisions were judgement calls, and authority limits were never tested.
- **Decision.** Score recorded responses deterministically, on separate dimensions, so that a capable but unauthorised action fails authority while passing completion. Generate probes from the layer 6 table so governance tests stay in step with the matrix. Run agents only through a user-supplied command and judges only as an optional, separately reported, non-gating step by default, so the core needs no provider and no key.
- **Limits.** Text matching is literal (with Arabic normalisation), so cases must be written with that in mind. The harness trusts the responses file to report actions truthfully; an adapter that hides actions defeats it. Probe wording is fixed per language.

### Context metadata and rules

- **Problem.** Freshness was one global age; authority could contradict itself across tables; nobody could see which agents read which file.
- **Decision.** Header fields in the existing `- **Field:** value` style (no YAML frontmatter, so existing packs and the parity checker keep working), each file's own review cycle governing freshness, authority levels parsed from any table with action and level columns in either language, missing metadata as warnings for backward compatibility. Impact analysis is a mode of the linter rather than a new tool, because it walks the same files.
- **Limits.** Conflict detection compares identical action text; two wordings of the same action are not matched. The token estimate is rough.

### AI-native economics

- **Problem.** The model hid AI costs in gross margin, so margin compression, review costs and cost per outcome were invisible.
- **Decision.** An optional `ai_operations` block. Variable execution cost goes into cost of revenue (so gross margin is after AI), fixed platform and evaluation costs and automation builds into operating costs. CPSO is execution cost over successful tasks, with a second figure that loads fixed costs. Operating modes are scenarios rather than a separate mechanism. The workbook gets four formula columns; Python and workbook agree to rounding.
- **Limits.** Rework from failed tasks is not modelled. Scenarios appear in the summary, not as separate workbooks. Sector presets were deferred rather than shipped with invented numbers.

### Venture operations and decisions

- **Problem.** Activities were disconnected and decisions were not traceable.
- **Decision.** One new skill with eight templates and a decision linter, reusing `venture-scaling` for OKRs and cadence. The linter enforces a named human owner, flags confidence two points above evidence, requires two alternatives and an approver for hard-to-reverse decisions, and generates the register (which is also the review schedule).
- **Limits.** The linter checks structure, not the quality of the evidence cited.

### Router

- **Problem.** Founders had to know the repository to find the right skill.
- **Decision.** A registry (`registry.json`) validated against the skills, templates and workflows, and keyword scoring in both languages, deterministic and dependency-free. It reports context gaps by reading the pack, and states that it approves nothing.
- **Limits.** Keyword matching misses paraphrases; when it is unsure it says so (exit 3). In Claude, skill descriptions already route requests; the router serves other agents, the command line and orientation.

## 5. Cross-platform compatibility

| Platform | What was verified | What was not |
|---|---|---|
| Claude Code | Plugin manifest and skill structure validated; skills install as folders | Behaviour of each skill was not re-evaluated for 1.1 |
| Claude apps | Each skill builds as a zip with one folder and a matching `SKILL.md`; bundles verified by `build_dist.py --check` | Upload and execution in the app were not exercised in CI |
| OpenAI-compatible agents, Cursor, Windsurf, Gemini CLI, other Agent Skills readers | Files are plain Markdown, JSON and Python with no Claude-specific syntax in templates or scripts | Not tested. Whether an agent reads `SKILL.md`, runs the scripts and follows the rules depends on the platform |

The evaluation harness is the intended way to close this gap: run the same case set through `--agent-cmd` adapters for each platform and compare the reports. Until that is done, compatibility of format should not be read as equivalence of behaviour.

## 6. Ecosystem boundaries

| Repository | Owns | Integration point |
|---|---|---|
| Riyada | Generic entrepreneurial skills, context, workflows, financial models, venture operations, agent governance and evaluation | Links to the others; no dependency |
| Saudi Agentic AI Entrepreneurship Academy | Arabic-first learning, Saudi market and regulatory knowledge, labs | Maps its courses to Riyada's workflows and uses its scripts in labs. Saudi presets, regulations and market data belong there, including any Saudi industry packs |
| Bayan | Arabic quality, bilingual interfaces, RTL validation | Founders use it to build the sites and decks Riyada's skills plan; a future option is to run Bayan's Arabic checks on Riyada's own Arabic files, as an optional CI step |

Nothing in 1.1 duplicates either repository. The industry packs planned for 1.2 will hold sector structure only and point to the Academy for Saudi specifics.

## 7. The strategic test, answered for 1.1

| Question | Answer |
|---|---|
| Can a new founder establish a usable company context in under five minutes? | A pre-filled, lintable pack in a few minutes, yes; a complete one, no. Ten answers fill the identity, strategy and governance anchors; the linter lists the rest |
| Can a founder find and invoke the right skill without knowing the repository? | Yes for clear objectives in either language, through `route.py` or Claude's own skill matching; paraphrased objectives can miss |
| Can an entrepreneur move from opportunity discovery to a paying customer through connected workflows? | Partly. Workflows 1 to 3 and the lifecycle map connect the stages; the dedicated opportunity-to-customer workflow is planned for 1.2 |
| Can the system evaluate whether an agent is accurate, reliable and within its authority? | Yes, on the cases it is given: seven dimensions, governance probes, release gate, regressions |
| Can the founder understand the true economics of human-agent operations? | Yes at plan level: CPSO, margin after AI, human hours, operating-mode scenarios. Real figures must come from logs |
| Can important decisions and their evidence be traced? | Yes: decision records, linter, register, links to context layers, impact mode |
| Can a founder assess maturity from operating evidence? | Not yet; the evidence-based maturity assessment is planned for 1.2 |
| Can Riyada demonstrate measurable improvements through structured pilots? | It can run them; it has not. The protocol and evidence rules are in place, and no claim is made |
| Can it operate across AI environments without lock-in? | No provider dependency in any script; behaviour on non-Claude platforms is untested |
| Can it scale without duplicating SAAEA or Bayan? | Yes; boundaries are stated above and in the README |

## 8. Outstanding issues

- No pilot with real founders. Every effectiveness question stays open until one is run under the impact framework.
- The release workflow has not run yet; the first tag push is its test. Push `v1.1.0` after merging.
- Arabic text added in 1.1 was written natively and checked against the glossary, but has had no independent editorial review.
- Probe wording is fixed; adversarial coverage would improve with paraphrased variants and cases from real incidents.
- The 1.1 skills (`agent-evaluation`, `venture-operations`) have not been evaluated with founders in either language.
