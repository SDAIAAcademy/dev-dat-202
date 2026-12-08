---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/slides/day2.html"
---

# Analytics Engineering and Semantic Layers

## Day 2: Tested metrics and the semantic model

Reconciliation tests and owners, entities and joins, access rules that fail closed, and the cost of a query

#### [day2#title] Tested metrics and the semantic model

*SDAIA Academy · Analytics Engineering and Semantic Layers*

Day 2: Reconciliation tests and owners, entities and joins, access rules that fail closed, and the cost of a query

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · DEV-DAT-202

#### [day2#agenda] Tested metrics and the semantic model

*Today*

- **Session 1 · Reconciliation tests, documentation and ownership**: Tests that tie a metric to the source, a broken model that proves them, and an owner for every metric
- **Session 2 · Entities, joins and dimensions**: What a semantic layer adds to a dimensional model, and how entities let an engine join safely
- **Session 3 · Access rules and classification-aware fields**: Classification labels on fields, role rules with row filters, and a layer that refuses rather than leaks
- **Session 4 · Pre-aggregation, caching and query cost**: Rows read and time per query, rollups that answer only what they can, and figures that go stale

#### [day2#review-day1] Which statement about the support desk's metrics is true?

*Review of Day 1*

**Question:** The desk defines tickets_opened and tickets_resolved as simple metrics on its ticket mart, and resolution share as resolved over opened.

- A. The share by month equals the average of the three queues' monthly shares
- B. The share stays right by queue or by day, because both sums are taken at the grain asked
- C. Joining messages to the mart leaves both counts unchanged
- D. Each dashboard should add the resolved filter itself

### Session 1: Reconciliation tests, documentation and ownership

#### [day2#s1] Reconciliation tests, documentation and ownership

*Session 1*

- Write a test that reconciles a mart's monthly totals to the raw source
- Show that the test can fail by breaking the model on purpose
- Give every metric an owner and a description that CI checks

#### [day2#debrief-1-4] A key that parses is not a key that arrives

*Lab 1.4 debrief*

- dbt-core 1.12.8 accepts `fill_nulls_with: 0` on a simple metric
- The compiled semantic manifest shows `"fill_nulls_with": null`: the empty days stayed empty
- The reference puts refunds on the calendar, then a derived metric applies `coalesce(..., 0)`

> **Habit.** After every change, find your metric in `target/semantic_manifest.json`. Recheck on each upgrade: a later version may carry the key.

#### [day2#reconcile-idea] A reconciliation test recomputes a total from the source and compares, month by month

*Reconciliation tests*

1. **Source side** from the raw extract, its own casts and filters
2. **Mart side** the same total from the model
3. **Compare** any month that differs is a failing row

In dbt, a test is a query that returns the rows that are wrong; no rows, the test passes.

#### [day2#independent-source] The source side must not reuse the model it is testing

*Independence*

- **Tests nothing.** Source side selects from the staging model: both sides share its casts and filters, so a mistake there is on both sides and cancels out.
- **Tests the model.** Source side reads the raw extract, casts and filters on its own, and states each rule again in plain SQL.

> **What goes wrong.** An inner join between the two sides hides a month that is missing from one of them. Use a full join.

#### [day2#prove-it-fails] Break the model on purpose, and watch the test catch it

*A test must be able to fail*

```text
# file: terminal
fct_tickets: 0 months differ
fct_tickets_broken: 3 months differ
  2026-03: source 653, mart 694
  2026-04: source 632, mart 659
  2026-05: source 44, mart 45
```

The desk's mart with its test-ticket filter removed: every month with test tickets fails.

#### [day2#tolerance] Money reconciles to the cent; anything looser is a stated decision

*Tolerances*

- Sums of decimals from the same rows give the same cents: compare exactly
- A tolerance hides small errors that recur every month; write one only with its reason
- Counts reconcile exactly too

#### [day2#owners-in-ci] Every metric has an owner and a description, and CI refuses one without

*Ownership*

```bash
# file: terminal
python tools/sl.py validate    # every metric owned and described
```

- Owners are roles (the finance lead), never a person's name: the repository is shared
- The owner approves changes to the definition; the author never approves their own

#### [day2#check-reconcile] Why does this test pass while the mart is wrong?

*Checkpoint*

**Question:** The desk's test compares resolved tickets by month: source side `from stg_tickets where not is_test`, mart side from `fct_tickets`. A cast in `stg_tickets` drops the time of day, so late tickets land in the wrong month.

