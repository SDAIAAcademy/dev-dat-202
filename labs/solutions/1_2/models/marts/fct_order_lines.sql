-- Grain: one row per order line of a real (non-test) order. Cancelled orders stay, flagged by status.
select
  line_id,
  order_id,
  buyer_id,
  seller_id,
  item_id,
  category,
  order_date,
  status,
  qty,
  merch_value,
  seller_discount,
  voucher_discount,
  cast((merch_value - seller_discount - voucher_discount) * commission_rate as decimal(18, 2)) as commission_amount
from {{ ref('int_order_lines_enriched') }}
where not is_test
