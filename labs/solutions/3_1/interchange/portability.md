# Can another tool use our definitions?

`dbt parse` writes target/osi_document.json: the semantic models and metrics in an open
interchange format. Read it, then fill in one row per metric: what a tool that reads only
this document would compute, and what it would get wrong.

| Metric | Expression in the document | Would another tool compute the same figure? | What is lost |
|---|---|---|---|
| merchandise_value | `SUM(fct_order_lines.merch_value)` | yes | nothing: a plain sum on one dataset |
| net_sales | `SUM(CASE WHEN order__status != 'cancelled' THEN ... END)` | only if the tool knows MetricFlow's names | `order__status` is not a column: a tool must work out that it means fct_orders.status through the entity relationship; the time dimension (order_date) is not stated in the metric |
| orders | `COUNT(DISTINCT CASE WHEN order__status != 'cancelled' THEN fct_orders.order_id END)` | yes, once order__status is resolved | the same naming problem, on its own dataset this time |
| refunds | `SUM(fct_refunds.amount)` | yes | the date it is counted by (refund_date) is not in the metric |
| net_revenue | `SUM(net sales case) - SUM(fct_refunds.amount)` | no | each part's own date: written as one expression, a tool computes both sums over the same joined rows and dates refunds by the order (interchange/net_revenue_naive.sql shows a different March figure) |
| average_order_value | net sales expression divided by the orders expression | only if both parts are computed separately first | that numerator and denominator come from two datasets at different grains |
| net_sales_ytd | the same expression as net_sales | no | the cumulative window: dbt warns at parse that the window and grain cannot be represented; a tool would show monthly net sales under a year-to-date name |
| cash_collected | `SUM(fct_payments.amount)` | yes | nothing in the expression; the reason it sits on its own dataset (the fan-out) is not stated anywhere |
| commission | `SUM(CASE WHEN order__status != 'cancelled' THEN fct_order_lines.commission_amount END)` | yes, and that is the problem | its classification: restricted seller terms are exported like any other metric |

## What the document does not carry at all

- Classifications and personal flags: dim_buyers is exported with email, district and
  birth_year as ordinary dimensions. A tool that reads the document has no way to know they
  are personal.
- Owners (config.meta) and the decision notes.
- The access rules (access.yml) and the row filter of the books category manager: they live in
  the course helper, not in dbt, so no export of dbt carries them.
- The rollups (preaggs.yml) and the cache: performance, not meaning, so their absence is safe.
- Relationships carry the join columns but not their cardinality, so a tool cannot tell a
  many-to-one join from a fan-out.

## The document's version and the open specification

The document dbt-core 1.12.8 writes says `"version": "0.1.1"` and wraps the datasets in a
`semantic_model` list. The open specification, now incubating at the Apache Software
Foundation as Apache Ossie (the renamed Open Semantic Interchange), is at 0.3.0.dev0 on the
lab page's date and has a flat shape: version, name, datasets, relationships, metrics at the
top level. So the export is an early version of the format, not a document that conforms to
the current draft: a tool written for the draft would have to translate it first.

## Recommendation

Not yet as the source of truth. Another tool may read the simple metrics from this
document today (merchandise_value, refunds, cash_collected), but net revenue, the ratios
and year to date must be read through the semantic layer's interface, which computes them
correctly. Before any export leaves the analytics team, the personal and restricted fields
must be removed from it, because the document does not carry their classification.

## Segregation of duties

The engineer who exports the document does not certify it: a second person recomputes one metric from the export, as here, before anyone relies on it elsewhere.
