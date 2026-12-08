-- Cash collected in the mart must equal payments of real orders in the raw extract, by local
-- month. This is the test that would have caught the fan-out of Lab 1.4.
with mart as (
  select date_trunc('month', paid_date) as month, sum(amount) as cash
  from {{ ref('fct_payments') }} group by 1
),
source as (
  select date_trunc('month', cast(cast(p.paid_at as timestamp) + interval 3 hour as date)) as month,
         sum(cast(p.amount as decimal(18, 2))) as cash
  from {{ source('raw', 'payments') }} p
  join {{ source('raw', 'orders') }} o on o.order_id = p.order_id
  where o.is_test = '0'
  group by 1
)
select coalesce(m.month, s.month) as month, m.cash as mart, s.cash as source
from mart m full outer join source s on s.month = m.month
where abs(coalesce(m.cash, 0) - coalesce(s.cash, 0)) > 0.01
