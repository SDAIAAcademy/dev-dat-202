---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/slides/day3.html"
---

# Analytics Engineering and Semantic Layers

## Day 3: The semantic layer as the contract

What an open interchange document carries, dashboards as code, certified against exploratory content, and one definition changed through review

#### [day3#title] The semantic layer as the contract

*SDAIA Academy · Analytics Engineering and Semantic Layers*

Day 3: What an open interchange document carries, dashboards as code, certified against exploratory content, and one definition changed through review

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · DEV-DAT-202

#### [day3#agenda] The semantic layer as the contract

*Today*

- **Session 1 · Open interchange specifications and portability**: The document a transformation framework exports, what another tool can rebuild from it, and the state of the open specification
- **Session 2 · Version-controlled definitions**: Dashboards as files of tiles that name metrics, rendered as a role, linted and rendered in CI
- **Session 3 · Certified versus exploratory content**: What makes a page certified, where unreviewed queries live, and a rule CI enforces
- **Session 4 · One metric edit through a pull request**: A change request carried from branch to merge, every moved figure shown, tests updated and a second reviewer

#### [day3#review-day2] The support desk's cache keys its answers on the request alone. What can go wrong?

*Review of Day 2*

**Question:** The queue Q3 lead and the desk manager ask for the same metric, by month, a minute apart.

- A. The second answer is a minute stale
- B. The access rules stop working for every request
- C. The manager is served the Q3 lead's filtered figures, or the reverse
- D. The cache never answers a second request

### Session 1: Open interchange specifications and portability

#### [day3#s1] Open interchange specifications and portability

*Session 1*

- Read the interchange document a transformation framework writes
- Judge which definitions survive the trip to another tool
- Say what the open specification's status means for a team today

#### [day3#why-interchange] An open interchange document lets another tool read the definitions instead of copying them

*Portability*

- Without it, each BI tool keeps its own copy of each metric: Day 2's drift again
- With it, one export, many readers, the same definitions
- Only if the document carries everything the definition depends on

- **The test of a document.** Can someone recompute a metric from the document alone and get the semantic layer's figure?

#### [day3#document-parts] Datasets, fields, relationships and metrics written as expressions

*What a document holds*

```json
// file: support_semantics.json
{"datasets": [{"name": "fct_tickets", "fields": ["ticket_id", "queue", "status"]}],
 "relationships": [{"from": "fct_credits.ticket_id", "to": "fct_tickets.ticket_id"}],
 "metrics": [{"name": "tickets_resolved",
              "expression": "COUNT(CASE WHEN status = 'resolved' THEN ticket_id END)"}]}
```

A simplified sketch on the desk's tables, not a document of any version of the specification.

#### [day3#spec-status] The specification is incubating and moving; the exports are early versions of it

*Status*

- Apache Ossie (incubating): the core specification's draft is at 0.3.0.dev0, with datasets, relationships and metrics at the top level
- dbt-core 1.12.8 writes `target/osi_document.json`, version 0.1.1, in an earlier shape
- So the export is not a document that conforms to the current draft; a reader written for the draft must translate it

> **Perishable.** Both move. Check the versions on the project's pages before each delivery of this session.

#### [day3#questions-for-export] Five questions to ask of every metric in an export

*Reading an export*

- Does every name in the expression exist as a column of a dataset?
- Does each part of a metric keep its own date?
- Is a window or a calendar written down, or only the sum?

- Does a field carry its classification, so a reader knows it is personal?
- Does a relationship say many-to-one, or only which columns match?

#### [day3#recompute] Recompute one metric from the document alone, then compare

*Proof*

1. **Read** the metric's expression and its datasets
2. **Write** plain SQL from that, nothing else
3. **Compare** with the semantic layer's figure

#### [day3#perishable] For now: read simple metrics from the file; everything else through the layer

*Decision*

#### [day3#check-export] Which test shows whether another tool can use an exported metric?

*Checkpoint*

**Question:** The desk exports its semantic model to an interchange document.

