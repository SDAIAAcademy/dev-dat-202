-- One row per payment. An order paid in two parts (wallet and card) has two rows.
select
  payment_id,
  order_id,
  method,
  cast(amount as decimal(18, 2))                                as amount,
  cast(paid_at as timestamp)                                    as paid_at_utc,
  cast(cast(paid_at as timestamp) + interval 3 hour as date)    as paid_date
from {{ source('raw', 'payments') }}
