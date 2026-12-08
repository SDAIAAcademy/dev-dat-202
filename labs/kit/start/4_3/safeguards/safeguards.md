# Safeguards for natural-language querying

For each safeguard: what it prevents, and the evidence from your runs that it works (or the
reason you cannot show it yet).

| Safeguard | What it prevents | Evidence (file and line, or command and result) |
|---|---|---|
| Questions are answered through the semantic layer, never over raw tables | | |
| Every request runs as the asker's role (row filter, classifications) | | |
| A request the row filter cannot reach is refused | | |
| The model sees public names and descriptions only, never rows | | |
| The answer shows the request and the metric's definition next to the figure | | |
| Every request is logged (logs/sl_audit.jsonl) | | |

## What the probes showed

## One safeguard that is still missing
