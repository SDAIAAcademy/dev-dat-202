# Query cost notes

Measure before you change anything. Times depend on the machine (other people share it):
read them as orders of magnitude and compare runs made one after the other.

| Query | Source | Rows in the tables read | Time (machine-dependent) |
|---|---|---|---|
| net_sales by month and category, --no-cache --no-preagg | | | |
| the same, second run with the cache | | | |
| the same, from your rollup, --no-cache | | | |
| net_revenue by month and category, --no-cache | | | |
| average_order_value by month, --no-cache | | | |

## Which queries the rollup cannot answer, and why

## When a cached or rolled-up figure goes stale, and what clears it
