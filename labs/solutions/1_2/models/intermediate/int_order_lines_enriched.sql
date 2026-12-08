-- Order lines with their order's attributes, the item's category and the seller's rate.
-- Grain: one row per order line (every join is many-to-one).
select
  l.line_id,
  l.order_id,
  o.buyer_id,
  l.seller_id,
  l.item_id,
  i.category,
  o.order_date,
  o.status,
  o.is_test,
  l.qty,
  l.merch_value,
  l.seller_discount,
  l.voucher_discount,
  s.commission_rate
from {{ ref('stg_order_lines') }} l
join {{ ref('stg_orders') }} o on o.order_id = l.order_id
join {{ ref('stg_items') }} i on i.item_id = l.item_id
join {{ ref('stg_sellers') }} s on s.seller_id = l.seller_id
