-- What a tool would compute for net revenue if it took the document's expression literally:
-- SUM(net sales case) - SUM(fct_refunds.amount), in ONE query over the joined datasets.
-- Both sums run over the same joined rows, so a line with a refund is joined to it and every
-- refund is dated by its order, not by the date it was paid. Compare with:
--   python tools/sl.py query --metrics net_revenue --month 2026-03
select date_trunc('month', l.order_date) as month,
       sum(case when o.status != 'cancelled' then l.merch_value - l.seller_discount - l.voucher_discount end)
       - sum(r.amount) as net_revenue_naive
from main.fct_order_lines l
join main.fct_orders o on o.order_id = l.order_id
left join main.fct_refunds r on r.line_id = l.line_id
where date_trunc('month', l.order_date) = date '2026-03-01'
group by 1
