-- One row per buyer account. email, birth_year and district are personal data: they stay in
-- staging and dim_buyers, are classified in Lab 2.3 and are never a dashboard dimension.
select
  buyer_id,
  segment,
  zone                       as home_zone,
  email,
  cast(birth_year as integer) as birth_year,
  district,
  cast(created_on as date)   as created_on
from {{ source('raw', 'buyers') }}
