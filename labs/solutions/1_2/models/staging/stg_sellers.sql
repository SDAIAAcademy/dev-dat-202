select seller_id, tier, cast(commission_rate as decimal(6, 3)) as commission_rate, home_zone,
       cast(onboarded_on as date) as onboarded_on
from {{ source('raw', 'sellers') }}
