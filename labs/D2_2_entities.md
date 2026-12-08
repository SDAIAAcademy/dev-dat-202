---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "2.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D2_2_entities.html"
---

# Lab 2.2 · Semantic model with role-based access (part 1 of 3)

Classify four architecture descriptions, add buyer and seller dimensions with their entities, and query net sales by seller tier and refunds by buyer segment

Day 2 · Session 2: Entities, joins and dimensions

### Goal

Four architecture descriptions classified with the sentence that decides each, buyer and seller dimensions joined through declared entities, and net sales by seller tier and refunds by buyer segment answered by the semantic layer.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 2.1 and `architecture/four_descriptions.md`)
- AI policy: **tutor**. Classify the four descriptions before you ask anything

### Start the lab and classify the four architecture descriptions 7 min

```bash
# file: terminal
python labs/kit/lab.py start 2.2
cd ../dd202-labs/2.2
```

In `architecture/four_descriptions.md`, mark each description S (semantic layer), D (dimensional model only) or B (a BI tool's internal model), and copy the sentence that decided it.

### Write stg_buyers, dim_buyers and dim_sellers 8 min

One row per buyer and per seller. Keep the commission rate out of `dim_sellers`: it is a term of the seller's contract. Keep e-mail, district and birth year in `dim_buyers` for now; Lab 2.3 classifies them.

### Declare the buyer and seller entities on the facts 8 min

Give `dim_buyers` and `dim_sellers` semantic models with `buyer` and `seller` as primary entities, and add them as foreign entities where the facts carry the keys. `fct_refunds` does not carry them yet: add `buyer_id` and `seller_id` through the refunded line and its order.

### Query by seller tier and buyer segment; read the SQL 8 min

```bash
# file: terminal
dbt build
python tools/sl.py query --metrics net_sales --group-by seller__tier --month 2026-03 --explain
python tools/sl.py query --metrics refunds --group-by buyer__segment
```

In the SQL, find the join MetricFlow chose and the key it joined on. Every join it writes follows an entity you declared, from the many side to the one side.

### Run the check and commit 4 min

```bash
# file: terminal
git add -A
git commit -m "Buyer and seller dimensions through declared entities"
python labs/kit/lab.py check 2.2     # in the course folder
```

### ✱ Stretch

Group refunds by `order_line__order__zone` and explain the path the engine took.

## Check yourself

1. Which description would give three different figures for one metric soonest, and why?
2. If `dim_sellers` had two rows for one seller, which test fails, and what would the join do to net sales by tier?
3. Why add the seller to `fct_refunds` rather than join it in each query?