- A. Recompute the metric from the document alone and compare with the layer
- B. Validate the file against the specification's schema
- C. Check that the metric's name appears in the file
- D. Open the file in a second tool and look for errors

#### [day3#lab-3-1] Addition: the semantic model in an open interchange document

Lab 3.1 · 35 min

Read the interchange document dbt writes, recompute March net sales from it alone, and judge which metrics another tool would get right

[D3_1_interchange.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_1_interchange.html)

- [ ] Start the lab and open the interchange document (5 min)
- [ ] Write March net sales from the document alone (10 min)
- [ ] Compute net revenue the literal way and compare (6 min)
- [ ] Fill the portability table (9 min)
- [ ] Write the recommendation and commit (5 min)
- [ ] ✱ Stretch: Rewrite the document's net_sales in the specification's flat shape by hand

### Session 2: Version-controlled definitions

#### [day3#s2] Version-controlled definitions

*Session 2*

- Write a dashboard as a file of tiles that name metrics, not SQL
- Render it as a role so the access rules apply to every tile
- Lint and render the dashboards in continuous integration

#### [day3#debrief-3-1] The export carried the sums and lost what made the other metrics right

*Lab 3.1 debrief*

- Year to date was exported with net sales' expression: right name, wrong figure
- Net revenue lost each part's own date
- `order__status` is MetricFlow's name, not a column

- Buyers' personal fields were exported as ordinary dimensions
- No owners, no access rules, no cardinality on relationships

#### [day3#dashboard-file] A dashboard is a file of tiles, and each tile names metrics, not SQL

*Dashboards as code*

```yaml
# file: dashboards/desk_weekly.yml
dashboard: desk_weekly
title: Support desk, weekly
status: certified
owner: the support lead
role: desk_manager
tiles:
  - title: Tickets resolved by week
    metrics: [tickets_resolved]
    group_by: [metric_time__week]
```

#### [day3#render-as-role] Every tile is asked as the dashboard's role, so the access rules apply to the page

*Rendering*

1. **File** tiles and a role
2. **Layer** each tile as that role
3. **Page** Markdown and HTML
4. **Figures** a JSON file of every value

#### [day3#filter-in-role] A restriction belongs to the role, not to the page

*Where filters live*

- **On the page.** A tile's `where` limits the Q3 lead's page to Q3. Copy the tile to a new page and the limit is gone.
- **On the role.** The role's row filter applies to every request as that role, on any page, and cannot be removed by the page.

#### [day3#lint-rules] Lint refuses a dashboard file that breaks a rule, before anyone reviews it

*Rules a machine can check*

- A certified dashboard has an owner and a role
- Every tile of a certified dashboard reads metrics from the semantic layer
- A tile with SQL of its own makes a page exploratory: owner and review date required

```bash
# file: terminal
python tools/dash.py lint
python tools/dash.py render
```

#### [day3#ci-renders] CI builds, tests, lints and renders, in that order

*Continuous integration*

1. **dbt build** models and tests
2. **sl.py test** figures per role
3. **dash.py lint** certification rules
4. **dash.py render** every page

#### [day3#review-a-tile] A reviewer reads a small diff of names, not a page of SQL

*Review*

```diff
// file: dashboards/desk_weekly.yml (diff)
   - title: Tickets resolved by week
-    metrics: [tickets_resolved]
+    metrics: [tickets_resolved, tickets_opened]
     group_by: [metric_time__week]
```

#### [day3#check-dashboards] Where should "Q3 tickets only" live for the queue Q3 lead's page?

*Checkpoint*

**Question:** The Q3 lead must never see another queue's tickets, on any page.

- A. In a where on every tile of the page
- B. In the metric's filter
- C. In a mart built for queue Q3
- D. In the role's row filter in access.yml

#### [day3#lab-3-2] Dashboards as code through a pull request (part 1 of 3)

Lab 3.2 · 35 min

Write the finance and books dashboards as files that read only from the semantic layer, render them as their roles, and add lint and render to CI

[D3_2_dashboards.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_2_dashboards.html)

