---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "1.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D1_1_reconcile.html"
---

# Lab 1.1 · Reconcile three definitions of net revenue (AI-off)

With the assistant off, bridge the finance figure for March 2026 to the category and operations figures one rule at a time, and write which differences are decisions and which are errors

Day 1 · Session 1: Three dashboards, three numbers

### Goal

A bridge from the finance figure for March 2026 to the category and operations figures, one rule per step, and a short note that says which differences someone must decide and which are plain errors.

## What you need

- The course folder with its environment set up and active (the setup check of Day 1), and git
- The lab's folder, written by the kit: the analytics repository as you inherit it, with the three old dashboard queries in `legacy/` and the marketplace's synthetic data in `data/raw/`
- AI policy: **off** for this whole lab. The bridge is the evidence that you can read SQL rules yourself

### Start the lab and run the three old queries 5 min

```bash
# file: terminal
python labs/kit/lab.py start 1.1
cd ../dd202-labs/1.1
python tools/sqlrun.py legacy/finance_net_revenue.sql
python tools/sqlrun.py legacy/category_net_revenue.sql
python tools/sqlrun.py legacy/operations_net_revenue.sql
```

Write down the three figures for March 2026. They come from the same orders, so every difference has a cause in the SQL.

### List every rule on which the queries differ 7 min

Read the three files side by side. For each, note: which rows count (test orders, cancelled orders), which amount (lines or payments; which discounts; refunds or not), which clock decides the month (UTC or local time, order or payment or refund date), and which joins it makes.

### Build the bridge, one rule per step 13 min

Open `reconciliation/bridge_2026_03.csv`. Its steps start at the finance figure (F0) and change one rule at a time until the category figure (C4) and then the operations figure (O5). Write a query for each step in `reconciliation/bridge_2026_03.sql` and fill in the figure column.

```sql
-- file: reconciliation/bridge_2026_03.sql
-- a step: the finance rules, with ONE rule changed
select sum(l.qty::int * l.unit_price::decimal(18,2) - ...)
from raw_orders o join raw_order_lines l on l.order_id = o.order_id
where o.is_test = '0'                   -- unchanged
  and strftime(o.placed_at::timestamp, '%Y-%m') = '2026-03'
```

If your C4 does not equal the category query's March figure, one of your steps changed two rules or none. Go back to the step where the gap opens.

### Write the bridge note: choices and errors 6 min

Fill in `reconciliation/bridge_note.md` for the three readers. Name the rules that move each dashboard away from finance, the largest first, then sort the rules into two lists: choices of definition (a role must decide) and errors (nobody would choose them).

### Run the check and commit 4 min

```bash
# file: terminal
python labs/kit/lab.py check 1.1     # in the course folder, a second terminal
git add reconciliation
git commit -m "Bridge the three March figures, one rule per step"
```

The check recomputes every step from your seed's data and says which steps match. It never prints the expected figure.

### ✱ Stretch

Name the one rule you would ask the finance lead to decide first, and say why in two sentences.

## Check yourself

1. Which single step of your bridge is the largest, and is it a choice or an error?
2. Why can the local-time step move the figure either up or down?
3. Which of the three figures could be right for a question nobody asked it?
