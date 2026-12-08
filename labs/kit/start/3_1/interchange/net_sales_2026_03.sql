-- Net sales for March 2026, written ONLY from what target/osi_document.json says: the
-- dataset, its source table, the metric's expression and the relationships. Pretend you
-- are a tool that has never seen our dbt project.
-- Run: python tools/sqlrun.py interchange/net_sales_2026_03.sql
-- The expression names order__status, which is not a column of fct_order_lines: find in the
-- relationships how a tool would reach it.
select 1 as not_written_yet
