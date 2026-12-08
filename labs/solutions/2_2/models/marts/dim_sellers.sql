-- Grain: one row per seller. The commission rate stays out: it is a term of the seller's
-- contract (restricted), and the commission metric carries it in Lab 2.3.
select seller_id, tier, home_zone
from {{ ref('stg_sellers') }}