- [ ] Start the lab and render the example (4 min)
- [ ] Write the finance dashboard (9 min)
- [ ] Write the books dashboard and render it as its role (9 min)
- [ ] Compare a tile with the semantic layer's answer (6 min)
- [ ] Lint and render in CI; commit (7 min)
- [ ] ✱ Stretch: Add a tile the books role may not see, render, and read what the page shows

### Session 3: Certified versus exploratory content

#### [day3#s3] Certified versus exploratory content

*Session 3*

- State what certifies a dashboard and who may certify it
- Move an unreviewed query to an exploratory page with an owner and a review date
- Make CI refuse a certified page that bypasses the semantic layer

#### [day3#what-certifies] A certified page reads only reviewed definitions, has an owner, and is in the register

*Certified content*

- **Reviewed definitions.** Every tile names metrics from the semantic layer.
- **An owner.** A role who answers for its figures.
- **In the register.** Listed with who certified it and when.

#### [day3#who-certifies] The author asks for certification; the metric's owner grants it

*Segregation of duties*

- The analyst who built the page never certifies it
- The owner checks that every tile answers the question its title asks
- The register records both, by role, with the date

#### [day3#exploratory] Unreviewed queries are allowed, on a page that says so, with an owner and a date

*Exploratory content*

- `status: exploratory`: never listed as certified
- An owner who answers questions about it
- A `review_by` date: by then it is certified or removed

> **Why not forbid them?** New questions start as exploration. Forbidding it moves it to spreadsheets, where nobody can see it.

#### [day3#decay] A certified page goes wrong one convenient tile at a time

*How certified pages decay*

1. **Certified** metrics only
2. **A request** "just add this one number"
3. **A SQL tile** on the trusted page, unreviewed

> **What goes wrong.** A rule written only in a wiki. A rule in CI fails the build the day the tile is added.

#### [day3#ci-refuses] CI refuses a certified page with a tile that bypasses the semantic layer

*The rule in CI*

```text
# file: terminal
FAIL desk_weekly.yml: tile 'Messages per ticket' has its own SQL; a certified dashboard reads only from the semantic layer
lint: 2 dashboards, 1 problem
```

Two honest fixes: make the tile a metric, through review, or move it to an exploratory page.

#### [day3#unagreed-question] Some tiles are not wrong, only not agreed yet

*A fair question without a definition*

- **Messages per ticket.** Count automatic replies? Spam tickets? Tickets still open? Until the support lead decides, the figure has no definition.
- **Where it goes.** An exploratory page, owned, with a review date, and a request to the owner to decide.

#### [day3#register] One table lists every page, its status, its owner and who certified it

*The register*

| Page | Status | Owner | Certified by |
| --- | --- | --- | --- |
| desk_weekly | certified | support lead | support lead, on the analyst's request |
| desk_explore | exploratory, review by a set date | support lead | not certified |

#### [day3#check-certified] CI fails: a certified page has a SQL tile the operations team uses daily. What is the right fix?

*Checkpoint*

**Question:** The tile's question has no agreed definition yet.

- A. Mark the whole page exploratory
- B. Move the tile to an exploratory page with an owner and a review date
- C. Delete the tile
- D. Add the page to a list of exceptions in the lint step

#### [day3#lab-3-3] Dashboards as code through a pull request (part 2 of 3)

Lab 3.3 · 35 min

Make CI pass again by certifying the operations dashboard properly: metrics only, with the unreviewed query moved to an exploratory page

[D3_3_certified.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_3_certified.html)

- [ ] Start the lab, run CI and read the failure (4 min)
- [ ] Read the two SQL tiles: which is an error, which a question (7 min)
- [ ] Replace the cash tile with cash_collected (7 min)
- [ ] Move lines per order to an exploratory page (7 min)
- [ ] Register the dashboards, run CI, commit (10 min)
- [ ] ✱ Stretch: Turn lines per order into a metric and say which dashboard the tile moves to

### Session 4: One metric edit through a pull request

