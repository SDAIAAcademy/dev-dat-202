-- Net sales in the mart must equal net sales computed straight from the raw extracts, month by
-- month (local time). Return the months that differ by more than one cent; no rows = pass.
--
-- Write two queries and compare them:
--   mart:   net sales by month from ref('fct_order_lines') (the same rule as the metric)
--   source: the same figure from source('raw', 'order_lines') joined to source('raw', 'orders'),
--           with every column cast yourself: the raw extracts are all text
-- Then keep the months where they differ. A full outer join keeps a month that one side lacks.
select 1 as not_written_yet where false
