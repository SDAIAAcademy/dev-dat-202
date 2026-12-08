<!-- academy:title -->
# Analytics Engineering and Semantic Layers

هندسة التحليلات والطبقات الدلالية

AI Engineering Track · SDAIA Academy · DEV-DAT-202 · Level 200

Define each metric once as tested code, serve it through a semantic model with access rules, ship dashboards through review, and measure natural-language querying before anyone relies on it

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
| Day 1 | One definition of net revenue | Three dashboards, three numbers; Layered models reviewed through continuous integration; Simple, ratio, cumulative and derived metrics; Grain, time spines and fan-out traps | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Tested metrics and the semantic model | Reconciliation tests, documentation and ownership; Entities, joins and dimensions; Access rules and classification-aware fields; Pre-aggregation, caching and query cost | [`slides/day2.html`](slides/day2.html) |
| Day 3 | The semantic layer as the contract | Open interchange specifications and portability; Version-controlled definitions; Certified versus exploratory content; One metric edit through a pull request | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Natural-language querying, measured | Text-to-SQL failure modes; Context from semantic layer, glossary and examples; Execution accuracy and safeguards; Deciding what to route | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone: a new subject area, its evaluation and its memo |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**The online marketplace.** A private online marketplace where independent sellers list books,
stationery, toys and hobby supplies, and three dashboards (finance, the books category team,
operations) report three different net-revenue figures for the same month. The case has no
proper name: people are roles (the finance lead, the operations lead), sellers, buyers, items and
places are codes (SEL-017, BUY-00042, ITM-0311, zones Z1 to Z5), and all data is synthetic,
written by `labs/kit/project/tools/gen_data.py` from a seed (January to June 2026, about 7 MB),
with six planted problems the labs find (`labs/solutions/answer_key.md`). The capstone's
extracts are separate data files (`labs/capstone/`). The decks teach on a parallel example, the same marketplace's buyer support
desk, whose figures come from `labs/_tools/slide_examples.py`, so no slide shows a lab's answer.

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Reconcile three definitions of net revenue (AI-off) | [`D1_1_reconcile.html`](labs/D1_1_reconcile.html) |
| 1.2 | Day 1 · Session 2 | Metrics as code with reconciliation tests (part 1 of 4) | [`D1_2_layers.html`](labs/D1_2_layers.html) |
| 1.3 | Day 1 · Session 3 | Metrics as code with reconciliation tests (part 2 of 4) | [`D1_3_metric_types.html`](labs/D1_3_metric_types.html) |
| 1.4 | Day 1 · Session 4 | Metrics as code with reconciliation tests (part 3 of 4) | [`D1_4_grain.html`](labs/D1_4_grain.html) |
| 2.1 | Day 2 · Session 1 | Metrics as code with reconciliation tests (part 4 of 4) | [`D2_1_reconcile_tests.html`](labs/D2_1_reconcile_tests.html) |
| 2.2 | Day 2 · Session 2 | Semantic model with role-based access (part 1 of 3) | [`D2_2_entities.html`](labs/D2_2_entities.html) |
| 2.3 | Day 2 · Session 3 | Semantic model with role-based access (part 2 of 3) | [`D2_3_access.html`](labs/D2_3_access.html) |
| 2.4 | Day 2 · Session 4 | Semantic model with role-based access (part 3 of 3) | [`D2_4_preagg.html`](labs/D2_4_preagg.html) |
| 3.1 | Day 3 · Session 1 | Addition: the semantic model in an open interchange document | [`D3_1_interchange.html`](labs/D3_1_interchange.html) |
| 3.2 | Day 3 · Session 2 | Dashboards as code through a pull request (part 1 of 3) | [`D3_2_dashboards.html`](labs/D3_2_dashboards.html) |
| 3.3 | Day 3 · Session 3 | Dashboards as code through a pull request (part 2 of 3) | [`D3_3_certified.html`](labs/D3_3_certified.html) |
| 3.4 | Day 3 · Session 4 | Dashboards as code through a pull request (part 3 of 3) | [`D3_4_pull_request.html`](labs/D3_4_pull_request.html) |
| 4.1 | Day 4 · Session 1 | Natural-language querying with and without the semantic layer (part 1 of 3) | [`D4_1_raw_schema.html`](labs/D4_1_raw_schema.html) |
| 4.2 | Day 4 · Session 2 | Natural-language querying with and without the semantic layer (part 2 of 3) | [`D4_2_context.html`](labs/D4_2_context.html) |
| 4.3 | Day 4 · Session 3 | Natural-language querying with and without the semantic layer (part 3 of 3) | [`D4_3_accuracy.html`](labs/D4_3_accuracy.html) |
| 4.4 | Day 4 · Session 4 | Addition: the routing decision memo and the capstone subject area | [`D4_4_routing.html`](labs/D4_4_routing.html) |
<!-- /academy:labs -->

## Capstone