- A. The tolerance is too wide
- B. The error affects too few tickets to show
- C. The test needs a full join
- D. Both sides read stg_tickets, so they share the same wrong cast

#### [day2#lab-2-1] Metrics as code with reconciliation tests (part 4 of 4)

Lab 2.1 · 35 min

Reconcile net sales, refunds and cash collected to the raw extracts with dbt tests, give every metric an owner, and make CI check both

[D2_1_reconcile_tests.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_1_reconcile_tests.html)

- [ ] Start the lab and read the stub test (3 min)
- [ ] Write the net sales reconciliation test (10 min)
- [ ] Write the refunds and cash tests (8 min)
- [ ] Owners and descriptions, checked in CI (8 min)
- [ ] Break the model on purpose, watch a test fail, undo, commit (6 min)
- [ ] ✱ Stretch: Decide when a tolerance wider than one cent is acceptable, and who may decide it

### Session 2: Entities, joins and dimensions

#### [day2#s2] Entities, joins and dimensions

*Session 2*

- Tell a semantic layer from a dimensional model and from a BI tool's internal model
- Declare primary and foreign entities so the engine can plan the joins
- Query a metric by a dimension that sits one or two joins away

#### [day2#three-models] A semantic layer, a dimensional model and a BI tool's model hold definitions in different places

*Three things called a model*

| Kind | Where the metric's definition lives | Who can use it |
| --- | --- | --- |
| Dimensional model | Nowhere: tables at a stated grain; each query sums its own way | Anyone with SQL, each in their own way |
| BI tool's internal model | Inside one tool's files | That tool's users only |
| Semantic layer | In one place outside every tool, compiled to SQL on request | Every tool, notebook and query service, by name |

#### [day2#deciding-sentence] One question sorts a description: where is the metric defined, and who else can ask for it?

*Reading a description*

- **A parallel description.** "The support desk's staffing workbook has a calculated field for handling time; the quality team rebuilt the same field in their own workbook last quarter."
- **The deciding sentence.** "Rebuilt ... in their own workbook": the definition lives inside each tool's files, so each team keeps its own. A BI tool's internal model, with the drift risk that comes with it.

#### [day2#entities] Entities tell the engine which keys join, and in which direction

*Entities*

```yaml
# file: models/marts/support.yml
- name: fct_tickets
  columns:
  - name: ticket_id
    entity: {type: primary, name: ticket}
  - name: buyer_id
    entity: {type: foreign, name: buyer}
- name: dim_buyers
  columns:
  - name: buyer_id
    entity: {type: primary, name: buyer}
```

#### [day2#join-paths] A dimension one or two joins away is named by its path

*Join paths*

1. **credit** the metric's model
2. **ticket** foreign to primary
3. **buyer** foreign to primary
4. **segment** `buyer__segment`

Ask for credits by `buyer__segment`; the engine plans both joins, each many-to-one.

#### [day2#entities-prevent] The engine aggregates each metric at its own grain before it joins

*What it prevents*

- Two metrics from two models are summed separately, then joined on the requested dimensions
- The Day 1 fan-out and chasm traps cannot be written by a consumer who asks by name
- A wrong entity type still breaks it: a fact marked primary on a key that repeats

> **What goes wrong.** Declaring buyer as primary on a fact table: the engine then believes the fact has one row per buyer.

#### [day2#dims-on-facts] Put the keys a metric needs on its fact, not in every query

*Modelling for the layer*

- Credits get `buyer_id` from their ticket, once, in the mart
- Then credits by buyer segment is one hop shorter and one join safer
- Dimension tables get a key test: one row per buyer, or every join fans out

- **Rule of thumb.** If two consumers would write the same join, the join belongs in the model.

#### [day2#query-by-path] One request, any reachable dimension

*Querying*

```bash
# file: terminal
python tools/sl.py query --metrics refunds --group-by buyer__segment --month 2026-03
python tools/sl.py query --metrics net_sales --group-by seller__tier --explain
```

#### [day2#check-models] Which kind is this description?

*Checkpoint*

**Question:** "Handling time is defined once in a repository. The staffing workbook, the quality notebook and the desk's chat assistant each ask a query service for it by name, and the service writes the SQL."

- A. A semantic layer
- B. A dimensional model
- C. A BI tool's internal model
- D. Three copies of one definition

#### [day2#lab-2-2] Semantic model with role-based access (part 1 of 3)

