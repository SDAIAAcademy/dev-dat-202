-- Refunds in the mart must equal refunds of real orders in the raw extract, by local month.
with mart as (
  select date_trunc('month', refund_date) as month, sum(amount) as refunds
  from {{ ref('fct_refunds') }} group by 1
),
source as (
  select date_trunc('month', cast(cast(r.refunded_at as timestamp) + interval 3 hour as date)) as month,
         sum(cast(r.amount as decimal(18, 2))) as refunds
  from {{ source('raw', 'refunds') }} r
  join {{ source('raw', 'orders') }} o on o.order_id = r.order_id
  where o.is_test = '0'
  group by 1
)
select coalesce(m.month, s.month) as month, m.refunds as mart, s.refunds as source
from mart m full outer join source s on s.month = m.month
where abs(coalesce(m.refunds, 0) - coalesce(s.refunds, 0)) > 0.01
