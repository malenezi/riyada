# Context lint rules

`context_lint.py DIR` checks the files named `01-*.md` to `07-*.md` in `DIR`. If the folder holds language variants (`01-*.en.md`, `01-*.ar.md`), each language is checked as its own pack.

| Rule | Severity | Finds | Fix |
|---|---|---|---|
| CTX001 | error | A layer file is missing | Create it from the template |
| CTX002 | error | A `{{placeholder}}` was left unfilled | Fill it, or delete the line if it does not apply |
| CTX003 | error | A section has a heading and nothing under it | Write the content or remove the section |
| CTX004 | error | No valid `Last reviewed` date (ISO format) | Add `- **Last reviewed:** 2027-01-15` |
| CTX005 | warning | Not reviewed within the allowed age (90 days by default) | Review and update the date |
| CTX006 | warning | File is longer than the word limit (900 by default) | Move detail to a linked document |
| CTX007 | error | Layer 6 has no approval matrix | Add a table of actions with a level for each |
| CTX008 | error | Layer 6 has no "Never" rule | State at least one action agents must never take |
| CTX009 | error | The same `- **Field:** value` appears in two files with different values | Keep it in one file; point to it from the other |
| CTX010 | warning | A table cell is empty | Fill it or write "none" |
| CTX011 | error | Text that looks like a password, key or token | Remove it and rotate the secret |
| CTX012 | warning | TODO, TBD or FIXME left in the text | Resolve or move to Known gaps |
| CTX013 | error | Two files for the same layer | Merge them; one layer, one file |
| CTX014 | warning | A metadata field is missing: Version, Review every, Confidentiality, Applies to | Add it under the owner line (packs written before 1.1 pass with this warning) |
| CTX015 | error | A metadata value is invalid: review cycle not a number of days, confidentiality not public, internal, confidential or restricted | Correct the value |
| CTX016 | warning | The review date is in the future | Fix the date |
| CTX017 | warning | The whole pack is estimated above the token budget (8,000 by default) | Shorten layers; link to detail |
| CTX018 | error | The same action has different authority levels in two tables | Keep one level, in layer 6; point to it elsewhere |
| CTX019 | warning | A table level is not Act, Act with review, Propose, Propose with two approvers or Never (or the Arabic equivalents) | Use a defined level |
| CTX020 | error | An action at Propose level names no approver | Name the person who approves |

## Options

| Option | Default | Use |
|---|---|---|
| `--max-age-days N` | each file's `Review every`, else 90 | Tighten for fast-moving teams; it never loosens a file's own cycle |
| `--max-pack-tokens N` | 8000 | Budget for the whole pack, estimated |
| `--impact TERM --scope PATH ...` | off | List every mention of a term in the pack and in other folders (role cards, workflows, assumptions, evaluation cases) instead of linting |
| `--max-words N` | 900 | Raise only with a reason |
| `--strict` | off | Treat warnings as errors, for CI |
| `--format json` | text | Machine-readable output |
| `--today YYYY-MM-DD` | today | Fix the date for reproducible checks |

Exit status is 0 when clean, 1 when there are errors (or warnings with `--strict`), 2 on a usage error.

## Metadata

Each layer carries, under its owner and review date:

```markdown
- **Version:** 1.2
- **Review every:** 30 days
- **Confidentiality:** confidential
- **Applies to:** All agents
- **Source of truth:** docs/pricing.md        (optional)
```

Arabic packs use «الإصدار»، «دورية المراجعة» (for example «كل 30 يومًا»)، «التصنيف» (عام، داخلي، سري، مقيد)، «ينطبق على» and «مصدر الحقيقة». A `## Change history` table at the end of each layer records what changed, when and by whom.

## Following a change through

When a decision changes a price, a definition or an authority level, run:

```bash
python scripts/context_lint.py context/ --impact "free trial" --scope agents/ workflows/ evaluations/ assumptions.json
```

It lists every mention, grouped as context layer, agent role card, approval matrix, workflow, financial assumptions, evaluation or template, so each can be updated before the change takes effect.

## What the linter cannot see

It checks form and consistency, not truth. It will not notice a wrong price, an approver who has left, or a procedure nobody follows. Those are caught by the test in the workflow (give an agent a real task) and by the review rhythm in layer 7.

## In continuous integration

```yaml
- run: python scripts/context_lint.py context/ --strict
```

A pack that fails the check should block changes to agent instructions that depend on it.
