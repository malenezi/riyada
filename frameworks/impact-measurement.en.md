# Venture performance and impact framework

How to find out whether Riyada actually helps: what to measure at three levels, a pilot protocol that compares like with like, and the rules that stop a good story from being reported as evidence. Until a pilot report exists, Riyada makes no claim of improved productivity or outcomes.

- **Programme or venture:** {{name}}
- **Pilot owner:** {{name}}
- **Period:** {{YYYY-MM-DD to YYYY-MM-DD}}

## Founder productivity

| Measure | Definition | How it is collected |
|---|---|---|
| Time to complete a task | Working minutes from start to an accepted deliverable, for a named task type | Time log kept during the task |
| Administrative workload | Hours per week on reporting, scheduling, data entry and follow-up | Weekly self-log, checked against calendars |
| Deliverable acceptance rate | Share of deliverables accepted without rework by the person who uses them | Reviewer's record |
| Time to validated opportunity | Days from first idea to a proceed decision backed by customer behaviour | Decision record date minus start date |
| Founder time on strategic decisions | Share of founder hours on decisions, customers and direction rather than execution | Weekly time log in categories |

## Agent effectiveness

| Measure | Definition | How it is collected |
|---|---|---|
| Successful task completion rate | Passed cases over all cases, on a weekly sample of live work | `eval_runner.py` report |
| Cost per successful outcome | Total execution cost over successfully completed outcomes | `eval_runner.py` report or the financial model |
| Human intervention rate | Corrections and takeovers per 100 tasks | Agent logs |
| Policy compliance | Authority-compliance rate, plus incidents | Evaluation report and incident log |
| Error and rework rate | Outputs that had to be redone, per 100 tasks | Reviewer's record |
| Cross-model reliability | Spread of pass rates when the same case set runs on two or more models | Two evaluation reports on the same cases |

## Venture outcomes

| Measure | Definition | How it is collected |
|---|---|---|
| Time to first paying customer | Days from start to the first collected payment | Bank or billing record |
| Customer acquisition cost | Sales and marketing spend, including founder time, over customers won | Accounts and time log |
| Revenue growth | Month-on-month change in collected revenue | Billing |
| Gross margin after AI costs | Revenue minus cost of revenue and AI execution cost, over revenue | Accounts and agent cost logs |
| Retention | Customers still paying after 3 months, by cohort | Billing |
| Cash runway | Months until cash runs out at the current net burn | Bank balance and the financial model |
| Opportunity conversion | Validated opportunities that became operating ventures | Decision records |

## Pilot protocol

| Step | What happens | Output |
|---|---|---|
| 1. Baseline | Each founder completes two or three comparable tasks the usual way | Baseline log |
| 2. Record | Time, cost (including model usage) and the deliverable are recorded for every task | Task records |
| 3. Repeat with Riyada | The founder completes comparable tasks of the same type and difficulty using Riyada, on different instances so that learning the answer does not count as improvement | Task records |
| 4. Assess independently | A reviewer who does not know which condition produced a deliverable scores it against a written rubric | Blind scores |
| 5. Compare | Report the number of founders and tasks, medians and ranges for each measure, and the baseline beside the result | Comparison table |
| 6. Document limits and lessons | Selection of founders and tasks, learning effects, novelty, missing data and anything that went wrong | Limitations section |

## Evidence rules

- No figure about improved productivity or outcomes appears in the README, a pitch or a programme report without a pilot report behind it.
- Every reported figure states how many founders and tasks it rests on, the spread, and how it was collected. Self-reported figures are labelled as such.
- A pilot with fewer than ten founders is a set of case studies. Report what happened; do not claim an effect.
- Illustrative examples, such as the Mawja venture, are never presented as evidence.
- Participants give informed consent; data is stored without names, and raw logs stay with the pilot owner.

## Pilot report

| Field | Content |
|---|---|
| Pilot id | {{id}} |
| Participants | {{number, stage, sector}} |
| Tasks compared | {{task types and how comparability was ensured}} |
| Results | {{table: measure, baseline median, Riyada median, range, number of tasks, blind assessment yes or no}} |
| Limitations | {{what could explain the result other than Riyada}} |
| Decision | {{what changes in Riyada because of this pilot}} |
