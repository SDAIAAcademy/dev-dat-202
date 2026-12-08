---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "3.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D3_3_certified.html"
---

# Lab 3.3 · Dashboards as code through a pull request (part 2 of 3)

Make CI pass again by certifying the operations dashboard properly: metrics only, with the unreviewed query moved to an exploratory page

Day 3 · Session 3: Certified versus exploratory content

### Goal

CI green again for the right reason: the operations dashboard certified with metrics only, its unreviewed query moved to an exploratory page with an owner and a review date, and every dashboard in a register.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 3.2, an operations role added by the course, and `dashboards/operations.yml`, copied from the old operations page and marked certified)
- AI policy: **tutor**

### Start the lab, run CI and read the failure 4 min

```bash
# file: terminal
python labs/kit/lab.py start 3.3
cd ../dd202-labs/3.3
dbt build
python tools/ci_local.py
```

The lint step fails and names two tiles. Read `ci-logs/latest.log` from the bottom.

### Read the two SQL tiles: which is an error, which a question 7 min

One tile computes a figure the semantic layer already has, and computes it wrongly: name the trap. The other asks a question nobody has defined as a metric yet. They need different fixes.

### Replace the cash tile with cash_collected 7 min

Group it by month and payment method. Render and compare with `python tools/sl.py query --metrics cash_collected --group-by metric_time__month`.

### Move lines per order to an exploratory page 7 min

A new file, `status: exploratory`, the operations lead as owner and a `review_by` date by which the tile is made a metric or removed. Render: the page carries a banner, and the site's index lists certified dashboards only.

### Register the dashboards, run CI, commit 10 min

Fill `certification/register.md`: status, owner, role, review date and why, for every dashboard. Then:

```bash
# file: terminal
python tools/ci_local.py
git add -A
git commit -m "Certify operations properly; exploratory page for lines per order"
python labs/kit/lab.py check 3.3     # in the course folder
```

### ✱ Stretch

Turn lines per order into a metric and say which dashboard the tile moves to.

## Check yourself

1. Why did the page reach "certified" before this lab, and what stops that now?
2. What does a reader of an exploratory page need to know before using a figure from it?
3. Who may move a tile from exploratory to certified?