Lab 2.2 · 35 min

Classify four architecture descriptions, add buyer and seller dimensions with their entities, and query net sales by seller tier and refunds by buyer segment

[D2_2_entities.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_2_entities.html)

- [ ] Start the lab and classify the four architecture descriptions (7 min)
- [ ] Write stg_buyers, dim_buyers and dim_sellers (8 min)
- [ ] Declare the buyer and seller entities on the facts (8 min)
- [ ] Query by seller tier and buyer segment; read the SQL (8 min)
- [ ] Run the check and commit (4 min)
- [ ] ✱ Stretch: Group refunds by order_line__order__zone and explain the path the engine took

### Session 3: Access rules and classification-aware fields

#### [day2#s3] Access rules and classification-aware fields

*Session 3*

- Label every dimension and identifier with a classification level and a personal flag
- Write role rules: a row filter and the labels a role may not see
- Prove that a rule fails closed when it cannot apply

#### [day2#national-levels] The Data Classification Policy sets four levels for government data

*National reference*

- Top Secret, Secret, Restricted, Public
- Issued by the National Data Management Office (NDMO) of SDAIA, version 1, 2020, as published on SDAIA's website when this course was written
- It binds government entities; private companies often borrow its levels

- **Also named by the catalog.** NDMO Data Management and Personal Data Protection Standards, Business Intelligence and Analytics domain. Read it before applying these labs at work.

#### [day2#case-labels] The marketplace labels every field: public or restricted, and personal or not

*The case organisation's own rule*

- **public.** Anyone with the analytics tools: category, zone, channel.
- **restricted.** Roles that need it: seller contract terms, identifiers.
- **personal.** About an identifiable buyer: e-mail, birth year, district. Never a report dimension.

This register is the marketplace's own rule, borrowing two of the national level names. It is not a national text.

#### [day2#labels-in-meta] Each label sits on the field, so every tool reads the same one

*Labels as code*

```yaml
# file: models/marts/support.yml
- name: contact_email
  config:
    meta: {classification: restricted, personal: true}
- name: queue
  config:
    meta: {classification: public}
  dimension: {type: categorical}
```

#### [day2#role-rules] A role is a row filter plus the labels it may not see

*Role rules*

```yaml
# file: access.yml
roles:
  queue_q3_lead:
    description: The lead of queue Q3. Q3 rows only; no personal data.
    row_filter: "{{ Dimension('ticket__queue') }} = 'Q3'"
    deny_classifications: [personal]
```

Every query runs as a role. The filter is added to it; a request that names a denied field is refused.

#### [day2#fail-closed] When a row filter cannot apply, the answer is a refusal, not every row

*Failing closed*

- **Fails open.** A metric on messages has no queue dimension; the filter is skipped; the Q3 lead sees every queue's messages.
- **Fails closed.** The filter cannot be added, so the request is refused and the refusal is logged with its reason.

#### [day2#pin-in-tests] Pin each role's figures and refusals in tests that CI runs

*Tests per role*

```yaml
# file: tests/semantic_expectations.yml
- name: q3 lead sees only Q3 credits
  role: queue_q3_lead
  query: {metrics: [credits], group_by: [metric_time__month]}
  reference_sql: select ... from stg_credits ... where queue = 'Q3'
- name: q3 lead cannot group by buyer district
  role: queue_q3_lead
  query: {metrics: [credits], group_by: [buyer__district]}
  expect: refused
```

#### [day2#genai-preview] The labels decide what a generative AI tool may ever be shown

*Why labels matter on Day 4*

- SDAIA's Generative Artificial Intelligence Guidelines for Government (version 1, May 2025), section 3.5, item 1: refrain from entering data classified restricted or higher
- For analysing data with generative AI, the same guidelines' first best practice: public or open data only
- The marketplace applies that limit to its own fields as its own rule: only names and descriptions of public fields, never a row

#### [day2#check-access] The queue Q3 lead asks for messages by day. What should the layer do?

*Checkpoint*

**Question:** Messages have no queue dimension the Q3 filter can reach.

- A. Answer without the filter, since it cannot apply
- B. Return an empty result
- C. Refuse, and log the reason
- D. Join messages to queues by the nearest matching column

#### [day2#lab-2-3] Semantic model with role-based access (part 2 of 3)

Lab 2.3 · 35 min

Classify the fields, write the finance and books roles, and pin each role's reference figures and refusals in tests CI runs

[D2_3_access.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_3_access.html)

