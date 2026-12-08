-- Net sales for March 2026, written ONLY from what target/osi_document.json says.
-- The expression is SUM(CASE WHEN order__status != 'cancelled' THEN merch_value - seller_discount - voucher_discount END).
-- order__status is not a column of fct_order_lines: it is MetricFlow's name for the status
-- dimension of the dataset whose primary key is the entity "order" (fct_orders). The
-- relationship fct_order_lines__fct_orders__order says how to join them (order_id = order_id).
-- The metric's time dimension is not in the document's metric either: order_date is the only
-- time field of fct_order_lines, so a tool has to guess it.
select date_trunc('month', l.order_date) as month,
       sum(case when o.status != 'cancelled' then l.merch_value - l.seller_discount - l.voucher_discount end) as net_sales
from main.fct_order_lines l
join main.fct_orders o on o.order_id = l.order_id
where date_trunc('month', l.order_date) = date '2026-03-01'
group by 1
