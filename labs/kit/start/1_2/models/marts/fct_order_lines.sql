-- The fact table of order lines.
-- Grain: one row per order line of a real (non-test) order; cancelled orders stay, flagged by status.
-- Add commission_amount = (merch_value - seller_discount - voucher_discount) * commission_rate, rounded to cents.
select 1 as not_written_yet
