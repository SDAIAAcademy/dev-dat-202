-- Payments with their order lines, so the payments page can show categories.
-- (Added last week for the operations page. Review it before you build on it.)
select
  p.payment_id,
  p.order_id,
  cast(cast(p.paid_at as timestamp) + interval 3 hour as date) as paid_date,
  l.category,
  cast(p.amount as decimal(18, 2)) as amount
from {{ source('raw', 'payments') }} p
join {{ ref('fct_order_lines') }} l on l.order_id = p.order_id
