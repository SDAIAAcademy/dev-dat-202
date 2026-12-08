<!-- academy:title -->
# Analytics Engineering and Semantic Layers

هندسة التحليلات والطبقات الدلالية

AI Engineering Track · SDAIA Academy · DEV-DAT-202 · Level 200

REPLACE: one line under the title: what participants can do after the course

Participants take over the analytics of a fictional online marketplace whose three dashboards report three different net-revenue figures. They define metrics once as tested code, build a semantic model of joins, dimensions and access rules over a dimensional layer, and rebuild two dashboards as version-controlled code. They then measure how often a language model answers 60 business questions correctly against the raw schema and through the semantic layer. Metric and dashboard design for analysts is SPC-ANL-203.

**Format:** Intensive: 4 teaching days and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/dev-dat-202/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Explain how a semantic layer differs from a dimensional model and from a business intelligence (BI) tool's internal model, given four short architecture descriptions | Awareness | a comparison matching the reference on three of four |
| LO2 | Implement metric definitions as code, including ratios, time grains and filters, with tests that reconcile them to source totals, given three conflicting definitions of net revenue | Applied | a metrics file with a decision note per metric and passing tests |
| LO3 | Configure a semantic model with entities, joins, dimensions and row-level access rules, given the marketplace marts and two user roles | Applied | semantic queries returning the reference figures for each role |
| LO4 | Prepare dashboards as code that read only from the semantic layer and ship through review, given a repository with continuous integration | Applied | a merged change in which one metric edit updates both dashboards |
| LO5 | Measure the execution accuracy of natural-language querying with and without the semantic layer, given 60 questions with reference answers and a fixed model | Applied | a report with accuracy by question type, error categories and intervals |
| LO6 | Decide which questions may be routed to natural-language querying, and under which safeguards, given the evaluation and a stated tolerance for wrong figures | Performance | a decision memo defended in review |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day1.html`](slides/day1.html) |
| Day 2 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day2.html`](slides/day2.html) |
| Day 3 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day3.html`](slides/day3.html) |
| Day 4 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**REPLACE: the name of the fictional organisation every lab works on.** REPLACE: two sentences on the case study and its synthetic data

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | REPLACE: what participants build in lab 1.1 | [`D1_1.html`](labs/D1_1.html) |
| 1.2 | Day 1 · Session 2 | REPLACE: what participants build in lab 1.2 | [`D1_2.html`](labs/D1_2.html) |
| 1.3 | Day 1 · Session 3 | REPLACE: what participants build in lab 1.3 | [`D1_3.html`](labs/D1_3.html) |
| 1.4 | Day 1 · Session 4 | REPLACE: what participants build in lab 1.4 | [`D1_4.html`](labs/D1_4.html) |
| 2.1 | Day 2 · Session 1 | REPLACE: what participants build in lab 2.1 | [`D2_1.html`](labs/D2_1.html) |
| 2.2 | Day 2 · Session 2 | REPLACE: what participants build in lab 2.2 | [`D2_2.html`](labs/D2_2.html) |
| 2.3 | Day 2 · Session 3 | REPLACE: what participants build in lab 2.3 | [`D2_3.html`](labs/D2_3.html) |
| 2.4 | Day 2 · Session 4 | REPLACE: what participants build in lab 2.4 | [`D2_4.html`](labs/D2_4.html) |
| 3.1 | Day 3 · Session 1 | REPLACE: what participants build in lab 3.1 | [`D3_1.html`](labs/D3_1.html) |
| 3.2 | Day 3 · Session 2 | REPLACE: what participants build in lab 3.2 | [`D3_2.html`](labs/D3_2.html) |
| 3.3 | Day 3 · Session 3 | REPLACE: what participants build in lab 3.3 | [`D3_3.html`](labs/D3_3.html) |
| 3.4 | Day 3 · Session 4 | REPLACE: what participants build in lab 3.4 | [`D3_4.html`](labs/D3_4.html) |
| 4.1 | Day 4 · Session 1 | REPLACE: what participants build in lab 4.1 | [`D4_1.html`](labs/D4_1.html) |
| 4.2 | Day 4 · Session 2 | REPLACE: what participants build in lab 4.2 | [`D4_2.html`](labs/D4_2.html) |
| 4.3 | Day 4 · Session 3 | REPLACE: what participants build in lab 4.3 | [`D4_3.html`](labs/D4_3.html) |
| 4.4 | Day 4 · Session 4 | REPLACE: what participants build in lab 4.4 | [`D4_4.html`](labs/D4_4.html) |
<!-- /academy:labs -->

## Capstone

A new marketplace subject area with metrics, semantic model, a dashboard and a querying evaluation, closed by a decision memo and a ten-minute review

**Submission:** REPLACE: what participants submit and how: a public repository link, or a shared folder for a course without code

## Prerequisites

- DEV-DAT-201 Modern Data Engineering
- Uses Git to branch, commit and open a review

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Transformation framework:** SQLMesh, dbt
- **Semantic layer and interchange format:** Cube Core, the transformation framework's semantic layer, Apache Ossie (incubating) definitions
- **Analytical engine:** DuckDB, PostgreSQL
- **Dashboards as code:** Apache Superset with versioned exports, Markdown-and-SQL report generators
- **Language model under test, behind a standard chat API:** a locally served open-weight model, a hosted model on a free tier
- **Continuous integration:** GitHub Actions, GitLab CI
<!-- /academy:tools -->

<!-- academy:sources -->
## Sources

- REPLACE: every source the course cites, with its address, in course.json under "sources"; this list is written from there
<!-- /academy:sources -->

### National references

- NDMO Data Management and Personal Data Protection Standards (Business Intelligence and Analytics domain): REPLACE: the address of the official text
- NDMO Data Classification Policy: REPLACE: the address of the official text
- SDAIA generative AI guidelines: REPLACE: the address of the official text