#### [day3#s4] One metric edit through a pull request

*Session 4*

- Carry a change request from a branch to a merge with the evidence a reviewer needs
- Show every dashboard figure the change moves, before and after
- Keep tests honest when a definition changes: update them, never delete them

#### [day3#change-request] A definition changes because its owner asks, in writing, with acceptance criteria

*A change request*

- **The desk's request.** "From next month, spam tickets that an agent closed count as resolved work." From: the support lead.

- One edit to the definition; no page file changes
- Every moved figure shown before and after
- Tests updated in the same pull request
- Reviewed and merged by someone else

#### [day3#one-edit-moves] One edit to the metric moves every page that reads it

*The point of the layer*

| March 2026, tickets_resolved | Before | After |
| --- | --- | --- |
| Desk monthly page, March | 610 | 653 |
| Staffing page, March | 610 | 653 |

The metric's filter dropped "not spam"; no page file changed. From `labs/_tools/slide_examples.py bridge`, steps D0 and D1.

#### [day3#pr-flow] The pull request carries the evidence a reviewer needs

*From branch to merge*

1. **Before** render; keep the figures
2. **Branch** edit, update tests, rebuild
3. **After** render; diff the figures
4. **Review** a second person merges

```bash
# file: terminal
python tools/dash.py diff figures_before.json site/figures.json
```

#### [day3#tests-honest] When a definition changes, the tests that pinned the old one fail: update them, never delete them

*Tests after a change*

- A failing expectation is the evidence that the change reached the figures
- Update its reference SQL to the new rule, in the same pull request
- A deleted test is a rule nobody checks any more

#### [day3#rebuild-copies] Rebuild the rollups before rendering, or the page shows the old rule

*Copies*

#### [day3#pr-template] A reviewer approves what the pull request shows, nothing it only claims

*The reviewer's checklist*

- The request and its owner
- The one edit
- Every changed figure, before and after

- Each updated test and why it changed
- The decision note updated
- CI green

#### [day3#merge-by-reviewer] The author never merges their own change to a definition

*Segregation of duties*

```bash
# file: terminal
git switch main
git -c user.name="Participant B" -c user.email="participant-b@example.invalid" merge --no-ff cr-desk-01
```

#### [day3#check-pr] After the desk's edit, an expectation for March fails. What belongs in the pull request?

*Checkpoint*

**Question:** The expectation pinned 610 resolved tickets; the new rule gives 653.

- A. Delete the expectation, since the rule changed
- B. Raise the expectation's tolerance until it passes
- C. Update its reference SQL to the new rule and explain the change
- D. Mark the expectation as skipped until next month

#### [day3#live-review-preview] In the capstone review the assessor names a metric, and you change it live

*The capstone's live review*

- Five minutes: change the definition, update the tests, show every figure that moves
- The same move as this lab, on your own repository
- So do the merge yourself today, do not only watch it

#### [day3#lab-3-4] Dashboards as code through a pull request (part 3 of 3)

Lab 3.4 · 30 min

Change net sales for change request CR-07 on a branch, show every moved figure, update the pinned tests, get a review and merge

[D3_4_pull_request.html](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_4_pull_request.html)

- [ ] Start the lab, render before, branch (4 min)
- [ ] Edit net_sales; update the decision note and glossary (6 min)
- [ ] Run the tests; update the ones that pinned the old rule (7 min)
- [ ] Diff the dashboards and write the pull request (8 min)
- [ ] Review with a neighbour and merge (5 min)
- [ ] ✱ Stretch: Say which readers must hear about CR-07 before the merge, and how you would tell them

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Exports are not yet the contract.** Recompute before you trust a definition read from a file.
- **Pages only name metrics.** Certified pages read the layer as a role; CI enforces it.
- **One edit, every page.** Through a pull request with the evidence, merged by someone else.

#### [day3#next] Day 4: natural-language querying, measured

*Next*

Before then (about 30 minutes): finish any lab of today, and write three questions a manager might type about net revenue that you think a model would answer wrongly.
