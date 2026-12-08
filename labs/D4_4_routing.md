---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "4.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D4_4_routing.html"
---

# Lab 4.4 · Addition: the routing decision memo and the capstone subject area

Write the routing memo from the report, with a decision and safeguards per question type, and choose the capstone subject area

Day 4 · Session 4: Deciding what to route

### Goal

A routing memo: a stated tolerance for wrong figures, a decision per question type (route, route with confirmation, or do not route) from the upper bound of each wrong-answer rate, the safeguards, and who may change what. Then the capstone subject area, chosen.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 4.3, `memo/routing_memo.md` and `capstone/subject_area.md`)
- This lab is an addition to the catalog's lab lines: it prepares the capstone's decision memo
- AI policy: **tutor**. The decisions and their reasons are yours

### Start the lab and regenerate the report 4 min

```bash
# file: terminal
python labs/kit/lab.py start 4.4
cd ../dd202-labs/4.4
dbt build
python tools/nlq_eval.py run --condition raw --out runs/raw.jsonl
python tools/nlq_eval.py run --condition semantic --out runs/semantic.jsonl
python tools/nlq_eval.py report runs/raw.jsonl runs/semantic.jsonl --out reports/nlq_report.md
```

### State the tolerance and read the upper bounds 6 min

Write the share of wrong figures the readers accept, as a number, and who set it. For each question type, the upper bound of the wrong-answer rate is one minus the lower bound of accuracy's interval.

### Decide each question type and its safeguards 10 min

Fill the table: route only when the upper bound is within the tolerance; route with confirmation (the asker sees the request and the metric's definition and confirms) when the observed rate is low but the evidence too thin; otherwise do not route. Then what is never routed, what would change the decision, and the segregation of duties.

### Choose the capstone subject area 6 min

Seller payouts and commissions, delivery performance, or returns. The capstone brief, `labs/capstone/BRIEF.md` in the course folder, gives each area's owner and stated rules and says how its extracts reach your repository (`python labs/kit/lab.py capstone`, after this lab's commit). Fill `capstone/subject_area.md`.

### Commit 4 min

```bash
# file: terminal
git add memo capstone runs reports
git commit -m "Routing memo and capstone subject area"
python labs/kit/lab.py check 4.4     # in the course folder
```

### ✱ Stretch

Work out how many questions of one type would show a wrong-answer rate under 5% with 95% confidence, if every answer were right.

## Check yourself

1. Which question type would you route first, and what evidence would make you stop?
2. Who may change the tolerance, and who may not?
3. If the figures came from the stand-in, what is this memo, and what is it not?
