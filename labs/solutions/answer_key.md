# Which lab finds each planted problem

The synthetic data (`labs/kit/project/tools/gen_data.py`) carries six planted problems for the
labs. This table says where each one first shows and where the course comes back to it. The
capstone extracts have problems of their own; they are listed in the trainer pack, not here.

| # | Planted problem | First found | Comes back in |
|---|---|---|---|
| 1 | Some orders pay in two parts: two payment rows per order | Lab 1.1 (step O5 of the bridge: payments joined to lines) | Lab 1.4 (the fanned-out payments model), Lab 2.1 (cash reconciled to the source), Lab 3.3 (the operations dashboard's SQL tile) |
| 2 | Late-evening orders in UTC fall on the next local day | Lab 1.1 (step C4: month by local time) | Lab 1.2 (the local date of a refund in `stg_refunds`), Lab 4.1 (raw-SQL answers filed under "time") |
| 3 | Refunds are often dated in the month after the order | Lab 1.1 (step C1) | Lab 1.3 (refunds by refund date in net revenue), Lab 1.4 (refunds on the calendar), Lab 4.1 (refunds by order month) |
| 4 | Cancelled orders keep their lines and have no payments | Lab 1.1 (step C2) | Lab 1.3 (the filter on each sales metric, kept out of the mart so merchandise value can count them), Lab 4.1 (answers filed under "definition" or "filter") |
| 5 | Internal test orders sit in every extract | Lab 1.1 (step O3) | Lab 1.2 (the filter in the marts), Lab 2.1 (the check puts test orders back and expects a reconciliation test to fail), Lab 4.1 |
| 6 | Seller discounts and marketplace vouchers are different | Lab 1.1 (step C3) | Lab 1.3 (the definition of net sales), Lab 3.4 (change request CR-07: vouchers stop reducing net sales) |

Every figure that depends on the data comes from a run of `labs/solutions/run.py` on seed 202;
a participant with another seed sees other figures and the same problems.
