---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "1.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D1_2_layers.html"
---

# Lab 1.2 · Metrics as code with reconciliation tests (part 1 of 4)

Write the staging, intermediate and mart models of the marketplace, test the grain of each mart, and run the repository's CI locally

Day 1 · Session 2: Layered models reviewed through continuous integration

### Goal

The marketplace's models in three layers, staging, intermediate and marts, with the grain of each mart stated and tested, built by dbt and run through the repository's CI on your computer.

## What you need

- The course environment active; the lab's folder from the kit (the base repository with `stg_orders`, `stg_items` and `stg_sellers` written, and the other models as stubs)
- AI policy: **tutor**. Ask an assistant to explain a dbt error or a DuckDB function; write the models yourself

### Start the lab and build the starting project 4 min

```bash
# file: terminal
python labs/kit/lab.py start 1.2
cd ../dd202-labs/1.2
dbt build
```

The stubs build, because each selects one dummy column. Read `models/staging/stg_orders.sql`: types are fixed once, here, and the local date is the UTC time plus three hours.

### Write stg_order_lines and stg_refunds 7 min

Cast every column: the raw extracts are all text. Add `merch_value` (quantity times unit price) to the lines, and `refund_date` (local) to refunds. Add their tests to `models/staging/staging.yml`.

### Join lines to orders, items and sellers in the intermediate model 7 min

In `int_order_lines_enriched.sql` every join must be many-to-one: one order per line, one item per line, one seller per line. Count the rows of the model and of `stg_order_lines`; they must be equal.

```bash
# file: terminal
dbt build --select +int_order_lines_enriched
python tools/sqlrun.py -c "select count(*) from int_order_lines_enriched"
```

### Write the three marts and test their keys 10 min

`fct_order_lines`, `fct_orders` and `fct_refunds` keep real orders only. State each grain in `models/marts/marts.yml` and put `unique` and `not_null` on the key of that grain.

### Run the local CI, read it, commit 7 min

```bash
# file: terminal
python tools/ci_local.py
git switch -c layered-models
git add models
git commit -m "Staging, intermediate and mart models with tested grains"
```

`ci_local.py` runs the `run:` lines of `.github/workflows/ci.yml`, the same file a hosted service runs on every pull request, and writes `ci-logs/latest.log`. Run the check from the course folder: `python labs/kit/lab.py check 1.2`.

### ✱ Stretch

Add a relationships test from `stg_refunds.line_id` to `stg_order_lines` and run it.

## Check yourself

1. Where are test orders removed, and why there and not in each dashboard?
2. Which test would fail if a join in the intermediate model were one-to-many?
3. What does the CI log show for a failing test, and where?