- [ ] Start the lab; run validate and read its failures (4 min)
- [ ] Classify the dimensions and identifiers (8 min)
- [ ] Write the two roles in access.yml (7 min)
- [ ] Write the expectations: figures and refusals (11 min)
- [ ] Add the test to CI and commit (5 min)
- [ ] ✱ Stretch: Add an operations role and say which expectations it needs

### Session 4: Pre-aggregation, caching and query cost

#### [day2#s4] Pre-aggregation, caching and query cost

*Session 4*

- Measure a query's cost in rows read and in time
- Declare a rollup and say which queries it may answer
- Say when a cached or rolled-up figure goes stale and what clears it

#### [day2#cost-two-numbers] A query has two costs: rows read, which the data fixes, and time, which the machine does

*Query cost*

```bash
# file: terminal
python tools/sl.py query --metrics net_sales --group-by order__zone --month 2026-03 --cost
```

- Rows in the tables read: the same on every computer for the same data
- Seconds: depend on the machine, its load and its cache; always labelled so

#### [day2#timing-honest] Time a query several times, and say where it ran

*Measuring honestly*

- The first run pays for reading files; later runs often do not
- On a small table a rollup may not be faster at all: the gain grows with the data
- Report the median of a few runs, the machine, and "machine-dependent"

#### [day2#rollup] A rollup stores sums at a coarser grain, so a query reads far fewer rows

*Pre-aggregation*

```text
# file: terminal
rows in the tables read: detail 1,744; rollup 101
March credits: detail 2,159.23; rollup 2,159.23
```

The desk's credits by local day and queue: the same March total from a sixteenth of the rows.

#### [day2#what-rollups-answer] Sums add up again; distinct counts do not

*Which queries a rollup may answer*

```text
# file: terminal
tickets with a message in March: daily distinct counts added up 929; distinct over the month 807
```

- A ticket with messages on three days counts three times in the daily counts
- A rollup may answer a request only at its grain or coarser, with its dimensions, for metrics that are sums

#### [day2#rollup-and-roles] A role's row filter needs its dimension in the rollup

*Rollups and access*

- The Q3 lead's filter names `ticket__queue`: a rollup without queue cannot answer for that role
- Then the query goes to the detail tables, correctly and more slowly
- Never the other way: a rollup is not a way round a filter

#### [day2#cache-keys] A cached answer is safe only while everything it depended on is unchanged

*Caching*

- The request and the role
- The compiled semantic manifest
- The access rules
- The warehouse file: its size and modification time

> **What goes wrong.** A cache keyed on the request alone serves one role's answer to another role.

#### [day2#stale] A rollup is a copy: it is stale from the next build until it is rebuilt

*Staleness*

1. **dbt build** new rows in the marts
2. **Stale** the rollup still holds yesterday's sums
3. **Rebuild** in the same CI run, after the build

The cache clears itself when the warehouse file changes; a rollup does not.

#### [day2#check-rollup] Which request may the desk's rollup answer?

*Checkpoint*

**Question:** The rollup holds credits and distinct tickets by local day and queue.

- A. Distinct tickets with credits in March
- B. Credits by month and queue
- C. Credits by hour of the day
- D. Credits by buyer segment

#### [day2#lab-2-4] Semantic model with role-based access (part 3 of 3)

Lab 2.4 · 30 min

Measure query cost, add a rollup, prove it returns the detail tables' figures for both roles, and note what it cannot answer

[D2_4_preagg.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_4_preagg.html)

- [ ] Start the lab; measure three queries without cache or rollup (6 min)
- [ ] Declare the rollup and build it (6 min)
- [ ] Measure again and compare with the cache (6 min)
- [ ] Pin rollup against detail in a test; CI rebuilds it (7 min)
- [ ] Write the notes and commit (5 min)
- [ ] ✱ Stretch: Say what the helper would need to know to serve net_revenue from the rollup

#### [day2#wrap-up] Three things to keep

*Day 2 · wrap-up*

- **Tests that can fail.** Reconcile to the raw source, on its own casts, and break the model once to prove it.
- **Entities plan the joins.** Each metric summed at its own grain, then joined many-to-one.
- **Refuse rather than leak.** Labels on every field, rules per role, and a refusal when a rule cannot apply.

#### [day2#next] Day 3: the semantic layer as the contract

*Next*

Before then (about 30 minutes): finish any lab of today, and skim the front page of the open interchange project listed in the README's sources.
