# Grain register

One line per model in models/marts: what one row is, and the key that is unique at that grain.
Write the grain before the metric; a metric on a model whose grain you cannot state is a guess.

| Model | One row is | Unique key | Time column (local) |
|---|---|---|---|
| fct_order_lines | | | |
| fct_orders | | | |
| fct_refunds | | | |
| fct_order_payments | | | |

## The fan-out

Which join multiplies rows, by how much in March 2026 (rows before and after), and what you changed.

## Days without refunds

What a daily refunds chart shows on a day with no refunds, before and after your change.
