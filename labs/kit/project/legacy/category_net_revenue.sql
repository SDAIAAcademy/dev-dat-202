-- The category dashboard's net revenue (category managers' view).
-- Month: local time (UTC+3). Excludes test orders. Lines net of seller discounts.
select strftime(o.placed_at::timestamp + interval 3 hour, '%Y-%m') as month,
       sum(l.qty::int * l.unit_price::decimal(18,2) - l.seller_discount::decimal(18,2)) as net_revenue
from raw_orders o
join raw_order_lines l on l.order_id = o.order_id
where o.is_test = '0'
group by 1
order by 1;
