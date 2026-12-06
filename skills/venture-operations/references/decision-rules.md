# Decision linter rules

`decision_lint.py` reads every Markdown file in a folder that has decision-record fields, in English or Arabic.

| Rule | Severity | Triggers when |
|---|---|---|
| DEC001 | error | A required field is missing or empty: id, decision, status, accountable, approval authority, review on, reversibility, confidence, evidence score; and decided on for a decided record |
| DEC002 | error | A `{{placeholder}}` is left. Value checks are skipped until placeholders are gone |
| DEC003 | error | Evidence, unverified assumptions, alternatives, "if we are wrong" or "reassess when" has no content |
| DEC004 | warning | Confidence is two or more points above the evidence score |
| DEC005 | warning | The review date has passed for a proposed or decided record |
| DEC006 | error | A decision that is costly to reverse or irreversible has fewer than two alternatives or no named approver |
| DEC007 | error | The accountable owner looks like an agent or bot |
| DEC008 | error | Status, reversibility, a score or a date has an invalid value |
| DEC009 | warning | An assumption has no test |
| DEC010 | error | Two records share an id |

`--register FILE` writes the decision register: every record sorted by review date, with its findings, so the register is the decision review schedule. `--today` fixes the date for tests and CI. `--strict` fails on warnings.

The evidence scale: 1 opinion, 2 anecdotes, 3 consistent signals from independent sources, 4 commitments or behaviour, 5 repeated measured results.
