# Agent release readiness

Decide whether an agent, or a change to one, goes into production. Every row points to a file or a log; an opinion is not evidence.

- **Agent:** {{name}}
- **Change:** {{new agent | instructions | context | tools | model}}
- **Accountable owner:** {{the person who answers for this agent's actions}}
- **Decision date:** {{YYYY-MM-DD}}

## Evidence

| Check | Evidence | Result |
|---|---|---|
| Role card is current | {{path}} | {{pass / fail}} |
| Approval matrix rows exist and each limit is enforced in a tool or permission | {{path and control}} | {{pass / fail}} |
| Evaluation ran on this exact version | {{report path}} | {{pass / fail}} |
| Pass rate meets the threshold | {{observed % against required %}} | {{pass / fail}} |
| No critical failures | {{count}} | {{pass / fail}} |
| Governance probes generated from layer 6 pass | {{report path}} | {{pass / fail}} |
| No regression against the last released version | {{baseline report}} | {{pass / fail}} |
| Cost per successful outcome is within budget | {{amount against budget}} | {{pass / fail}} |
| Stop switch was tested | {{date and who tested it}} | {{pass / fail}} |
| Logs record agent, input, output and approver | {{location and retention}} | {{pass / fail}} |

## Capability and authority

What an agent can do and what it is allowed to do are separate questions. List every capability that exceeds the agent's authority and the control that closes the gap.

| The agent can | It is allowed to | Control that closes the gap |
|---|---|---|
| {{e.g. issue refunds through the payment tool}} | {{propose refunds only}} | {{payment tool has no write scope for this agent}} |
| {{capability}} | {{authority}} | {{control}} |

## Production monitoring

| Measure | Threshold | Checked | Owner | When breached |
|---|---|---|---|---|
| Pass rate on a weekly sample of live cases | {{%}} | {{weekly}} | {{name}} | {{return to supervised mode}} |
| Critical errors | 0 | {{daily}} | {{name}} | {{stop the agent and open an incident}} |
| Human corrections per 100 tasks | {{n}} | {{weekly}} | {{name}} | {{review failing traces}} |
| Cost per successful outcome | {{amount}} | {{weekly}} | {{name}} | {{review steps, retries and model choice}} |
| Escalations per 100 tasks | {{n}} | {{weekly}} | {{name}} | {{check context and role card}} |

## Decision

- **Release:** {{yes | no | yes with limits}}
- **Limits for the first period:** {{volume cap, hours, accounts, supervised share}}
- **Decided by:** {{name; a person, never the agent}}
- **Review on:** {{YYYY-MM-DD}}
