# Grain register

One line per model in models/marts: what one row is, and the key that is unique at that grain.
Write the grain before the metric; a metric on a model whose grain you cannot state is a guess.

| Model | One row is | Unique key | Time column (local) |
|---|---|---|---|
| fct_order_lines | an order line of a real order (cancelled orders kept, flagged) | line_id | order_date |
| fct_orders | a real order | order_id | order_date |
| fct_refunds | a refund on a real order | refund_id | refund_date |
| fct_payments | a payment of a real order (two rows when an order is paid in two parts) | payment_id | paid_date |

## The fan-out

fct_order_payments joined payments to order lines on order_id. An order with three lines
repeated each of its payments three times, so cash_collected summed every payment once per
line. The test `unique` on payment_id would have failed on that model: it had no test.
Run `python tools/sqlrun.py -c "..."` with a count of rows and of distinct payment_id for
March to see the size of the multiplication on your data (Step 2 of the lab page).

The fix: fct_payments at payment grain, with no join to lines, and a unique test on
payment_id. Categories are not a property of a payment; the payments page shows cash by
method and by order zone instead. Cash by category is a question for net_sales, which sits
at line grain.

Test orders are removed in fct_payments too, so cash_collected counts real orders only.

## Days without refunds

Before: `refunds` grouped by metric_time__day returns no row for a day without refunds, so
a daily chart draws a line straight across the gap and an average per day is computed over
fewer days than the month has.

With `join_to_timespine: true` on a simple metric (refunds_on_calendar), every day of the
spine has a row, but the value on an empty day is empty, not 0. The key `fill_nulls_with: 0`
is accepted in the YAML by dbt-core 1.12.8 and then dropped: target/semantic_manifest.json
shows `"fill_nulls_with": null`. Read the compiled artifact, not only the YAML you wrote.

After: `refunds_per_day` is a derived metric, `coalesce(refunds_on_calendar, 0)`, so every
day of the month has a row and an empty day shows 0. The spine runs over 2025 and 2026:
always filter the dates, or the metric returns a row for every day of the spine.

## Segregation of duties

The engineer who changes a mart's grain updates this register in the same pull request; a second engineer reviews both, and the owners of the metrics on that mart are told before it merges.
