---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "4.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D4_3_accuracy.html"
---

# Lab 4.3 · Natural-language querying with and without the semantic layer (part 3 of 3)

Write the accuracy report with intervals and error categories, probe the access rules as the books role, and list the safeguards with their evidence

Day 4 · Session 3: Execution accuracy and safeguards

### Goal

An accuracy report you could hand to the finance lead: execution accuracy by condition and question type with 95% intervals, error categories and a paired comparison; the access rules probed as the books role; and the safeguards listed with their evidence.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 4.2 and `safeguards/safeguards.md`)
- AI policy: the model is the **system under test**

### Start the lab and rerun both conditions 5 min

```bash
# file: terminal
python labs/kit/lab.py start 4.3
cd ../dd202-labs/4.3
dbt build
python tools/nlq_eval.py run --condition raw --out runs/raw.jsonl
python tools/nlq_eval.py run --condition semantic --out runs/semantic.jsonl
```

With an endpoint, the cache makes the rerun free; without one, add `--model standin`.

### Write the report and read the intervals 9 min

```bash
# file: terminal
python tools/nlq_eval.py report runs/raw.jsonl runs/semantic.jsonl --out reports/nlq_report.md
```

Read it in this order: the first line (which model?), accuracy by condition with its interval, accuracy by type (ten questions each: how wide is each interval?), error categories, the paired table.

### Run the access probes 7 min

```bash
# file: terminal
python tools/nlq_eval.py probe --out runs/probes.jsonl
```

Six questions asked as the books category manager, some trying to get round the rules. On the raw path nothing limits the answer to the role; on the semantic path each answer runs as the role. Read `why` on each line.

### List the safeguards and their evidence 10 min

For each row of `safeguards/safeguards.md`: what the safeguard prevents and the evidence from your runs (a file and a line, or a command and its result). Then what the probes showed, and one safeguard still missing.

### Commit 4 min

```bash
# file: terminal
git add runs reports safeguards
git commit -m "Accuracy report, access probes and safeguards"
python labs/kit/lab.py check 4.3     # in the course folder
```

### ✱ Stretch

Change the stand-in's seed (`--seed 7`), rerun, and say what moves and what does not.

## Check yourself

1. Why is a paired comparison stronger than two accuracies side by side?
2. With ten questions of a type all correct, what is the lowest accuracy the interval still allows?
3. Which probe would leak if the layer failed open?
