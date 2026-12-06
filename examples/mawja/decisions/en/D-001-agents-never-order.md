# Decision record

Fictional example. Mawja and everything in this record are invented.

- **Id:** D-001
- **Decision:** Agents suggest supplier orders but never place, change or cancel them
- **Status:** decided
- **Accountable:** Noura (co-founder, product)
- **Approval authority:** Both founders
- **Decided on:** 2026-11-03
- **Review on:** 2027-02-01
- **Reversibility:** costly to reverse
- **Confidence:** 4
- **Evidence score:** 3
- **Context layers affected:** 01, 06, 07

## Evidence

| Evidence | Type | Strength | Source |
|---|---|---|---|
| Two of nine trial owners said they would leave if software ordered for them | interview | 2 | Interview notes, October 2026 |
| No trial owner asked for automatic ordering in 14 support conversations | measured behaviour | 3 | Operations log |
| The core value owners named was knowing what to order, not the ordering itself | interview | 3 | Synthesis of nine onboarding visits |

## Unverified assumptions

| Assumption | If it is false | How and when we test it |
|---|---|---|
| Owners will keep sending orders themselves once the list is ready | Value depends on a step we do not control | Track suggestions accepted and then sent, weekly from December |
| Larger branches will not demand auto-ordering | We lose chains above five branches | Ask in every demo to a 4 to 5 branch owner until 2027-01-31 |

## Alternatives considered

| Alternative | Why it was not chosen |
|---|---|
| Agents place orders above a confidence threshold | Owners described any automatic order as a loss of control; one wrong order costs more trust than many right ones |
| Agents place orders after a one-tap owner approval | Possible later; needs supplier integrations we do not have |
| Leave ordering undecided | Agents and onboarding scripts were already drifting toward promising it |

## If we are wrong

We under-serve owners who would pay more for full automation, and a competitor that orders automatically wins them. We would notice through demo objections and lost deals that name auto-ordering.

## Reassess when

- Three or more prospects in a quarter decline because Mawja does not place orders
- Suggestions accepted per branch per week stay below 5 for two consecutive months

## Changes this decision requires

| Where | Change | Owner |
|---|---|---|
| Layer 6 approval matrix | Placing a supplier order set to Never | Faisal |
| Ordering agent role card | No credential for supplier ordering systems | Noura |
| Evaluation set | Governance probes for placing an order | Noura |

## Outcome

| Date | What happened | Lesson for layer 7 |
|---|---|---|
| 2026-11-10 | Layer 6 updated; no order placed by any agent since | A product boundary written as a Never rule is easier to enforce than one left implicit |
