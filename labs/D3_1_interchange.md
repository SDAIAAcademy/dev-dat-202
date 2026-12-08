---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "3.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D3_1_interchange.html"
---

# Lab 3.1 · Addition: the semantic model in an open interchange document

Read the interchange document dbt writes, recompute March net sales from it alone, and judge which metrics another tool would get right

Day 3 · Session 1: Open interchange specifications and portability

### Goal

March net sales recomputed from the interchange document alone, the literal reading of net revenue compared with the semantic layer, and a table that says, metric by metric, what another tool reading the document would get right and what it would lose.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Day 2 and `interchange/`)
- This lab is an addition to the catalog's lab lines: it serves the topic "open interchange specifications and portability"
- The open specification's state on the day this course was written: Apache Ossie, incubating at the Apache Software Foundation, core specification at version 0.3.0.dev0, a flat document of version, name, datasets, relationships and metrics
- AI policy: **tutor**

### Start the lab and open the interchange document 5 min

```bash
# file: terminal
python labs/kit/lab.py start 3.1
cd ../dd202-labs/3.1
dbt build
```

dbt writes `target/osi_document.json` at every parse: open it in your editor. Read the warning dbt printed about one metric, and the document's `version`.

### Write March net sales from the document alone 10 min

Pretend you are a tool that has never seen this project: use only the datasets, their sources, the relationships and the metric's expression. The expression names something that is not a column of its dataset; the relationships say how to reach it.

```bash
# file: terminal
python tools/sqlrun.py interchange/net_sales_2026_03.sql
python tools/sl.py query --metrics net_sales --month 2026-03
```

### Compute net revenue the literal way and compare 6 min

Write `interchange/net_revenue_naive.sql`: the document's net revenue expression, as written, in one query over the joined datasets. Compare it with `sl.py`'s March net revenue and say which rule the literal reading lost.

### Fill the portability table 9 min

One row per metric in `interchange/portability.md`, then what the document does not carry at all (look for the fields you classified in Day 2), and its version against the specification's.

### Write the recommendation and commit 5 min

```bash
# file: terminal
git add interchange
git commit -m "What the interchange document carries, and what it loses"
python labs/kit/lab.py check 3.1     # in the course folder
```

### ✱ Stretch

Rewrite the document's `net_sales` in the specification's flat shape by hand.

## Check yourself

1. Which metric would another tool show under the right name with the wrong figure?
2. What would a tool reading the document do with a buyer's e-mail?
3. What must be true before the finance lead lets another tool read definitions from this file?
