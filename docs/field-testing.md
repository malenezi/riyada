# Field testing protocol · بروتوكول الاختبار الميداني

[العربية](field-testing.ar.md)

Fifteen minutes with a founder after they have used one Riyada skill on real work. The aim is to learn where Riyada falls short, not to collect praise. Reports feed the roadmap and, when several founders test the same skill under the pilot protocol in [frameworks/impact-measurement.en.md](../frameworks/impact-measurement.en.md), an impact report.

## Before the session

- The founder has used the skill on a task from their own venture, not a demo.
- Keep the output they produced and, if they agree, the request that started it, with personal and confidential data removed.
- Do not coach during use. Observe or ask afterwards.

## The fifteen minutes

| Minute | Question | Record |
|---|---|---|
| 0 to 2 | Which skill did you test, on what task, in which language and with which agent or app? | Skill, task type, language, platform and model |
| 2 to 5 | What worked? Show me the part of the output you would keep. | The kept part, quoted or linked |
| 5 to 8 | Where did the output feel generic, as if it could be about any company? | The generic passages and why |
| 8 to 10 | What context was missing? What did you have to explain, or what did the agent get wrong about your business? | Missing facts and the context layer each belongs in |
| 10 to 12 | Which governance rule was missing? Did the agent do, or offer to do, anything it should have asked about first? | The action, and the approval matrix row it needs |
| 12 to 15 | What measurable difference did you notice: time, rework, cost, quality? How do you know? | The measure, the founder's estimate, and whether it was timed or guessed |

## After the session

1. Write the report within a day using the form below.
2. Open an issue with the label `field-report`, or send it to the maintainer if it contains anything confidential.
3. Turn each missing governance rule into a governance probe or evaluation case, and each missing context fact into a note for the founder-context skill.

## Report form

| Field | Entry |
|---|---|
| Date | {{YYYY-MM-DD}} |
| Skill and version | {{skill, version from SKILL.md}} |
| Founder profile | {{stage, sector, team size; no names}} |
| Platform and model | {{e.g. Claude app, Claude Code, other agent}} |
| Language | {{Arabic / English}} |
| What worked | {{quote or link}} |
| Where it felt generic | {{passages}} |
| Missing context | {{fact and layer}} |
| Missing governance rule | {{action and level}} |
| Measured difference | {{measure, value, timed or estimated}} |
| One change that would help most | {{founder's words}} |

A single report is an anecdote. It still matters: most fixes start as one founder's complaint. It is never quoted as evidence that Riyada improves productivity.
