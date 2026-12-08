---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/index.html"
---

# Analytics Engineering and Semantic Layers

هندسة التحليلات والطبقات الدلالية

AI Engineering Track · 4 teaching days + capstone day · 30 hours · Level 200

Define each metric once as tested code, serve it through a semantic model with access rules, ship dashboards through review, and measure natural-language querying before anyone relies on it

Participants take over the analytics of a fictional online marketplace whose three dashboards report three different net-revenue figures. They define metrics once as tested code, build a semantic model of joins, dimensions and access rules over a dimensional layer, and rebuild two dashboards as version-controlled code. They then measure how often a language model answers 60 business questions correctly against the raw schema and through the semantic layer. Metric and dashboard design for analysts is SPC-ANL-203.

**Who it is for:** Practitioners. Software, data and analytics engineers, BI developers and data modellers who move data from source systems to the people, models and agents that use it.

**Format:** Intensive: 4 teaching days and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**The online marketplace.** A fictional online marketplace that sells books, stationery, toys and hobby supplies from about sixty third-party sellers, whose finance, books category and operations dashboards report three different net-revenue figures for the same month. Every lab works on one analytics repository and on synthetic orders, lines, payments, refunds, shipments, returns and payouts for January to June 2026, generated on the participant's computer from a seed; buyers, sellers, items and orders are letter-prefixed codes, and people in the case are roles.

## The course

### Day 1: One definition of net revenue

Slides: https://sdaiaacademy.github.io/dev-dat-202/slides/day1.md

- **Session 1: Three dashboards, three numbers**
  - Trace a dashboard figure back to the rules of the query behind it
  - Build a bridge that changes one rule per step between two figures
  - Separate the differences that are choices of definition from the ones that are errors
  - [Lab 1.1: Reconcile three definitions of net revenue (AI-off) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_1_reconcile.html)
- **Session 2: Layered models reviewed through continuous integration**
  - Split a transformation into staging, intermediate and mart layers with one job each
  - State the grain of each mart and prove it with unique and not-null tests
  - Run the repository's continuous integration on your computer and read a failing step
  - [Lab 1.2: Metrics as code with reconciliation tests (part 1 of 4) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_2_layers.html)
- **Session 3: Simple, ratio, cumulative and derived metrics**
  - Define a simple metric with its aggregation, expression and filter
  - Build ratio, derived and cumulative metrics from simple ones
  - Record each metric's decisions in a note a reviewer can check
  - [Lab 1.3: Metrics as code with reconciliation tests (part 2 of 4) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_3_metric_types.html)
