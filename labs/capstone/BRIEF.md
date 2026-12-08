# Capstone brief: the extracts and the owners' rules

The capstone extends your analytics repository, as you left it after Lab 4.4, with one new
subject area of the marketplace: delivery performance, returns, or seller payouts and
commissions. What is submitted and how it is scored is in the course README (Capstone). This
page says where the data comes from and which rules its owners have stated. Everything else
about the extracts is for you to find out, with the questions of Day 1 (grain, filters, clock,
joins), before you define a metric on them.

## The data

Three extracts sit in this folder, as their source systems export them, for January to June
2026: `shipments.csv`, `returns.csv` and `payouts.csv`. They were written once for the cohort
from the marketplace's lab data with seed 6047, and they join only to that seed's orders, order
lines, payments and refunds: the lab data you worked on with another seed does not match them.
The program that wrote them is not part of the course. Only the files in this folder are the
capstone's data; extracts written by earlier versions of the course are retired.

Put them into your Lab 4.4 folder with the kit, from the course folder:

    python labs/kit/lab.py capstone               # the 4.4 folder of your workspace
    python labs/kit/lab.py capstone --to <folder>  # another copy of your analytics repository

The command writes the lab data again with seed 6047 into `data/raw/` (which git ignores),
checks it against `extracts.json`, copies the three extracts into `data/capstone/` (which you
commit), and adds `--seed 6047` to the data step of `.github/workflows/ci.yml`, so continuous
integration builds on the same data. Then run `dbt build` again and commit `data/capstone/` and
the workflow. `models/sources.yml` already declares the three tables (`raw.shipments`,
`raw.returns`, `raw.payouts`) at `data/capstone/`, and `tools/sqlrun.py` shows them as
`raw_shipments`, `raw_returns` and `raw_payouts`.

By hand, the same steps: `python tools/gen_data.py data/raw --seed 6047` in your repository
(after deleting `data/raw/`), compare the SHA-256 of `data/raw/orders.csv` with
`extracts.json`, copy the three files into `data/capstone/`, and change the workflow's data step
to `python tools/gen_data.py data/raw --if-missing --seed 6047`.

## Delivery performance

Owner: the operations lead.

- At checkout every order is promised a delivery date; `promised_by` is the end of that date.
- The marketplace asks every sender to dispatch within 24 hours of the order.

| Column | What it is |
|---|---|
| `shipment_id` | The delivery system's identifier |
| `order_id` | The order |
| `sender` | Who sent it: the marketplace's warehouse (`WH-01`) or a seller |
| `carrier` | The carrier that delivered it (`C1` to `C4`) |
| `shipped_at` | When it left the sender |
| `delivered_at` | The carrier's delivery scan; empty until delivered |
| `promised_by` | The end of the delivery date promised to the buyer at checkout |

## Returns

Owner: the operations lead; refunds stay the finance lead's.

| Column | What it is |
|---|---|
| `return_id` | The returns desk's identifier |
| `order_id`, `line_id` | The order and the order line |
| `refund_id` | The refund linked to it, if any |
| `status` | The state of the return request |
| `reason` | The buyer's reason |
| `requested_at` | When the buyer asked |
| `received_at` | When the returns desk received the item |

## Seller payouts and commissions

Owner: the finance lead. Commission rates and payout amounts are restricted seller terms.

The payout rule, as the seller agreement states it:

- For each seller and calendar month (local time, UTC+3), the marketplace owes the seller's
  merchandise value less the seller's own discounts, on real orders that were not cancelled,
  counted in the month the buyer's payment was received (the earliest payment of the order);
  less the refunds paid in that month on the seller's lines.
- Both parts are taken at one less the seller's commission rate. Marketplace vouchers are the
  marketplace's cost and do not reduce a payout.
- A month is paid on the 10th of the following month, rounded to the cent.

| Column | What it is |
|---|---|
| `payout_id` | The seller payments system's identifier |
| `seller_id` | The seller |
| `period` | The month the payment covers |
| `amount` | The amount transferred |
| `paid_on` | The date of the transfer |
