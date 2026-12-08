---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/slides/day1.html"
---

# Analytics Engineering and Semantic Layers

## Day 1: One definition of net revenue

Three dashboards disagree; reconcile them, then define each metric once as code with its grain and its calendar

#### [day1#title] One definition of net revenue

*SDAIA Academy · Analytics Engineering and Semantic Layers*

Day 1: Three dashboards disagree; reconcile them, then define each metric once as code with its grain and its calendar

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · DEV-DAT-202

#### [day1#agenda] One definition of net revenue

*Today*

- **Session 1 · Three dashboards, three numbers**: Why three queries give three figures: rules of time, status, discounts, refunds and joins
- **Session 2 · Layered models reviewed through continuous integration**: Staging, intermediate and mart layers, each with one job, a stated grain and tests, run by CI on every change
- **Session 3 · Simple, ratio, cumulative and derived metrics**: Metrics declared once in YAML: aggregations, filters, ratios, derived arithmetic and year to date
- **Session 4 · Grain, time spines and fan-out traps**: Joins that multiply rows, models at the grain of the fact, and a calendar so empty days show zero

#### [day1#setup-check] One environment for every lab, and one command that proves it works

*Before the first lab*

- **uv** installs Python and the pinned tools: dbt with DuckDB, MetricFlow
- **git** keeps each lab folder's history; Day 3 merges a pull request
- **An editor** with a terminal beside it
- A network connection for the first install only

```bash
# file: terminal
cd dev-dat-202/labs
uv sync                  # once: the pinned tools
# activate labs/.venv (labs/README.md)
cd ..
python labs/kit/lab.py list
```

> **Proof.** `lab.py list` prints sixteen labs. Each lab starts in its own folder from a reference, so a lab you miss never blocks the next one.

### Session 1: Three dashboards, three numbers

#### [day1#s1] Three dashboards, three numbers

*Session 1*

- Trace a dashboard figure back to the rules of the query behind it
- Build a bridge that changes one rule per step between two figures
- Separate the differences that are choices of definition from the ones that are errors

#### [day1#three-figures] Three dashboards report three figures for the same month's net revenue

*The case*

- An online marketplace: independent sellers list books, stationery, toys and hobby supplies
- **Finance**, the **books category team** and **operations** each have a dashboard called net revenue
- Each was written by a different person, in SQL, at a different time
- The monthly review spends its first half hour arguing about which one is right

- **What the course builds.** One definition per metric, written once as code, tested against the source, served by a semantic layer to every dashboard and to a natural-language query tool, and changed only through review.

#### [day1#where-figures-diverge] Two queries over the same rows differ in four kinds of rule

*Where figures part ways*

- **Which rows count.** Test records, cancelled or spam records, records of another status.
- **Which amount.** Lines or payments; before or after discounts; refunds deducted or not.
- **Which clock.** UTC or local time; the date of the order, the payment or the refund.
- **Which joins.** A join to a table with several rows per key repeats every amount.

#### [day1#desk-bridge] A bridge changes one rule per step, so each step has one cause

*A parallel example: the buyer support desk*

| Step | Rule changed | Tickets |
| --- | --- | --- |
| D0 | Support desk: real tickets, local month | 610 |
| D1 | Keep spam | 653 |
| D2 | Month by UTC: the quality dashboard | 654 |
| D3 | Keep test tickets | 696 |
| D4 | Count rows after joining messages: the staffing dashboard | 1,728 |

Tickets resolved in March 2026. Synthetic; from `labs/_tools/slide_examples.py bridge`.

#### [day1#bridge-steps] Build a bridge from one figure to the other

*Step by step*

1. **1 · List** every rule on which the two queries differ
2. **2 · Order** start from one figure; change one rule per step
3. **3 · Land** the last step must equal the other figure exactly

> **Takeaway.** If the last step misses, a step changed two rules or none. Go back to where the gap opens.

#### [day1#choice-or-error] Some differences are choices someone must make; others are plain errors

*Sorting the steps*

- **Choices of definition.** Which clock closes the month; whether spam counts as work done. Both answers are defensible, so a named owner decides and writes it down.
- **Errors.** Counting test tickets; counting a ticket once per message. Nobody would choose them, so they are fixed, not decided.

> **What goes wrong.** Calling a whole dashboard wrong. The staffing team may need messages, not tickets: that is another metric, with another name.

#### [day1#who-decides] The analyst shows the choices; the metric's owner makes them

*Ownership*

- Each metric has one **owner** by role: finance metrics, the finance lead; operations metrics, the operations lead
- The analyst who built the bridge presents the choices and does not decide them
- The decision is written next to the metric, where a reviewer can check it

