-- Order lines with their order's attributes, the item's category and the seller's rate.
-- Grain: one row per order line: check that every join is many-to-one.
-- Join stg_order_lines to stg_orders, stg_items and stg_sellers.
select 1 as not_written_yet
