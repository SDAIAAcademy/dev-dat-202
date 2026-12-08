-- One row per refund paid out.
select
  refund_id,
  order_id,
  line_id,
  cast(amount as decimal(18, 2))                                   as amount,
  cast(refunded_at as timestamp)                                   as refunded_at_utc,
  cast(cast(refunded_at as timestamp) + interval 3 hour as date)   as refund_date
from {{ source('raw', 'refunds') }}
