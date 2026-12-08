-- One row per day: the calendar every metric is laid on, so days without activity still exist.
{{ config(materialized = 'table') }}
select cast(range as date) as date_day
from range(date '2025-01-01', date '2027-01-01', interval 1 day)