#### [day1#check-bridge] Which step of the support desk's bridge is a choice of definition?

*Checkpoint*

**Question:** The bridge runs from the support desk's 610 tickets to the staffing dashboard's 1,728.

- A. Keep test tickets
- B. Count rows after joining messages
- C. Close the month by UTC or by local time
- D. Keep spam and test tickets in one step

#### [day1#lab-1-1] Reconcile three definitions of net revenue (AI-off)

Lab 1.1 · 35 min

With the assistant off, bridge the finance figure for March 2026 to the category and operations figures one rule at a time, and write which differences are decisions and which are errors

[D1_1_reconcile.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_1_reconcile.html)

- [ ] Start the lab and run the three old queries (5 min)
- [ ] List every rule on which the queries differ (7 min)
- [ ] Build the bridge, one rule per step (13 min)
- [ ] Write the bridge note: choices and errors (6 min)
- [ ] Run the check and commit (4 min)
- [ ] ✱ Stretch: Name the one rule you would ask the finance lead to decide first, and say why

### Session 2: Layered models reviewed through continuous integration

#### [day1#s2] Layered models reviewed through continuous integration

*Session 2*

- Split a transformation into staging, intermediate and mart layers with one job each
- State the grain of each mart and prove it with unique and not-null tests
- Run the repository's continuous integration on your computer and read a failing step

#### [day1#debrief-1-1] The finance lead decided the choices; the errors were simply removed

*Lab 1.1 debrief*

- **Decided.** Months close in local time. Refunds count when they are paid. Both discounts, the seller's and the marketplace voucher, are deducted. Sales (lines) and cash (payments) are two metrics with two names.
- **Removed.** Test orders. Cancelled orders in sales. Payments joined to order lines.

#### [day1#three-layers] Each layer has one job, so each mistake has one place to be fixed

*Layers*

1. **Staging** one model per source table: types, names, local dates
2. **Intermediate** joins and enrichment, many-to-one only
3. **Marts** one row per business event, at a stated grain

Dashboards and metrics read the marts, never the raw extracts.

#### [day1#types-once] Fix types and dates once, at the edge

*Staging*

```sql
-- file: models/staging/stg_orders.sql
select
  order_id,
  cast(placed_at as timestamp)                                 as placed_at_utc,
  cast(cast(placed_at as timestamp) + interval 3 hour as date) as order_date,
  status,
  is_test = '1'                                                as is_test
from {{ source('raw', 'orders') }}
```

> **What goes wrong.** The extracts are text. Compared as text, `'10' < '9'`, and a sum of text fails or, worse, casts differently in each dashboard.

#### [day1#grain-tested] State what one row is, then prove it with two tests

*Grain*

```yaml
# file: models/marts/support.yml
models:
  - name: fct_tickets
    description: "Grain: one row per ticket of a real buyer. Spam stays, flagged."
    columns:
      - name: ticket_id
        data_tests: [unique, not_null]
```

If `ticket_id` is unique and never null, the model is at ticket grain, whatever its SQL says.

#### [day1#many-to-one] Every join in the intermediate layer must be many-to-one

*Intermediate*

- Each line has one order, one item and one seller: joining them keeps one row per line
- Prove it: the joined model has exactly as many rows as the lines it started from
- A join to payments or messages is one-to-many: it belongs in no enrichment model

> **Quick test.** `select count(*)` on the model and on its first input. Equal or wrong.

#### [day1#ci-same-file] The same workflow file runs on your computer and on every pull request

*Continuous integration*

```yaml
# file: .github/workflows/ci.yml
steps:
  - run: python tools/gen_data.py data/raw --if-missing
  - run: dbt build
```

- `tools/ci_local.py` runs each `run:` line in order and stops at the first failure
- It writes `ci-logs/latest.log`; read a failure from the bottom
- A hosted service runs the same file when a pull request opens

#### [day1#review-gate] A change reaches the main branch only after CI passes and someone else reads it

*Review*

1. **Branch** the author's change
2. **CI** build and tests pass
3. **Review** a second person reads the diff
4. **Merge** by the reviewer, never by the author

#### [day1#check-layers] Where should the support desk remove test tickets?

*Checkpoint*

**Question:** Three dashboards and two metrics read the desk's tickets.

- A. Once, in the mart every metric reads
- B. In each dashboard's query
- C. In the staging model, before any test sees them
- D. In the filter of every metric

#### [day1#lab-1-2] Metrics as code with reconciliation tests (part 1 of 4)

Lab 1.2 · 35 min

Write the staging, intermediate and mart models of the marketplace, test the grain of each mart, and run the repository's CI locally

