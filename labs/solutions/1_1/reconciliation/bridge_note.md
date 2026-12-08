# Why the three figures for March 2026 differ

The finance figure (F0) is net sales of real, not-cancelled orders in the UTC month, less
refunds paid in that UTC month.

The category dashboard (C4) differs by four rules. Two large steps: it does not deduct
refunds (C1) and it keeps cancelled orders (C2). A smaller one: it does not deduct
marketplace vouchers (C3). And
it counts the month in local time (C4, a small step that can go either way: orders
placed late on the last evening of a month in UTC fall in the next local month, and the
reverse at the start).

The operations dashboard (O5) is not a sales figure at all. It sums payments, which include
VAT and shipping (O2, a large step), keeps test orders (O3), dates by payment, and then joins
payments to order lines so that every payment is counted once per line of its order (O5).
That last step is by far the largest and makes the figure several times too high.

## Choices of definition
- Whether refunds reduce the month's figure, and by which date (finance lead).
- Whether marketplace vouchers reduce sales or are a marketing cost (finance lead).
- Which clock closes the month: the business works in local time (finance lead).
- Whether the figure is sales (lines) or cash (payments): two different metrics, both legitimate, with different names.

## Errors
- Keeping cancelled orders in a sales figure.
- Keeping test orders.
- Joining payments to order lines and summing the payment amount: a fan-out.

## Segregation of duties

The analyst who built the bridge does not choose the definitions: the finance lead decides the choices above, and a second analyst re-runs the bridge before the note goes to her.
