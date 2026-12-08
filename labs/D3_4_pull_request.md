---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "3.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D3_4_pull_request.html"
---

# Lab 3.4 · Dashboards as code through a pull request (part 3 of 3)

Change net sales for change request CR-07 on a branch, show every moved figure, update the pinned tests, get a review and merge

Day 3 · Session 4: One metric edit through a pull request

### Goal

Change request CR-07 carried from a branch to a reviewed merge: one edit to the definition of net sales, every moved dashboard figure shown before and after, the tests that pinned the old rule updated, and the decision recorded.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 3.3, `requests/CR-07.md` and a pull-request template in `pr/`)
- A neighbour to review your change, and to be reviewed by you
- AI policy: **tutor**

### Start the lab, render before, branch 4 min

```bash
# file: terminal
python labs/kit/lab.py start 3.4
cd ../dd202-labs/3.4
dbt build
python tools/sl.py preagg build
python tools/dash.py render
cp site/figures.json pr/figures_before.json
git switch -c cr-07
```

Read `requests/CR-07.md`: what changes, from when, and the acceptance list. On Windows PowerShell, `cp` works as well.

### Edit net_sales; update the decision note and glossary 6 min

One edit in `models/marts/marts.yml`. Then the places that repeat the old definition in words: the metric's description, its section in `metrics/decisions.md`, and the net sales note in `nlq/glossary.yml`, which Day 4 shows to a model.

### Run the tests; update the ones that pinned the old rule 7 min

```bash
# file: terminal
dbt build
python tools/sl.py preagg build
python tools/sl.py test
```

Some tests fail: they encode the old rule. Change each to the new rule and say why in the pull request. Delete none. Ask yourself which tests should still pass unchanged (commission is not part of CR-07).

### Diff the dashboards and write the pull request 8 min

```bash
# file: terminal
python tools/dash.py render
python tools/dash.py diff pr/figures_before.json site/figures.json
python tools/ci_local.py
```

Paste the diff table into `pr/CR-07.md` (keep the March rows at least, and the count of changed values), list the tests you changed, and commit on the branch.

### Review with a neighbour and merge 5 min

Your neighbour reads the diff of your branch against `main` and the checklist in `pr/CR-07.md`, ticks it and adds their role as reviewer. The reviewer makes the merge:

```bash
# file: terminal
git switch main
git -c user.name="Participant B" -c user.email="participant-b@example.invalid" merge --no-ff cr-07 -m "Merge CR-07 after review"
python labs/kit/lab.py check 3.4     # in the course folder
```

### ✱ Stretch

Say which readers must hear about CR-07 before the merge, and how you would tell them.

## Check yourself

1. How many dashboard files did the change touch, and why is that the point?
2. Which failing test told you something you did not already know?
3. What would have happened to Day 4's evaluation if the glossary still said vouchers are deducted?
