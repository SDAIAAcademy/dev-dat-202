---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "1.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D1_3_metric_types.html"
---

# Lab 1.3 · Metrics as code with reconciliation tests (part 2 of 4)

Define net sales, orders and refunds, then net revenue, average order value, refund rate and year-to-date net sales, each with a decision note

Day 1 · Session 3: Simple, ratio, cumulative and derived metrics

### Goal

The agreed metrics as code: net sales, orders and refunds as simple metrics with their filters, then net revenue, average order value, refund rate and year-to-date net sales built from them, each with a decision note a reviewer can check.

## What you need

- The course environment active; the lab's folder from the kit: the reference models of Lab 1.2, a time spine model, and one example metric (`merchandise_value`) in `models/marts/marts.yml`
- The decisions of the finance lead, from Lab 1.1's debrief: local time; refunds dated when paid; cancelled and test orders out; both discounts deducted
- AI policy: **tutor**

### Start the lab; parse and query the example metric 4 min

```bash
# file: terminal
python labs/kit/lab.py start 1.3
cd ../dd202-labs/1.3
dbt build
python tools/sl.py list
python tools/sl.py query --metrics merchandise_value --month 2026-03 --explain
```

`tools/sl.py` hands the request to MetricFlow, the open-source engine of dbt's semantic layer, which writes the SQL. Read it: you will never write that join by hand again.

### Add net sales, orders and refunds with their filters 10 min

Give `fct_orders` and `fct_refunds` a semantic model of their own (an entity, a time dimension, the dimensions a reader groups by). A filter on a metric names a dimension through its entity:

```yaml
# file: models/marts/marts.yml
    metrics:
      - name: delivered_lines            # an example, not a metric of the lab
        type: simple
        agg: count
        expr: line_id
        filter: "{{ Dimension('order__status') }} = 'delivered'"
```

### Add the derived, ratio and cumulative metrics 9 min

In `models/marts/metrics.yml`: `net_revenue` (derived), `average_order_value` and `refund_rate` (ratio) and `net_sales_ytd` (cumulative, year to date). After each, `dbt parse`: it validates the semantic manifest and names the line it cannot read.

### Query March 2026 through the semantic layer 5 min

```bash
# file: terminal
python tools/sl.py query --metrics net_sales,refunds,net_revenue --month 2026-03
python tools/sl.py query --metrics net_sales_ytd --group-by metric_time__month
```

Compare March with your bridge of Lab 1.1: which step of the bridge holds the agreed definition, and by how much does local time move it?

### Write a decision note per metric and commit 7 min

One section per metric in `metrics/decisions.md`, in the template's shape: what it counts, what it excludes, which date, who decided and why.

```bash
# file: terminal
git add models metrics
git commit -m "Define the agreed metrics with a decision note each"
python labs/kit/lab.py check 1.3     # in the course folder
```

### ✱ Stretch

Remove `period_agg` from `net_sales_ytd`, query it by month again, and explain what changed.

## Check yourself

1. Why is average order value a ratio metric and not the average of a column?
2. Which date does a refund of a March order paid in April count under, and where is that decided?
3. What would a reviewer need from your decision note to approve `net_sales` without asking you?
