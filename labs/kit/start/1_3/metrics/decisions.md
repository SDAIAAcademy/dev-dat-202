# Metric decisions

One note per metric: the choice made at each place the three old definitions disagreed, who
decided, and why. A metric without a note is not ready for review.

Template (copy it for each metric):

## <metric name>
- Type: simple / ratio / derived / cumulative
- Counts: which rows, which amount
- Excludes: (test orders? cancelled orders? which discounts?)
- Date: which date, in which time zone
- Decided by: (a role, for example the finance lead)
- Why: one or two sentences
- Reconciled to: the source total it must match, and the test that checks it

## merchandise_value
- Type: simple
- Counts: every line of a real order, cancelled orders included: quantity times unit price
- Excludes: test orders; no discount is deducted
- Date: the order's local date (UTC + 3 hours)
- Decided by: the operations lead
- Why: operations plans picking and packing on everything ordered, cancellations included
- Reconciled to: the sum of quantity times unit price over real order lines (Lab 2.1)
