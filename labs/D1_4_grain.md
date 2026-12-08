---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "1.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D1_4_grain.html"
---

# Lab 1.4 · Metrics as code with reconciliation tests (part 3 of 4)

Find and fix the fan-out in the payments model, add cash collected at payment grain, and put refunds on the calendar

Day 1 · Session 4: Grain, time spines and fan-out traps

### Goal

A grain register for every mart, the fanned-out payments model replaced by one at payment grain with `cash_collected` on it, and refunds on the calendar so a day without refunds shows 0.

## What you need

- The course environment active; the lab's folder from the kit: the reference of Lab 1.3 plus `models/marts/fct_order_payments.sql`, added last week for the operations page
- AI policy: **tutor**

### Start the lab and count the payments model's rows 5 min

```bash
# file: terminal
python labs/kit/lab.py start 1.4
cd ../dd202-labs/1.4
dbt build
python tools/sqlrun.py -c "select count(*), count(distinct payment_id) from fct_order_payments"
```

If the two counts differ, some payments appear more than once, and every sum over the model counts them more than once.

### Write the grain register 5 min

Fill `grain/grain_register.md`: for each mart, what one row is, the key that is unique at that grain, and its local time column. Then explain the fan-out in two or three sentences.

### Replace the model with one at payment grain 8 min

Delete `fct_order_payments.sql` and its semantic model. Write `stg_payments` and `fct_payments` (real orders only, no join to lines), test `payment_id`, and move `cash_collected` onto it with `paid_date` as its time.

```bash
# file: terminal
dbt build
python tools/sl.py query --metrics cash_collected --month 2026-03
```

### Put refunds on the calendar and read the semantic manifest 8 min

Query `refunds` by day for the first two weeks of January: days without refunds have no row. A simple metric with `join_to_timespine: true` gives every day a row. Then open `target/semantic_manifest.json` and find your metric: did every key you wrote arrive? Make `refunds_per_day` show 0, not an empty cell.

```bash
# file: terminal
python tools/sl.py query --metrics refunds --group-by metric_time__day --where "{{ TimeDimension('metric_time', 'day') }} between '2026-01-01' and '2026-01-14'"
```

### Run the check and commit 4 min

```bash
# file: terminal
git add -A models grain
git commit -m "Payments at payment grain; refunds on the calendar"
python labs/kit/lab.py check 1.4     # in the course folder
```

### ✱ Stretch

Explain why cash collected by category is the wrong question, and name the metric that answers what the category manager wants to know.

## Check yourself

1. Which test would have stopped the fan-out before anyone saw the figure?
2. What does a daily chart draw on a day that has no row?
3. Why read the compiled artifact and not only the YAML you wrote?
