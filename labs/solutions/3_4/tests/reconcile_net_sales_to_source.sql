-- Net sales in the mart must equal net sales computed straight from the raw extracts, month by
-- month (local time). Returns the months that differ by more than one cent; no rows = pass.
-- CR-07: marketplace vouchers are a marketing cost and no longer reduce net sales.
with mart as (
  select date_trunc('month', order_date) as month,
         sum(merch_value - seller_discount) as net_sales
  from {{ ref('fct_order_lines') }}
  where status <> 'cancelled'
  group by 1
),
source as (
  select date_trunc('month', cast(cast(o.placed_at as timestamp) + interval 3 hour as date)) as month,
         sum(cast(l.qty as integer) * cast(l.unit_price as decimal(18, 2))
             - cast(l.seller_discount as decimal(18, 2))) as net_sales
  from {{ source('raw', 'order_lines') }} l
  join {{ source('raw', 'orders') }} o on o.order_id = l.order_id
  where o.is_test = '0' and o.status <> 'cancelled'
  group by 1
)
select coalesce(m.month, s.month) as month, m.net_sales as mart, s.net_sales as source
from mart m full outer join source s on s.month = m.month
where abs(coalesce(m.net_sales, 0) - coalesce(s.net_sales, 0)) > 0.01
