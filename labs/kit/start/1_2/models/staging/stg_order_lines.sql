-- One row per order line.
-- Grain: one row per line_id.
-- Cast every column (the raw extract is all text) and add merch_value = qty * unit_price.
select 1 as not_written_yet
