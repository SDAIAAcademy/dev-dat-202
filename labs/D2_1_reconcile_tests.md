---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "2.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D2_1_reconcile_tests.html"
---

# Lab 2.1 · Metrics as code with reconciliation tests (part 4 of 4)

Reconcile net sales, refunds and cash collected to the raw extracts with dbt tests, give every metric an owner, and make CI check both

Day 2 · Session 1: Reconciliation tests, documentation and ownership

### Goal

dbt tests that reconcile net sales, refunds and cash collected to the raw extracts month by month, an owner and a description on every metric, and CI that checks both, with proof that a test fails when the model is broken.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 1.4 and a stub test in `tests/`)
- AI policy: **tutor**

### Start the lab and read the stub test 3 min

```bash
# file: terminal
python labs/kit/lab.py start 2.1
cd ../dd202-labs/2.1
dbt build
```

A singular dbt test is a query in `tests/` that returns the rows that are wrong: no rows means it passes. The stub returns none, so it passes and proves nothing.

### Write the net sales reconciliation test 10 min

Two queries by local month: the mart's figure (the metric's own rule on `fct_order_lines`) and the same figure from `source('raw', ...)` with your own casts and filters. Keep the months where they differ by more than one cent. A full outer join keeps a month that one side lacks.

### Write the refunds and cash tests 8 min

`tests/reconcile_refunds_to_source.sql` and `tests/reconcile_cash_to_source.sql`, in the same shape. The cash test is the one that would have caught Lab 1.4's fan-out.

### Owners and descriptions, checked in CI 8 min

```bash
# file: terminal
python tools/sl.py validate
```

Give every metric a `config: meta: owner:` (a role: the finance lead, the operations lead) and a description a reader can act on. Then add a step to `.github/workflows/ci.yml` that runs `python tools/sl.py validate` after `dbt build`, and run `python tools/ci_local.py`.

### Break the model on purpose, watch a test fail, undo, commit 6 min

In `fct_order_lines.sql`, let test orders back in. Run `dbt build`: a reconciliation test must fail and name the months. Undo the change and build again.

```bash
# file: terminal
git add tests models .github
git commit -m "Reconcile metrics to source; owners checked in CI"
python labs/kit/lab.py check 2.1     # in the course folder
```

The check repeats the sabotage on a copy of your folder and expects a reconciliation test to fail.

### ✱ Stretch

Decide when a tolerance wider than one cent is acceptable, and who may decide it.

## Check yourself

1. Why must the source side of the test cast and filter on its own rather than reuse a staging model?
2. What does the test report when one month is missing from the mart?
3. Who is told when a metric's owner field is empty, and when?
