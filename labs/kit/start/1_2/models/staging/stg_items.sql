select item_id, category, seller_id, cast(list_price as decimal(18, 2)) as list_price
from {{ source('raw', 'items') }}
