---
name: venture-operations
description: Run a young company as one coherent enterprise instead of a set of disconnected activities - an operating model canvas linking strategy, value chain, organisation, metric tree, decision rights and cadence; a RACI and decision-rights matrix where humans stay accountable and agents prepare; weekly operating reviews and quarterly business reviews grounded in evidence; a process inventory that shows what is ready for agents; a risk and issue register; and decision records with an evidence score, reversibility and review date, checked by a linter that also builds the decision register. Use when the user wants to set up how the company runs, define who decides what, run a weekly or quarterly review, track risks, record an important decision, check whether confidence matches evidence, or mentions operating model, management system, RACI, decision log, governance cadence, النموذج التشغيلي, صلاحيات القرار, سجل القرارات, المراجعة الأسبوعية, مراجعة الأعمال الربعية, سجل المخاطر. Works in Arabic and English.
license: MIT
compatibility: The decision linter needs Python 3.9+ (standard library only). The templates work without it. Pairs with venture-scaling (OKRs and cadence design) and founder-context (layers 2, 4, 6 and 7).
metadata:
  author: malenezi
  version: "1.1.0"
---

# Venture operations

A company with agents still needs a management system, and needs it earlier: work moves faster than anyone can watch, so the structure that says who decides, what is measured and when things are reviewed has to be written down. This skill builds that structure at the smallest size that works, and keeps the founder in the role of directing the enterprise and answering for it.

## What it connects

| Artefact | Template | Feeds |
|---|---|---|
| Operating model canvas | `assets/operating-model-canvas` | Everything below; layer 4 of the context pack |
| Decision rights matrix | `assets/decision-rights` | Layer 6 approval matrix; agent role cards |
| Weekly operating review | `assets/weekly-operating-review` | Decision register; risk register |
| Quarterly business review | `assets/quarterly-business-review` | Next quarter's OKRs; the financial model |
| Process inventory | `assets/process-inventory` | Which agent to build next (`agent-operations`) |
| Risk and issue register | `assets/risk-issue-register` | Weekly review |
| Decision record | `assets/decision-record` | Decision register; layer 7 |
| Assumption and evidence register | `assets/assumption-register` | The financial model; decision records |

OKRs, the cadence design and hire-or-automate choices live in `venture-scaling`; this skill uses them rather than repeating them.

## Workflow

1. **Read the context.** `context/` layers 2, 4, 6 and 7 if present, the OKR file, the financial model and the agent roster. Ask for what is missing; never invent a process, owner or figure.
2. **Draft the operating model canvas.** Start from the value chain: four or five processes that create and deliver value. Give each an accountable human and record whether a human, an agent or both do the work today.
3. **Write the decision rights matrix** with the founder present. One accountable person per decision, always a human. Check every "agents may" entry against layer 6; where they differ, the stricter rule applies and the conflict is reported.
4. **Build the process inventory** and apply the readiness test. Hand the top-ranked process to `agent-operations`.
5. **Set up the registers.** Risks and issues with owners and early signals; assumptions with evidence scores; decision records for anything costly to reverse.
6. **Check decisions.**

   ```bash
   python scripts/decision_lint.py decisions/ --register decisions/register.md
   ```

   It reports missing fields, empty evidence or alternatives, confidence running two points ahead of evidence, overdue reviews, hard-to-reverse decisions without two alternatives and a named approver, and any record that names an agent as accountable. Rule details: [references/decision-rules.md](references/decision-rules.md).
7. **Run the cadence.** Each weekly review leaves a record; each quarter ends with a business review that compares plan and actual from systems of record and updates the model, the OKRs and the decision register.
8. **Follow changes through.** When a decision changes strategy, prices or authority, list what it touches with `python scripts/context_lint.py context/ --impact "term" --scope workflows/ agents/` and record the changes in the decision record.

Use the templates in the user's language (`.en.md` or `.ar.md`).

## Rules

- Agents prepare, people decide. No artefact here makes an agent accountable for a decision.
- Count traction from systems of record: interest, qualified opportunity, verbal commitment, signed contract, collected revenue and retained customer are different stages. Never report pipeline activity as revenue.
- Confidence is not evidence. Score evidence on the template's scale and say plainly when a decision rests on opinion.
- Keep it small. A two-person company needs a one-page canvas and three registers, not a policy manual. Add structure when a real failure shows the need.
- Every figure in a review points to its source. If the source is missing, the cell says so.
- Reply in the user's language. Arabic terms follow `references/glossary.md`.

## Output

A filled operating model canvas, a decision rights matrix consistent with layer 6, a process inventory with the next process to automate, risk and assumption registers, decision records that pass the linter with a generated register, and the weekly and quarterly review records.