[D1_2_layers.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_2_layers.html)

- [ ] Start the lab and build the starting project (4 min)
- [ ] Write stg_order_lines and stg_refunds (7 min)
- [ ] Join lines to orders, items and sellers in the intermediate model (7 min)
- [ ] Write the three marts and test their keys (10 min)
- [ ] Run the local CI, read it, commit (7 min)
- [ ] ✱ Stretch: Add a relationships test from stg_refunds.line_id to stg_order_lines and run it

### Session 3: Simple, ratio, cumulative and derived metrics

#### [day1#s3] Simple, ratio, cumulative and derived metrics

*Session 3*

- Define a simple metric with its aggregation, expression and filter
- Build ratio, derived and cumulative metrics from simple ones
- Record each metric's decisions in a note a reviewer can check

#### [day1#define-once] A metric defined once is a name every consumer can ask for

*Metrics as code*

- The definition lives in YAML beside the models, in version control
- A dashboard, a notebook or a query tool asks for `tickets_resolved` by name
- MetricFlow, the open-source engine of dbt's semantic layer, writes the SQL with the right joins

- **What changes.** A change to the definition is one reviewed edit, and every consumer moves with it.

#### [day1#simple-metric] A simple metric is an aggregation, an expression and a filter

*Simple metrics*

```yaml
# file: models/marts/support.yml
- name: fct_tickets
  semantic_model:
    enabled: true
  metrics:
  - name: tickets_resolved
    type: simple
    agg: count_distinct
    expr: ticket_id
    filter: "{{ Dimension('ticket__status') }} = 'resolved'"
```

> **What goes wrong.** A filter on `status` without its entity, `ticket__`: dbt parse refuses it and names the line.

#### [day1#four-types] Ratio, derived and cumulative metrics are built from simple ones

*Four types*

| Type | Desk example | March 2026 |
| --- | --- | --- |
| simple | tickets_opened; tickets_resolved | 705; 610 |
| ratio | tickets_resolved over tickets_opened | 0.865 |
| derived | backlog change: opened less resolved | +95 |
| cumulative | tickets_opened, running total from 1 March | 29, 48, 65 on 1 to 3 March |

Synthetic; from `labs/_tools/slide_examples.py types`.

#### [day1#ratio-of-sums] A ratio metric divides two sums; it never averages ratios

*Ratios*

- **Ratio of the sums.** Share of March's tickets resolved, all queues: **0.8667**
- **Average of three queue ratios.** The same share, averaged over queues: **0.8648**

Close here; far apart when one queue is much smaller than the others. Only the first can be grouped by any dimension and still add up.

#### [day1#cumulative] A cumulative metric needs a window, or a grain to date, and a rule for coarser grains

*Cumulative metrics*

```yaml
# file: models/marts/support_metrics.yml
- name: tickets_opened_mtd
  type: cumulative
  input_metric: tickets_opened
  grain_to_date: month
  period_agg: last       # at a coarser grain: the last day's value
```

#### [day1#decision-note] Every metric carries a note a reviewer can approve without asking you

*Decision notes*

- **Counts**: the rows and the amount
- **Excludes**: and where each exclusion is applied
- **Date**: which date, which clock
- **Decided by**: the owner, by role
- **Why**: one sentence

- **Desk example.** tickets_resolved counts real tickets with status resolved, by the local date of resolution; spam excluded by the metric's filter; decided by the support lead, because staffing plans in local days.

#### [day1#parse-validates] dbt parse validates the semantic manifest before anything runs

*Feedback*

- A metric that names a missing measure or dimension fails at parse, with its line
- `python tools/sl.py query ... --explain` prints the SQL MetricFlow wrote
- Read that SQL once: the joins and filters you no longer write by hand

#### [day1#check-types] Which type fits "share of tickets reopened within seven days"?

*Checkpoint*

**Question:** The desk has simple metrics tickets_resolved and tickets_reopened_7d.

- A. A simple metric with agg: average
- B. A derived metric dividing two averages
- C. A cumulative metric
- D. A ratio of tickets_reopened_7d to tickets_resolved

#### [day1#lab-1-3] Metrics as code with reconciliation tests (part 2 of 4)

Lab 1.3 · 35 min

Define net sales, orders and refunds, then net revenue, average order value, refund rate and year-to-date net sales, each with a decision note

[D1_3_metric_types.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_3_metric_types.html)

- [ ] Start the lab; parse and query the example metric (4 min)
- [ ] Add net sales, orders and refunds with their filters (10 min)
- [ ] Add the derived, ratio and cumulative metrics (9 min)
- [ ] Query March 2026 through the semantic layer (5 min)
- [ ] Write a decision note per metric and commit (7 min)
- [ ] ✱ Stretch: Remove period_agg from net_sales_ytd, query it by month, and explain what changed

