# Can another tool use our definitions?

`dbt parse` writes target/osi_document.json: the semantic models and metrics in an open
interchange format. Read it, then fill in one row per metric: what a tool that reads only
this document would compute, and what it would get wrong.

| Metric | Expression in the document | Would another tool compute the same figure? | What is lost |
|---|---|---|---|
| merchandise_value | | | |
| net_sales | | | |
| orders | | | |
| refunds | | | |
| net_revenue | | | |
| average_order_value | | | |
| net_sales_ytd | | | |
| cash_collected | | | |
| commission | | | |

## What the document does not carry at all

(Think of what you wrote in Day 2: owners, classifications, access rules, rollups.)

## The document's version and the open specification

The document says which version of the format it follows. Compare it with the version of the
open specification the course gives on the lab page, and say what that means for a tool
that reads it.

## Recommendation

Two or three sentences for the finance lead: may another tool read our definitions from
this document today, and on which condition?
