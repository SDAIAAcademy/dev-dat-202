-- The operations dashboard's net revenue: money collected, by the month it was paid (UTC).
-- Joined to order lines so the page can also show lines per order.
select strftime(p.paid_at::timestamp, '%Y-%m') as month,
       sum(p.amount::decimal(18,2)) as net_revenue
from raw_payments p
join raw_order_lines l on l.order_id = p.order_id
group by 1
order by 1;
