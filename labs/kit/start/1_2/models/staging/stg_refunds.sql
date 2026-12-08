-- One row per refund paid out.
-- Grain: one row per refund_id.
-- Cast the amount; keep the UTC time and add refund_date, the local date (UTC + 3 hours), as stg_orders does.
select 1 as not_written_yet
