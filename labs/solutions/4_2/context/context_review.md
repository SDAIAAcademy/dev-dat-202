# What the model is shown

## Shown in the semantic context

- The rules of the answer: one request as JSON, metric and dimension names only, the two
  filter forms, the time grains.
- Every metric with its type and description, except those labelled restricted or personal,
  or built from one that is (commission is left out).
- The dimensions labelled public only: category, zone, channel, status, payment method,
  seller tier and home zone, buyer segment and home zone.
- The glossary (business words and the metric they mean, with the note on vouchers since
  CR-07) and five worked examples.

The raw context, for comparison, shows every table and column name of the raw extracts as
text columns, minus the columns the semantic model classifies restricted or personal and
the source columns of restricted metrics.

## Withheld, and the rule that withholds it

- Buyer e-mail, district and birth year (restricted, personal), buyer and seller identifiers,
  the commission metric and the commission rate column (restricted seller terms).
- The harness reads the labels from the semantic model (config.meta classification and
  personal) and from each restricted metric's source_columns, so a newly classified field
  disappears from the context without a change to the harness.
- The national text: SDAIA's Generative Artificial Intelligence Guidelines for Government
  (version 1, May 2025, as published on SDAIA's website when this course was written),
  section 3.5 Privacy and Security, item 1: employees of government entities must not enter
  data classified restricted or higher; and under using generative AI to analyse data, best
  practice 1: restrict the analysis to data classified as public or open data. The levels
  themselves come from the Data Classification Policy (version 1, May 2020).
- The case organisation is not a government entity. Applying that limit to its own fields,
  sending only names and descriptions of public fields and never a row, is the case
  organisation's own rule, modelled on that guidance.

## What leaves the computer, and what never does

Leaves: the context above (names, descriptions, glossary, examples) and the question.
Never leaves: any row of data, any figure, any result. The model's SQL or request runs on
this computer, through the semantic layer as the role, and its result is compared with the
reference here.

## The leakage check

`python tools/nlq_eval.py leakage` found one example whose question and request repeat test
question Q01 (net revenue in March 2026). An example that repeats a test question gives the
model the answer and inflates the measured accuracy. It was replaced by two examples on
other months and metrics, none of them a test question; the check now reports 0 repeats.

## Terms you added to the glossary, and why

- cash collected (what buyers paid, takings including VAT): without it, a question about
  takings maps to net sales, which excludes VAT and shipping.
- average order value (takings per order, basket size): without it, a question about basket
  size has no metric it obviously names.

## Segregation of duties

What the model may be shown is decided by the data owner with the data protection officer, not by the engineer who builds the context; a change to the glossary or examples is reviewed by someone who did not write it.
