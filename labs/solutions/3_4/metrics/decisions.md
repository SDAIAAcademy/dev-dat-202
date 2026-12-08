# Metric decisions

One note per metric: the choice made at each place the three old definitions disagreed, who
decided, and why. A metric without a note is not ready for review.

## merchandise_value
- Type: simple
- Counts: every line of a real order, cancelled orders included: quantity times unit price
- Excludes: test orders; no discount is deducted
- Date: the order's local date (UTC + 3 hours)
- Decided by: the operations lead
- Why: operations plans picking and packing on everything ordered, cancellations included
- Reconciled to: the sum of quantity times unit price over real order lines (Lab 2.1)

## net_sales
- Type: simple, with a filter on order status
- Counts: lines of real orders that were not cancelled: merchandise value less the seller's discount (since CR-07, the marketplace voucher is no longer deducted)
- Excludes: test orders (removed in the mart), cancelled orders (the metric's filter), VAT and shipping
- Date: the order's local date. The old finance query used the UTC month and the category page the local month; the business closes its books in local time, so local time wins
- Decided by: the finance lead
- Why: until CR-07 the voucher was treated as a price reduction. CR-07 (finance lead, effective from the July close and applied to every month shown): marketplace-funded vouchers are a marketing expense, so they no longer reduce net sales. Seller-funded discounts still do.
- Changed by: pull request CR-07, reviewed by a second analytics engineer; every changed dashboard figure is listed in pr/CR-07.md
- Reconciled to: the same sum computed from the raw extracts (Lab 2.1)

## orders
- Type: simple, count of distinct order ids
- Counts: real orders that were not cancelled
- Excludes: test and cancelled orders
- Date: the order's local date
- Decided by: the operations lead
- Why: the denominator of average order value must count the same orders the numerator sums

## refunds
- Type: simple
- Counts: refunds paid out on real orders
- Excludes: refunds on test orders
- Date: the refund's local date, not the order's. Finance closes a refund in the month it is paid; the old operations query ignored refunds altogether
- Decided by: the finance lead
- Why: a refund of a March order paid in April belongs to April's books

## net_revenue
- Type: derived: net_sales - refunds
- Counts: each input keeps its own date, so a month's net revenue is that month's net sales less that month's refunds
- Decided by: the finance lead
- Why: this is the figure the three old pages disagreed on; it is now defined once
- Reconciled to: net sales and refunds, each reconciled to source (Lab 2.1)

## average_order_value
- Type: ratio: net_sales / orders
- Why a ratio metric and not an average of a column: the ratio is computed after both parts are summed for the period and the dimensions asked, so it stays right when grouped by category or zone

## refund_rate
- Type: ratio: refunds / net_sales
- Caution in the description: a refund and its sale can sit in different months, so a single month can move sharply; read it over a quarter

## net_sales_ytd
- Type: cumulative, grain to date: year
- At month grain it reports the last day of each month (period_agg: last); the default would report the first day, which is the year-to-date figure of the month before plus one day
- Decided by: the finance lead

## Segregation of duties

CR-07 was requested by the finance lead, written by the analytics engineer and merged by a reviewer who did not write it.