A new marketplace subject area with metrics, semantic model, a dashboard and a querying evaluation, closed by a decision memo and a ten-minute review

Each participant extends the analytics repository, as they left it after Lab 4.4, with one new
subject area of the marketplace: seller payouts and commissions, delivery performance, or
returns. **How participants get the data:** the extracts of the three areas (`shipments`,
`returns`, `payouts`) are committed in `labs/capstone/` for the cohort, as data only, with the
capstone brief (`labs/capstone/BRIEF.md`: each area's owner, the rules the owner states, the
columns). They belong to the lab data of one seed, and `python labs/kit/lab.py capstone` puts
them and that seed's lab data into the participant's Lab 4.4 folder, so the capstone runs from
this repository alone, offline. The program that wrote them is not in this repository: the
Academy keeps it, and replaces the files for a new cohort. Finding what is wrong in the
extracts is part of the capstone.

**Submission:** Individual. A public GitHub repository link: the analytics repository extended with one new subject area (seller payouts and commissions, delivery performance, or returns), with its metrics and decision notes, reconciliation tests, semantic models, classifications and role rules, one certified dashboard merged through a reviewed pull request, a natural-language querying evaluation of at least 20 questions on the area with its report, the CI logs, and a decision memo. On the capstone day: a ten-minute review, five minutes defending the memo and five minutes in which the participant changes a metric the assessor names and traces its effect to the dashboard.

| Rubric criterion (capstone repository and decision memo) | Weight |
|---|---|
| Metrics as code: the area's metrics are defined once with a decision note each, reconcile to the source extracts in tests, and the planted data problems of the area are found and handled | 25 |
| Semantic model and access: entities, joins and dimensions serve every metric; fields are classified; each role gets its reference figures and its refusals, and an unreachable row filter fails closed | 20 |
| Dashboard through review: one certified dashboard reads only from the semantic layer and reached main through a reviewed pull request with CI passing | 15 |
| Querying evaluation: execution accuracy by question type with intervals and error categories, examples that do not leak test questions, and access probes run through the semantic layer | 20 |
| Decision memo and review: a routing decision per question type against a stated tolerance, with safeguards and segregation of duties, defended live; the named metric change is made and traced correctly | 20 |

The ten-minute review is part of the last criterion and is not scored anywhere else.

## Assessment

Supervised AI-off check: write and debug metric SQL with fan-out traps (20%); Graded labs (30%); Capstone repository and decision memo on a five-criterion rubric (50%). Passing: 70% overall and at least 60% on both the check and the capstone. Authenticity: Continuous-integration and evaluation logs; a live review in which the participant changes a metric the assessor names and traces its effect. Certificate: completion with assessed work.

| Component | Weight |
|---|---|
| Supervised AI-off check: write and debug metric SQL with fan-out traps | 20% |
| Graded labs | 30% |
| Capstone repository and decision memo on a five-criterion rubric | 50% |

- **AI use:** AI-off for the supervised check and the reconciliation lab. AI-tutor in the other labs; the model in the querying lab is the system under test. AI-full in the capstone, defended live.
- **Graded labs:** the five lab lines of the catalog entry, 6% each. A line is marked on the
  participant's own lab folders, started with the seed the trainer gives on the day
  (`DD202_SEED`): the kit's checks for each of its labs, and the line's written work (the bridge
  note; the decision notes; the four architecture descriptions and the role tests; the pull
  request of CR-07; the review of wrong answers and the accuracy report). The two labs marked
  "Addition" (3.1 and 4.4) are practice and are not scored.
- **The lab grade is not copy-proof, and the course says so.** The reference solutions are
  public and are written so they pass on any seed: a participant who copies them passes the
  checks. Lab 1.1's figures are the participant's own seed's, but its SQL can still be copied.
  Authorship is tested where copying does not help: the supervised check, and the live review,
  where the participant changes a metric in their own repository and explains it.
- **Not written yet:** the supervised check's paper and its key. The capstone deck marks its
  60-minute slot. Its subject must not be one of the three capstone areas.

## Public and private material

Decided before the first commit:

- **Public, in this repository:** every lab's reference solution (`labs/solutions/`), the runner
  that runs all of them (`labs/solutions/run.py`), the table of planted problems of the labs
  (`labs/solutions/answer_key.md`) and the practice questions (`assessments/bank.json`, written
  by `labs/_tools/make_bank.py`; edit the script, not the JSON). The labs are practice with
  automatic feedback, so their answers are public; no practice question repeats a lab's answer,
  and no check prints an expected figure.
- **Private, kept by the Academy outside this repository:** the change cards of the live review,
  the rubric marking notes, the capstone areas' planted problems and reference figures, and,
  once written, the supervised check's paper and key. Publishing them would answer graded items.
- The labs' data generator is public and writes the labs' extracts only. The capstone's
  extracts are public as data (`labs/capstone/`), without the program that wrote them, which
  the Academy keeps with the capstone's reference figures. Extracts written by earlier versions
  of the course are retired; only the files in `labs/capstone/` are the capstone's data.

