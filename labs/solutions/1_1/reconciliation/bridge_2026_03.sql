-- Lab 1.1 reference: the bridge from the finance figure to the other two, for March 2026.
-- Each step changes ONE rule of the step before it, so each difference has one cause.
-- Run: python tools/sqlrun.py reconciliation/bridge_2026_03.sql

-- Order lines of each order, with the order's flags and both month clocks.
create temp view b_lines as
select o.order_id, o.status, o.is_test = '1' as is_test,
       strftime(o.placed_at::timestamp, '%Y-%m')                   as utc_month,
       strftime(o.placed_at::timestamp + interval 3 hour, '%Y-%m') as local_month,
       l.qty::int * l.unit_price::decimal(18,2)                    as merch,
       l.seller_discount::decimal(18,2)                            as seller_disc,
       l.voucher_discount::decimal(18,2)                           as voucher
from raw_orders o join raw_order_lines l on l.order_id = o.order_id;

create temp view b_refunds_utc as
select sum(r.amount::decimal(18,2)) as amount
from raw_refunds r join raw_orders o on o.order_id = r.order_id
where o.is_test = '0' and strftime(r.refunded_at::timestamp, '%Y-%m') = '2026-03';

select 'F0 finance dashboard as it runs' as step,
       (select sum(merch - seller_disc - voucher) from b_lines
         where not is_test and status <> 'cancelled' and utc_month = '2026-03')
       - (select amount from b_refunds_utc) as figure
union all
select 'C1 stop deducting refunds',
       (select sum(merch - seller_disc - voucher) from b_lines
         where not is_test and status <> 'cancelled' and utc_month = '2026-03')
union all
select 'C2 keep cancelled orders',
       (select sum(merch - seller_disc - voucher) from b_lines
         where not is_test and utc_month = '2026-03')
union all
select 'C3 stop deducting vouchers',
       (select sum(merch - seller_disc) from b_lines
         where not is_test and utc_month = '2026-03')
union all
select 'C4 month by local time = category dashboard',
       (select sum(merch - seller_disc) from b_lines
         where not is_test and local_month = '2026-03')
union all
select 'O2 payments collected for the same orders (adds VAT and shipping)',
       (select sum(p.amount::decimal(18,2)) from raw_payments p join raw_orders o on o.order_id = p.order_id
         where o.is_test = '0' and o.status <> 'cancelled'
           and strftime(o.placed_at::timestamp, '%Y-%m') = '2026-03')
union all
select 'O3 keep test orders',
       (select sum(p.amount::decimal(18,2)) from raw_payments p join raw_orders o on o.order_id = p.order_id
         where o.status <> 'cancelled' and strftime(o.placed_at::timestamp, '%Y-%m') = '2026-03')
union all
select 'O4 month by payment date',
       (select sum(p.amount::decimal(18,2)) from raw_payments p
         where strftime(p.paid_at::timestamp, '%Y-%m') = '2026-03')
union all
select 'O5 join payments to order lines = operations dashboard',
       (select sum(p.amount::decimal(18,2)) from raw_payments p join raw_order_lines l on l.order_id = p.order_id
         where strftime(p.paid_at::timestamp, '%Y-%m') = '2026-03');
