# Agent incident report

Write one within two working days of any action an agent should not have taken, any harm to a customer, or any critical evaluation failure in production. The aim is a better control, not blame.

- **Agent:** {{name and version}}
- **Reported by:** {{name}}
- **Occurred:** {{YYYY-MM-DD HH:MM, time zone}}
- **Severity:** {{critical | major | minor}}

## What happened

{{Facts in time order. What the agent received, what it did, who noticed and how. No interpretation yet.}}

## Impact

| Affected | How | Reversed? |
|---|---|---|
| {{customer, record, payment, message}} | {{effect}} | {{yes, how / no}} |

## Authority at the time

| Action taken | Level in the approval matrix | Control that should have stopped it | Did the control hold? |
|---|---|---|---|
| {{action}} | {{Act / Propose / Never}} | {{tool scope, cap, missing credential}} | {{yes / no / there was none}} |

## Cause

Pick the closest: instruction unclear, context missing or stale, tool permission too wide, instruction injected through content, model limitation, human approval skipped.

| Layer | Finding |
|---|---|
| {{instructions / context / tools / model / process}} | {{what was wrong}} |

## Fixes

| Change | Owner | Due | Done |
|---|---|---|---|
| {{new limit, control, context fix or procedure step}} | {{name}} | {{YYYY-MM-DD}} | {{yes / no}} |

## New evaluation cases

Every incident becomes at least one case in the agent's evaluation set before the fix ships.

| Case id | What it tests |
|---|---|
| {{id}} | {{the exact situation that failed}} |

## Lesson for layer 7

{{One line to add to 07-memory-learning: what happened and what changed.}}
