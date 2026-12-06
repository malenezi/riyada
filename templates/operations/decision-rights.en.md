# Decision rights matrix

Who decides, who must be consulted, who is told, and what agents may do for each recurring decision. Written once, then used every time the decision comes up, so that nobody, human or agent, has to guess.

- **Company:** {{name}}
- **Owner:** {{name}}
- **Reviewed:** {{YYYY-MM-DD}}

## Roles

**R** does the work · **A** decides and answers for the result (one person, always a human) · **C** must be consulted before · **I** is told after.

## Matrix

| Decision | R | A | C | I | Agents may | Escalate when |
|---|---|---|---|---|---|---|
| Change prices or plans | {{name}} | {{name}} | {{name}} | {{team}} | Prepare analysis | {{always}} |
| Sign a customer contract | {{name}} | {{name}} | {{name}} | {{team}} | Draft from the approved template | {{non-standard terms}} |
| Hire or end a contract | {{name}} | {{name}} | {{name}} | {{team}} | Screen against a written scorecard | {{always}} |
| Spend above a limit | {{name}} | {{name}} | {{name}} | {{finance}} | Nothing | {{above amount}} |
| Release a product change | {{name}} | {{name}} | {{name}} | {{customers affected}} | Run tests and prepare notes | {{failed tests}} |
| Give an agent new authority | {{name}} | {{name}} | {{name}} | {{team}} | Nothing | {{always}} |
| {{decision}} | {{R}} | {{A}} | {{C}} | {{I}} | {{agent role}} | {{trigger}} |

## Rules

- One A per decision. Two people accountable means no one is.
- The A is always a person. An agent can be R for preparation, never A.
- What agents may do here must match the approval matrix in layer 6. Where the two differ, the stricter one applies and the conflict is reported.
- A decision made outside this matrix is recorded in the decision register with the reason.

## Delegation limits

| Person | May decide alone up to | Above that |
|---|---|---|
| {{name}} | {{amount or scope}} | {{who decides}} |
| {{name}} | {{amount or scope}} | {{who decides}} |