### Session 4: Grain, time spines and fan-out traps

#### [day1#s4] Grain, time spines and fan-out traps

*Session 4*

- Spot a join that multiplies rows before an aggregate
- Fix a fan-out by modelling at the grain of the fact
- Put a metric on the calendar and check what the compiled artifact kept

#### [day1#grain-statement] Every fact table answers one question: what is one row?

*Grain*

- **Tickets.** One row per ticket. Key: ticket_id.
- **Messages.** One row per message. Key: message_id. Several per ticket.
- **Credits.** One row per goodwill credit. Key: ticket_id here: at most one per ticket.

#### [day1#fan-out] A join to a finer grain repeats every amount once per matching row

*Fan-out*

```text
# file: terminal
credits at credit grain: 71 rows, total 2,180.58
after joining messages:  178 rows, total 5,150.24  (2.36 times)
```

Goodwill credits granted in March 2026: each credit was summed once per message on its ticket.

#### [day1#chasm] Two facts joined through a shared key multiply each other

*Chasm*

**messages** several per ticket → **ticket** the shared key → **status changes** several per ticket

Three messages and two status changes give six rows: both counts are wrong.

#### [day1#fix-at-grain] Model each fact at its own grain; aggregate before you join

*The fix*

- Credits get their own model, one row per credit, with no join to messages
- A metric on credits reads that model only
- A question that mixes credits and messages joins the two aggregates by ticket or by day

> **What goes wrong.** Keeping the join "for a dimension": the dimension belongs on the ticket, reached many-to-one.

#### [day1#grain-test] A key test at the stated grain fails the moment a join fans out

*Catching it*

```text
# file: terminal
grain test after the join: count(*) 357, count(distinct ticket_id) 144
```

A model said to be one row per credit has 357 rows for 144 tickets. A `unique` test on its key fails in CI before anyone sees the figure.

#### [day1#time-spine] A day with no rows is not a day with zero, until a calendar says so

*Calendars*

| Local day | Credits, queue Q3 |
| --- | --- |
| 1 March | no row |
| 2 March | no row |
| 3 March | 33.49 |
| 4 March | no row |
| 5 March | 41.71 |

- A chart draws a line straight across a missing day
- A time spine is a table with one row per day
- A metric joined to the spine returns every day; the empty ones still need a value

#### [day1#local-time] The month a record falls in depends on the clock that closes it

*Clocks*

- Timestamps arrive in UTC; the business works in local time, three hours ahead
- Records in the last three hours of a UTC month belong to the next local month
- Compute the local date once, in staging, and use it everywhere

#### [day1#read-artifact] Read what the tool compiled, not only what you wrote

*Trust, then verify*

- dbt compiles the YAML into `target/semantic_manifest.json`
- MetricFlow reads only that file
- A key that parses but does not arrive in the manifest changes nothing

```python
# file: python
import json
m = json.load(open("target/semantic_manifest.json"))
[x for x in m["metrics"]
 if x["name"] == "tickets_resolved"]
```

#### [day1#check-grain] Which change fixes the desk's credits total?

*Checkpoint*

**Question:** A model joins credits to messages and sums the credit amount: 5,150.24 for March instead of 2,180.58.

- A. Replace sum(amount) with sum(distinct amount)
- B. Sum credits in a model at credit grain, with no join to messages
- C. Divide the total by the average number of messages per ticket
- D. Add a filter on the month of the message

#### [day1#lab-1-4] Metrics as code with reconciliation tests (part 3 of 4)

Lab 1.4 · 30 min

Find and fix the fan-out in the payments model, add cash collected at payment grain, and put refunds on the calendar

[D1_4_grain.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_4_grain.html)

- [ ] Start the lab and count the payments model's rows (5 min)
- [ ] Write the grain register (5 min)
- [ ] Replace the model with one at payment grain (8 min)
- [ ] Put refunds on the calendar and read the semantic manifest (8 min)
- [ ] Run the check and commit (4 min)
- [ ] ✱ Stretch: Explain why cash collected by category is the wrong question, and name the metric that answers it

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **A bridge, one rule per step.** Every difference gets a cause, and each cause is a choice or an error.
- **Metrics defined once.** As code, with a decision note, read by every consumer by name.
- **Grain before sums.** State what one row is, test it, and never sum across a finer join.

#### [day1#next] Day 2: tested metrics and the semantic model

*Next*

Before then (about 30 minutes): finish any lab of today, and write down one figure in your own work that two reports give differently, with the rule you think causes it.
