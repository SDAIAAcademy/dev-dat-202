-- The finance dashboard's net revenue, as it has run for two years.
-- Month: the order's month in UTC. Excludes test and cancelled orders.
-- Lines net of seller discounts and vouchers, then refunds deducted in the month they were paid out.
with sales as (
  select strftime(o.placed_at::timestamp, '%Y-%m') as month,
         sum(l.qty::int * l.unit_price::decimal(18,2) - l.seller_discount::decimal(18,2) - l.voucher_discount::decimal(18,2)) as amount
  from raw_orders o
  join raw_order_lines l on l.order_id = o.order_id
  where o.is_test = '0' and o.status <> 'cancelled'
  group by 1
),
refunds as (
  select strftime(r.refunded_at::timestamp, '%Y-%m') as month,
         sum(r.amount::decimal(18,2)) as amount
  from raw_refunds r
  join raw_orders o on o.order_id = r.order_id
  where o.is_test = '0'
  group by 1
)
select s.month, s.amount - coalesce(r.amount, 0) as net_revenue
from sales s left join refunds r using (month)
order by s.month;
