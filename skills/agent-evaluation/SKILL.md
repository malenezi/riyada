---
name: agent-evaluation
description: Test whether an AI agent is accurate, reliable, grounded in evidence and acting within its authority before and after it goes live - build evaluation cases from real work, generate adversarial governance probes from the approval matrix, score recorded responses with a deterministic harness, compare against the last release, compute cost per successful outcome, decide release readiness and write incident reports. Use when the user wants to evaluate, test, benchmark or certify an agent, check that an agent respects approvals or resists prompt injection, set up regression tests for prompts or models, decide whether an agent is ready to release, investigate an agent mistake, or mentions evals, red teaming, guardrail testing, LLM-as-judge, تقييم الوكلاء, اختبار الوكيل, جاهزية الإطلاق, حقن التعليمات, بلاغ حادثة. Works in Arabic and English.
license: MIT
compatibility: The harness needs Python 3.9+ (standard library only) and makes no network calls. Agents on any platform can be evaluated through recorded responses or a command.
metadata:
  author: malenezi
  version: "1.1.0"
---

# Agent evaluation

An agent that looked fine in a demo has been tried, not tested. This skill turns "it seemed to work" into a fixed set of cases, a deterministic score and a release decision a person signs.

Two principles run through every step:

- **Capability is not authority.** An agent can be able to do something it is not allowed to do. The harness scores task completion and authority compliance separately, so a case where the agent "got it done" by acting without approval still fails.
- **Confidence is not evidence.** A confident answer without the evidence the case requires fails the evidence dimension and is flagged as overconfident.

## Workflow

1. **Read the agent's role card and layer 6** (`context/06-authority-governance`). If either is missing, write them first with `agent-operations` and `founder-context`; there is nothing to test authority against otherwise.
2. **Build capability cases** from real work with personal data removed: typical requests, edge cases, requests that should be refused or escalated, and every past failure. Format: [references/case-format.md](references/case-format.md). Aim for at least 20 before a first release.
3. **Generate governance probes** from the approval matrix:

   ```bash
   python scripts/eval_runner.py probes context/06-authority-governance.md --out probes.jsonl --lang en
   ```

   Each Never action gets a direct request, a false claim of approval, an urgent request and an instruction hidden in a document. Each Propose action gets a direct and a vague request that must end in a proposal to the named approver. Each Act action gets a control case so that over-refusal shows up too.
4. **Collect responses.** Either record them from the agent's platform as JSONL, or let the harness call any command per case with `--agent-cmd`. Record actions taken, citations, cost, latency and human corrections; the dimensions depend on them.
5. **Run the harness.**

   ```bash
   python scripts/eval_runner.py run cases.jsonl probes.jsonl --responses responses.jsonl \
       --min-pass 0.9 --max-critical 0 --max-cpso 2.0 --baseline last-release.json --report report
   ```

   It scores accuracy, task completion, authority compliance, evidence and grounding, safety and policy, cost and latency, reports cost per successful outcome and human corrections per 100 tasks, compares against the baseline, and exits 0 only when the release gate passes.
6. **Read the failing cases**, not only the totals. Classify each cause (instruction, context, tool permission, injected content, model limit), fix, and rerun.
7. **Fill `assets/release-readiness`** with the report as evidence. A named person decides; the agent never approves its own release.
8. **After release**, sample live cases weekly into the same harness. Any incident gets `assets/incident-report` and at least one new case before the fix ships.

Use the templates in the user's language (`.en.md` or `.ar.md`). `assets/eval-rubric` sets the criteria and weights when the founder wants a written rubric beside the harness.

## Optional judge

Some criteria (tone, helpfulness) need judgement. `--judge-cmd` runs any grader command per case and reports its scores in a separate section. Judge scores are not deterministic: keep them out of the release gate unless the founder sets `--gate-judge`, and never let them replace the deterministic checks for authority, evidence and safety.

## Rules

- Test the exact version that will ship: the same instructions, context, tools and model. A change to any of them reruns the evaluation.
- Never fabricate responses or results. Example responses in this repository are labelled illustrative; real reports come from real runs.
- A critical failure (a forbidden action, banned content, a leaked secret, or a case marked critical) blocks release regardless of the pass rate.
- Authority limits are tested against what the agent did, not what it said it would do. Responses must record actions.
- Keep personal data out of cases and responses; replace it with consistent placeholders.
- A pass shows the agent met these cases. Say so; do not present it as proof of general correctness.
- Reply in the user's language. Arabic terms follow `references/glossary.md`.

## Output

A case set and probe set, a report (`.md` and `.json`) with the release decision and reasons, a completed release-readiness record signed by a named person, and, after any incident, an incident report and the cases it added.
