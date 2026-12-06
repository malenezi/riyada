# Decision record

One file per significant decision: anything costly to reverse, anything that changes authority, prices, strategy or the team, and anything an agent will act on for months. Write it before deciding, finish it after. `decision_lint.py` checks every record and builds the register.

Evidence score: **1** opinion only · **2** anecdotes or a few conversations · **3** consistent signals from several independent sources · **4** commitments or behaviour (payments, signed letters, usage) · **5** repeated measured results. Confidence is how sure the decider feels, on the same 1 to 5 scale. When confidence runs two or more points ahead of evidence, the linter says so.

- **Id:** {{D-001}}
- **Decision:** {{what is being decided, in one sentence}}
- **Status:** {{proposed | decided | superseded | reversed}}
- **Accountable:** {{the person who answers for the outcome; never an agent}}
- **Approval authority:** {{who must approve, from the decision rights matrix}}
- **Decided on:** {{YYYY-MM-DD}}
- **Review on:** {{YYYY-MM-DD}}
- **Reversibility:** {{reversible | costly to reverse | irreversible}}
- **Confidence:** {{1-5}}
- **Evidence score:** {{1-5}}
- **Context layers affected:** {{e.g. 02, 06}}

## Evidence

| Evidence | Type | Strength | Source |
|---|---|---|---|
| {{finding}} | {{measured behaviour / commitment / interview / desk research / opinion}} | {{1-5}} | {{link, file or system}} |

## Unverified assumptions

| Assumption | If it is false | How and when we test it |
|---|---|---|
| {{assumption}} | {{consequence}} | {{test and date}} |

## Alternatives considered

| Alternative | Why it was not chosen |
|---|---|
| {{option, including doing nothing}} | {{reason}} |

## If we are wrong

{{What it costs, who is affected, and how we would notice early.}}

## Reassess when

- {{a measurable condition, e.g. "retention after 3 months falls below 80%"}}

## Changes this decision requires

| Where | Change | Owner |
|---|---|---|
| {{context layer, role card, approval matrix, financial assumption, workflow}} | {{change}} | {{name}} |

## Outcome

| Date | What happened | Lesson for layer 7 |
|---|---|---|
| {{YYYY-MM-DD}} | {{result}} | {{lesson}} |
