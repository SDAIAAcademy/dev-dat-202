-- Grain: one row per buyer account (the internal test account included: facts never point to it).
select buyer_id, segment, home_zone, district, birth_year, email
from {{ ref('stg_buyers') }}