- **Session 4: Grain, time spines and fan-out traps**
  - Spot a join that multiplies rows before an aggregate
  - Fix a fan-out by modelling at the grain of the fact
  - Put a metric on the calendar and check what the compiled artifact kept
  - [Lab 1.4: Metrics as code with reconciliation tests (part 3 of 4) (30 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D1_4_grain.html)

### Day 2: Tested metrics and the semantic model

Slides: https://sdaiaacademy.github.io/dev-dat-202/slides/day2.md

- **Session 1: Reconciliation tests, documentation and ownership**
  - Write a test that reconciles a mart's monthly totals to the raw source
  - Show that the test can fail by breaking the model on purpose
  - Give every metric an owner and a description that CI checks
  - [Lab 2.1: Metrics as code with reconciliation tests (part 4 of 4) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_1_reconcile_tests.html)
- **Session 2: Entities, joins and dimensions**
  - Tell a semantic layer from a dimensional model and from a BI tool's internal model
  - Declare primary and foreign entities so the engine can plan the joins
  - Query a metric by a dimension that sits one or two joins away
  - [Lab 2.2: Semantic model with role-based access (part 1 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_2_entities.html)
- **Session 3: Access rules and classification-aware fields**
  - Label every dimension and identifier with a classification level and a personal flag
  - Write role rules: a row filter and the labels a role may not see
  - Prove that a rule fails closed when it cannot apply
  - [Lab 2.3: Semantic model with role-based access (part 2 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_3_access.html)
- **Session 4: Pre-aggregation, caching and query cost**
  - Measure a query's cost in rows read and in time
  - Declare a rollup and say which queries it may answer
  - Say when a cached or rolled-up figure goes stale and what clears it
  - [Lab 2.4: Semantic model with role-based access (part 3 of 3) (30 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D2_4_preagg.html)

### Day 3: The semantic layer as the contract

Slides: https://sdaiaacademy.github.io/dev-dat-202/slides/day3.md

- **Session 1: Open interchange specifications and portability**
  - Read the interchange document a transformation framework writes
  - Judge which definitions survive the trip to another tool
  - Say what the open specification's status means for a team today
  - [Lab 3.1: Addition: the semantic model in an open interchange document (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_1_interchange.html)
- **Session 2: Version-controlled definitions**
  - Write a dashboard as a file of tiles that name metrics, not SQL
  - Render it as a role so the access rules apply to every tile
  - Lint and render the dashboards in continuous integration
  - [Lab 3.2: Dashboards as code through a pull request (part 1 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_2_dashboards.html)
- **Session 3: Certified versus exploratory content**
  - State what certifies a dashboard and who may certify it
  - Move an unreviewed query to an exploratory page with an owner and a review date
  - Make CI refuse a certified page that bypasses the semantic layer
  - [Lab 3.3: Dashboards as code through a pull request (part 2 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_3_certified.html)
- **Session 4: One metric edit through a pull request**
  - Carry a change request from a branch to a merge with the evidence a reviewer needs
  - Show every dashboard figure the change moves, before and after
  - Keep tests honest when a definition changes: update them, never delete them
  - [Lab 3.4: Dashboards as code through a pull request (part 3 of 3) (30 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D3_4_pull_request.html)

### Day 4: Natural-language querying, measured

Slides: https://sdaiaacademy.github.io/dev-dat-202/slides/day4.md

- **Session 1: Text-to-SQL failure modes**
  - Name the usual failures of text-to-SQL over raw tables
  - Read a generated query and say which business rule it broke
  - Explain why a plausible wrong figure costs more than an error message
  - [Lab 4.1: Natural-language querying with and without the semantic layer (part 1 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D4_1_raw_schema.html)
- **Session 2: Context from semantic layer, glossary and examples**
  - Assemble a model's context from the semantic layer's public names and descriptions
  - Keep restricted and personal fields out, by rule and by code
  - Check that worked examples do not repeat test questions
  - [Lab 4.2: Natural-language querying with and without the semantic layer (part 2 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D4_2_context.html)
- **Session 3: Execution accuracy and safeguards**
  - Score answers by execution accuracy against reference results
  - Report accuracy by question type with intervals and a paired comparison
  - Probe the access rules with questions that try to get round them
  - [Lab 4.3: Natural-language querying with and without the semantic layer (part 3 of 3) (35 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D4_3_accuracy.html)
- **Session 4: Deciding what to route**
  - Turn a tolerance for wrong figures into a routing rule per question type
  - Say how many questions it takes to show a rate below the tolerance
  - Write a routing memo you can defend, and choose the capstone subject area
  - [Lab 4.4: Addition: the routing decision memo and the capstone subject area (30 min)](https://sdaiaacademy.github.io/dev-dat-202/labs/D4_4_routing.html)

### Capstone: Capstone: a new subject area, its evaluation and its memo

Slides: https://sdaiaacademy.github.io/dev-dat-202/slides/capstone.md

## Capstone

A new marketplace subject area with metrics, semantic model, a dashboard and a querying evaluation, closed by a decision memo and a ten-minute review

**What you submit:** Individual. A public GitHub repository link: the analytics repository extended with one new subject area (seller payouts and commissions, delivery performance, or returns), with its metrics and decision notes, reconciliation tests, semantic models, classifications and role rules, one certified dashboard merged through a reviewed pull request, a natural-language querying evaluation of at least 20 questions on the area with its report, the CI logs, and a decision memo. On the capstone day: a ten-minute review, five minutes defending the memo and five minutes in which the participant changes a metric the assessor names and traces its effect to the dashboard.

**Rubric:**

- Metrics as code: the area's metrics are defined once with a decision note each, reconcile to the source extracts in tests, and the planted data problems of the area are found and handled: 25%
- Semantic model and access: entities, joins and dimensions serve every metric; fields are classified; each role gets its reference figures and its refusals, and an unreachable row filter fails closed: 20%
- Dashboard through review: one certified dashboard reads only from the semantic layer and reached main through a reviewed pull request with CI passing: 15%
- Querying evaluation: execution accuracy by question type with intervals and error categories, examples that do not leak test questions, and access probes run through the semantic layer: 20%
- Decision memo and review: a routing decision per question type against a stated tolerance, with safeguards and segregation of duties, defended live; the named metric change is made and traced correctly: 20%

## Outcomes

- **LO1** Explain how a semantic layer differs from a dimensional model and from a business intelligence (BI) tool's internal model, given four short architecture descriptions (Awareness) Evidence: a comparison matching the reference on three of four
- **LO2** Implement metric definitions as code, including ratios, time grains and filters, with tests that reconcile them to source totals, given three conflicting definitions of net revenue (Applied) Evidence: a metrics file with a decision note per metric and passing tests
- **LO3** Configure a semantic model with entities, joins, dimensions and row-level access rules, given the marketplace marts and two user roles (Applied) Evidence: semantic queries returning the reference figures for each role
- **LO4** Prepare dashboards as code that read only from the semantic layer and ship through review, given a repository with continuous integration (Applied) Evidence: a merged change in which one metric edit updates both dashboards
- **LO5** Measure the execution accuracy of natural-language querying with and without the semantic layer, given 60 questions with reference answers and a fixed model (Applied) Evidence: a report with accuracy by question type, error categories and intervals
- **LO6** Decide which questions may be routed to natural-language querying, and under which safeguards, given the evaluation and a stated tolerance for wrong figures (Performance) Evidence: a decision memo defended in review

## Tools

- **Transformation framework:** SQLMesh, dbt
- **Semantic layer and interchange format:** Cube Core, the transformation framework's semantic layer, Apache Ossie (incubating) definitions
- **Analytical engine:** DuckDB, PostgreSQL
- **Dashboards as code:** Apache Superset with versioned exports, Markdown-and-SQL report generators
- **Language model under test, behind a standard chat API:** a locally served open-weight model, a hosted model on a free tier
- **Continuous integration:** GitHub Actions, GitLab CI

## Prerequisites

- DEV-DAT-201 Modern Data Engineering
- Uses Git to branch, commit and open a review

## Sources

### National references

- [SDAIA (NDMO): Data Management and Personal Data Protection Standards, version 1.5, 2021 (Business Intelligence and Analytics domain)](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataManagementPersonalDataProtectionStandards.pdf)
- [SDAIA (NDMO): Data Classification Policy, version 1, 2020](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [SDAIA: Generative Artificial Intelligence Guidelines for Government, version 1, May 2025](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)

### Metrics and semantic models

- [dbt documentation: metrics overview (simple, ratio, cumulative, derived and conversion metrics)](https://docs.getdbt.com/docs/build/metrics-overview)
- [dbt documentation: simple metrics](https://docs.getdbt.com/docs/build/simple)
- [dbt documentation: semantic models](https://docs.getdbt.com/docs/build/semantic-models)

### Open interchange

- [Apache Ossie (incubating): project site](https://ossie.apache.org/)
- [Apache Ossie: core specification](https://github.com/apache/ossie/blob/main/core-spec/spec.md)
- [Apache Incubator: Ossie project status](https://incubator.apache.org/projects/ossie.html)

### Natural-language querying

- [Sequeda, Allemang and Jacob (2023): A Benchmark to Understand the Role of Knowledge Graphs on Large Language Model's Accuracy for Question Answering on Enterprise SQL Databases](https://arxiv.org/abs/2311.07509)

---

SDAIA Academy · AI Engineering Track · Analytics Engineering and Semantic Layers

Course version 2027.1.1 · engine 1.0.0 · built 2026-12-08 · commit 474aa00
