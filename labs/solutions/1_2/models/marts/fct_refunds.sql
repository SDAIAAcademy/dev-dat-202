-- Grain: one row per refund on a real (non-test) order.
select r.refund_id, r.order_id, r.line_id, r.refund_date, r.amount
from {{ ref('stg_refunds') }} r
join {{ ref('stg_orders') }} o on o.order_id = r.order_id
where not o.is_test
