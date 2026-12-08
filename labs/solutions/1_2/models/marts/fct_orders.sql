-- Grain: one row per real (non-test) order.
select
  order_id,
  buyer_id,
  order_date,
  zone,
  channel,
  status,
  shipping_fee
from {{ ref('stg_orders') }}
where not is_test
