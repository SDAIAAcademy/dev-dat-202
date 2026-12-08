# Capstone subject area

Choose one: seller payouts and commissions, delivery performance, or returns.

## The area

Delivery performance: shipments against the delivery date promised to the buyer, by zone and
by carrier.

## Three metrics you will define first (name, type, one-line definition)

- `deliveries` (simple): orders delivered to the buyer, by the date of delivery.
- `deliveries_on_time` (simple): delivered orders that arrived on or before the date promised
  to the buyer.
- `on_time_rate` (ratio): `deliveries_on_time` over `deliveries`.

Each definition is checked against the extract before it is written down: what one row of the
shipments file is, and which clock each date column uses.

## The role that reads them, and what it must not see

The operations analyst: every zone and carrier, but no buyer district or contact field
(personal) and no seller commission terms (restricted).

## The first question you expect natural-language querying to get wrong, and why

"How many deliveries were late in May?" "Late" has two readings: after the promised date, or
more than a set number of days after the order. Without the glossary saying which one the
organisation means, a model picks one, and nothing in the answer says which.

## Segregation of duties

The participant defines the metrics; the assessor names the metric to change in the live review; a peer reviews the pull request before it merges.
