# Wrong answers over the raw tables: a review

The harness files every wrong answer under a category by re-running the question with each
known mistake and seeing which one gives the same figures. Check it: open runs/raw.jsonl,
read the SQL of eight wrong answers (at least one from each category the harness used), and
say in one line what the SQL did wrong.

Model: standin (the course's labelled stand-in, seed 202 data; no language model was called)

| Question | Type | Category the harness gave | Your category | What the SQL did wrong, in one line |
|---|---|---|---|---|
| Q07 | total | time | time | Put refunds in the month the order was placed instead of the month the refund was made. |
| Q08 | total | filter | filter | Dropped `is_test = '0'` in the net sales part, so test orders count as sales. |
| Q09 | total | time | time | Truncated `placed_at` to the month in UTC, without the three-hour shift to local time, so orders placed in the first three hours of a month, local time, fall into the month before. |
| Q15 | breakdown | join | join | Took the zone from the seller's home zone (`raw_sellers.home_zone`) instead of the order's delivery zone. |
| Q20 | breakdown | execution error | join | Filtered on the seller's zone (`s.home_zone`) in a query that never joined sellers, so it did not run. |
| Q25 | ratio | definition | filter | Left out `status <> 'cancelled'`, so cancelled orders add to the sales of the average order value. |
| Q29 | ratio | fan-out | fan-out | Counted orders with `count(*)` over order lines, so every order counts once per line and the average halves. |
| Q31 | time | definition | definition | Summed quantity times price without subtracting the seller discount: gross merchandise value, not net sales. |
| Q60 | definition | definition | definition | Answered "net revenue for books" with net sales only: refunds were never subtracted. |

## Which mistakes would a reader of the figure notice?

The fan-out on Q29 halves the average order value and a reader who knows the business would
question it at once; the query error on Q20 returns nothing, which is noticed but not explained.
The others are within a few percent of the right figure (test orders, cancelled orders, UTC
months, refunds by order month, gross for net, net sales for net revenue) and would be believed:
those are the dangerous ones. The seller-zone breakdown on Q15 keeps the right total and moves
money between zones, so even a reader who checks the total would accept it.

Note on categories: the harness and the reviewer disagree on Q20 (an error caused by a wrong
join) and Q25 (a missing filter that also changes the definition). Where a wrong answer has two
causes, the harness takes the first planted mistake that reproduces the figures.

## Segregation of duties

The engineer who runs the harness is not the only reader of its categories: a second reviewer reads the same eight answers, and disagreements, like Q20 and Q25 here, are settled with the metric owner.