## Responsible use

Participants mark classified and personal fields in the semantic model, enforce row-level access by role, test that natural-language queries cannot bypass it, and report wrong-answer rates plainly to those who would rely on them. National references: NDMO Data Management and Personal Data Protection Standards (Business Intelligence and Analytics domain); NDMO Data Classification Policy; SDAIA generative AI guidelines.

What the course itself does:

- **What a model is shown.** SDAIA's Generative Artificial Intelligence Guidelines for Government
  (version 1, May 2025, as published on SDAIA's website when this course was written), section
  3.5 Privacy and Security, item 1, asks government employees to refrain from entering data
  classified restricted or higher into generative AI tools; for analysing data with generative
  AI, its first best practice limits the analysis to public or open data. The marketplace is a
  private company in the case, so applying that limit to its own fields is the case
  organisation's own rule: the harness sends only names and descriptions of fields the semantic
  model labels public, never a row or a result (`tools/nlq_eval.py`, `withheld_columns`).
- **Labels.** The marketplace's labels (public, restricted, and a personal flag) are its own
  register. The national Data Classification Policy (NDMO, version 1, 2020) sets four levels for
  government data: Top Secret, Secret, Restricted and Public. Check on SDAIA's website which
  version of each text is in force before quoting it at work.
- **No key ships with the course.** `.env.example` holds empty variables; `.env` is ignored by
  git. No lab needs a key: without one, the natural-language labs use a scripted stand-in.
- **Synthetic data only.** No real organisation, person, product or place; identifiers are
  letter-prefixed codes; e-mail addresses are under `example.invalid`.

## How the course is organised

Four teaching days of four one-hour sessions (25 or 30 minutes of ideas, then a lab of 35 or 30
minutes), then a capstone day. Minutes, for a cohort of 12:

- **Instruction 420:** 105 a day, the slides' minute marks.
- **Labs 540:** twelve of 35 minutes and four of 30.
- **Guided self-study 360:** pre-work 120; after Days 1, 2 and 3, 30 each; the capstone
  repository 90; the tracked follow-up task 60.
- **Assessment 120:** the supervised check 60; the live metric change, 5 minutes for each of 12
  participants.
- **Capstone 360:** opening 15, final preparation 150, memo defence 5 minutes and changeover 1
  minute for each of 12 participants (72), peer review 50, trainer review 48, follow-up brief 25.

Total 1,800 minutes, the entry's 30 hours.

**Pre-work (120 minutes, guided):** install uv and git; clone this repository; run `uv sync` in
`labs/` and `python labs/kit/lab.py list`; start Lab 1.1 once to check that the kit works on your
computer; read the dbt documentation's metrics overview (in the sources).

## How the labs work

The labs are pages in `labs/`. Each one starts from its own folder, written by the course's kit,
so no lab needs the result of another (`labs/README.md` has the details):

    python labs/kit/lab.py start 2.1      # writes ../dd202-labs/2.1, a git repository
    python labs/kit/lab.py check 2.1      # is the evidence of the lab there?

The catalog entry's five lab lines are carried by the labs below, each marked "part n of m" with
the entry's wording; the two labs that are not under an entry line are titled "Addition".

| Entry lab line | Labs |
|---|---|
| Reconcile three definitions of net revenue (AI-off) | 1.1 |
| Metrics as code with reconciliation tests | 1.2, 1.3, 1.4, 2.1 |
| Semantic model with role-based access | 2.2, 2.3, 2.4 |
| Dashboards as code through a pull request | 3.2, 3.3, 3.4 |
| Natural-language querying with and without the semantic layer | 4.1, 4.2, 4.3 |
| Additions | 3.1, 4.4 |

**What was run, and what was not.** Every lab's reference work was run end to end by
`labs/solutions/run.py`, in full (no quick mode), on Windows with seed 202, and every check
passed; times in the lab pages and logs are machine-dependent. The natural-language labs (4.1,
4.2 and 4.3, and 4.4, which reads their results) were never run against a language model: no
model key was available, so they ran with the scripted stand-in, whose error rates the course
set and which measures nothing about any model. The endpoint path of `tools/nlq_eval.py` (the `.env` file, the key header, the reply cache, the
report's model line and the probes) was exercised only against a fake local server that
returns canned replies; no figure from it is reported.

**Versions.** dbt-core 1.12.8, dbt-duckdb 1.11.1, MetricFlow 0.214.0 through dbt-metricflow
0.16.0, DuckDB, pinned in `labs/uv.lock`. Two findings depend on those versions and are taught as
such: dbt-core 1.12.8 leaves a simple metric's `fill_nulls_with` out of the semantic manifest
(Lab 1.4), and its interchange export is an early version of the open format (Lab 3.1). Recheck
both on each upgrade.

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
<!-- /academy:sources -->
