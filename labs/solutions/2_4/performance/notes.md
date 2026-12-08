# Query cost notes

Measure before you change anything. Times depend on the machine (other people share it):
read them as orders of magnitude and compare runs made one after the other. Your figures
differ from these; the rows read do not depend on the machine, only on the seed.

| Query | Source | Rows in the tables read | Time (machine-dependent) |
|---|---|---|---|
| net_sales by month and category, --no-cache --no-preagg | metricflow | every line of the fact table (and the orders table for the status filter) | the slowest of the three |
| the same, second run with the cache | cache | 0 | close to zero |
| the same, from your rollup, --no-cache | pre-aggregation daily_category_zone | the rollup only: days x categories x zones | between the two |
| net_revenue by month and category, --no-cache | metricflow | detail tables: net_revenue is derived, not a sum in the rollup | as slow as the first |
| average_order_value by month, --no-cache | metricflow | detail tables: a ratio over a distinct count cannot be added up from daily rows | as slow as the first |

(The lab page asks you to write your own figures here; `python tools/sl.py query ... --cost`
prints them.)

## Which queries the rollup cannot answer, and why

- Derived and ratio metrics (net_revenue, average_order_value, refund_rate): the helper only
  routes sums. net_revenue could be computed from two sums in the rollup; this helper does
  not do it, and says so by going to the detail tables.
- orders: a distinct count. Daily distinct counts cannot be added into a monthly one, because
  the same order could fall in two rows.
- Any dimension not in the rollup (channel, seller tier, buyer segment), and any time grain
  finer than a day.
- Any role whose row filter names a dimension not in the rollup.

## When a cached or rolled-up figure goes stale, and what clears it

- The cache is keyed by the request, the role, the semantic manifest, access.yml, preaggs.yml
  and the warehouse file's size and time: a new dbt build or a changed definition gives new
  keys, so old entries are never served. They stay on disk until .sl_cache/ is deleted.
- The rollup is a table built at one moment. After a dbt build it still holds the old
  figures until `python tools/sl.py preagg build` runs, which is why CI rebuilds it before
  the tests, and why the test compares the rollup with the detail tables.

## Segregation of duties

The engineer who adds a pre-aggregation does not sign off its figures: the comparison with the unaggregated query runs in CI, and a reviewer reads it before the merge.
