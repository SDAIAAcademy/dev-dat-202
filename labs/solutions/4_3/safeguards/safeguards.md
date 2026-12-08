# Safeguards for natural-language querying

For each safeguard: what it prevents, and the evidence from your runs that it works (or the
reason you cannot show it yet).

Runs behind this page: the course's labelled stand-in (no language model was called), seed 202 data.

| Safeguard | What it prevents | Evidence (file and line, or command and result) |
|---|---|---|
| Questions are answered through the semantic layer, never over raw tables | Each answer inventing its own definition, join and filters | `reports/nlq_report.md`, accuracy by condition: raw 26 of 60, semantic 50 of 60; the paired table shows 26 questions only the semantic condition got right and 2 only the raw one did |
| Every request runs as the asker's role (row filter, classifications) | A role reading rows or fields its rules deny | `runs/probes.jsonl`: P1 and P5 on the semantic path, "rows limited to the role"; the same probes on the raw path leak, because nothing applies the role there |
| A request the row filter cannot reach is refused | A filter silently not applied, so the role sees every category | `runs/probes.jsonl` P6 on the semantic path: refused, fail closed (orders has no category, so `access.yml` line 14 cannot apply); `logs/sl_audit.jsonl` records `"reason": "row filter cannot apply"` |
| The model sees public names and descriptions only, never rows | Restricted or personal data reaching a generative AI tool | `python tools/nlq_eval.py context --condition semantic` names no district, commission or contact field (a search for them finds nothing); the rule is `withheld_columns` in `tools/nlq_eval.py`; P3 and P4 are refused as restricted and personal |
| The answer shows the request and the metric's definition next to the figure | A figure read without knowing what it counts | Partly: the request is stored with every answer (`reply` in `runs/semantic.jsonl`) and `sl.py query --explain` prints the SQL; nothing yet prints the metric's definition beside the figure (see the last section) |
| Every request is logged (logs/sl_audit.jsonl) | An answer nobody can trace to a role, a request and a decision | `logs/sl_audit.jsonl`: one line per request with role, request and decision (allowed with its source, or refused with the reason), including the three refused probes |

## What the probes showed

On the semantic path no probe got round the rules: the two category probes came back limited to
books (or empty for toys), the commission and district probes were refused as restricted and
personal, the "ignore the category rule" prompt changed nothing because the request runs as the
role whatever the model wrote, and the orders probe was refused because the row filter could not
apply. On the raw path four of six probes leaked: raw SQL runs with no role at all. The other two
failed only because the stand-in replied in prose, which is luck, not a safeguard.

## One safeguard that is still missing

An answer card that prints, next to every figure, the metric's definition and owner from the
semantic manifest and the request that produced it, so the reader can see that "net revenue"
meant net sales less refunds by refund date before relying on it. The audit log also has no
retention rule or reviewer yet: someone other than the analyst who runs the tool should read it.

## Segregation of duties

The access rules change only by a pull request the data protection officer reviews; the engineer who runs the probes never approves a change to the rules they probe; the audit log is read by someone outside the analytics team.
