---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "2.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D2_4_preagg.html"
---

# Lab 2.4 · Semantic model with role-based access (part 3 of 3)

Measure query cost, add a rollup, prove it returns the detail tables' figures for both roles, and note what it cannot answer

Day 2 · Session 4: Pre-aggregation, caching and query cost

### Goal

Measured query costs, a rollup that answers monthly sums by category and zone, a test that proves it returns the detail tables' figures for both roles, and notes on what it cannot answer and when it goes stale.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 2.3 and `performance/notes.md`)
- Times printed by the tools depend on the machine, and others share it: compare runs made one after the other
- AI policy: **tutor**

### Start the lab; measure three queries without cache or rollup 6 min

```bash
# file: terminal
python labs/kit/lab.py start 2.4
cd ../dd202-labs/2.4
dbt build
python tools/sl.py query --metrics net_sales --group-by metric_time__month,order_line__category --cost --no-cache
python tools/sl.py query --metrics net_sales --group-by metric_time__month,order_line__category --cost
```

`--cost` prints the time and the rows in the tables the SQL read. Run the first command twice and the second once: the cache answers the repeat.

### Declare the rollup and build it 6 min

Write `preaggs.yml`: one rollup of `net_sales`, `merchandise_value` and `refunds` by day, category and zone.

```yaml
# file: preaggs.yml
pre_aggregations:
  - name: daily_example          # name yours
    metrics: [merchandise_value]
    group_by: [metric_time__day, order__channel]
```

```bash
# file: terminal
python tools/sl.py preagg build
```

### Measure again and compare with the cache 6 min

Rerun the first query with `--no-cache`: its source is now the rollup. Then try `net_revenue`, `orders` and `average_order_value` by month: which go to the rollup, and why not the others?

### Pin rollup against detail in a test; CI rebuilds it 7 min

Add two expectations with `compare_without_preagg: true`, one per role, to `tests/semantic_expectations.yml`. In CI, rebuild the rollups after `dbt build` and before the test.

### Write the notes and commit 5 min

```bash
# file: terminal
python tools/ci_local.py
git add -A
git commit -m "A daily rollup, proven equal to the detail tables"
python labs/kit/lab.py check 2.4     # in the course folder
```

### ✱ Stretch

Say what the helper would need to know to serve `net_revenue` from the rollup.

## Check yourself

1. Which number in your measurements does not depend on the machine?
2. Why can daily distinct counts not be added into a monthly one?
3. After a new `dbt build`, what does the rollup hold until it is rebuilt?
