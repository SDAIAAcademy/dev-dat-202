-- Grain: one row per refund on a real (non-test) order, with the buyer and seller of the
-- refunded line so refunds can be read by buyer segment and seller tier.
select r.refund_id, r.order_id, r.line_id, o.buyer_id, l.seller_id, r.refund_date, r.amount
from {{ ref('stg_refunds') }} r
join {{ ref('stg_orders') }} o on o.order_id = r.order_id
join {{ ref('stg_order_lines') }} l on l.line_id = r.line_id
where not o.is_test
