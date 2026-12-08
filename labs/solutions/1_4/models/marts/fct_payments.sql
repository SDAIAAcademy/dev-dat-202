-- Grain: one row per payment of a real (non-test) order. No join to order lines: a payment
-- belongs to an order, not to a line, so joining lines would repeat its amount once per line.
select p.payment_id, p.order_id, p.method, p.paid_date, p.amount
from {{ ref('stg_payments') }} p
join {{ ref('stg_orders') }} o on o.order_id = p.order_id
where not o.is_test
