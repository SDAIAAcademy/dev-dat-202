-- One row per order line.
select
  line_id,
  order_id,
  item_id,
  seller_id,
  cast(qty as integer)                                            as qty,
  cast(unit_price as decimal(18, 2))                              as unit_price,
  cast(qty as integer) * cast(unit_price as decimal(18, 2))       as merch_value,
  cast(seller_discount as decimal(18, 2))                         as seller_discount,
  cast(voucher_discount as decimal(18, 2))                        as voucher_discount
from {{ source('raw', 'order_lines') }}
