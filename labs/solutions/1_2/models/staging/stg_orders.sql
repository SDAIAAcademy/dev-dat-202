-- One row per order. Types fixed once; local date is UTC + 3 hours.
select
  order_id,
  buyer_id,
  cast(placed_at as timestamp)                              as placed_at_utc,
  cast(cast(placed_at as timestamp) + interval 3 hour as date) as order_date,
  zone,
  channel,
  status,
  is_test = '1'                                             as is_test,
  cast(shipping_fee as decimal(18, 2))                      as shipping_fee
from {{ source('raw', 'orders') }}
