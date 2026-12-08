"""Synthetic data of the online marketplace (standard library only, deterministic).

    python tools/gen_data.py data/raw [--seed 202] [--scale 1] [--if-missing]

Writes the raw extracts the analytics repository reads: orders, order_lines, payments,
refunds, items, sellers and buyers (the labs), and shipments, returns and payouts (the
capstone), January to June 2026, as CSV files with LF line endings.
The same seed gives the same bytes on every computer. A trainer gives each participant a
seed for the graded runs (DD202_SEED); the planted problems are the same for every seed,
only the figures move.

Every value is invented. Identifiers are letter-prefixed codes (BUY-00042, SEL-017,
ITM-0311, ORD-0012345). There are no names, phone numbers, identity numbers or card
numbers. The only personal fields are a buyer e-mail under example.invalid, a birth year and
a delivery district code (DD-014): they exist so the course can classify and hide them.

Planted problems of the labs (labs/solutions/answer_key.md says which lab finds each):
  1. Some orders pay in two parts (wallet and card): two payment rows per order.
  2. Many orders are placed in the last hours of a day in UTC, which is the next day in
     local time (UTC+3): month totals move between months depending on the clock.
  3. Refunds are often dated in the month after the order.
  4. Cancelled orders keep their lines; they have no payment rows.
  5. Internal test orders (is_test = 1) sit in every extract.
  6. Two kinds of discount: seller-funded discounts and marketplace-funded vouchers.
The capstone extracts (shipments, returns, payouts) have problems of their own; finding them
is part of the capstone, so they are not listed here.
"""
from __future__ import annotations

import csv
import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

START = date(2026, 1, 1)
DAYS = 181  # 1 January to 30 June 2026
CATEGORIES = [("BOOKS", 0.38, (25, 140)), ("STATIONERY", 0.22, (8, 60)), ("TOYS", 0.24, (30, 260)), ("HOBBY", 0.16, (20, 220))]
ZONES = ["Z1", "Z2", "Z3", "Z4", "Z5"]
ZONE_W = [0.32, 0.24, 0.18, 0.15, 0.11]
VAT = 0.15


def money(x: float) -> str:
    return f"{round(x + 1e-9, 2):.2f}"


def write(path: Path, header: list[str], rows: list[list]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


PROMISE_DAYS = {"Z1": 2, "Z2": 2, "Z3": 3, "Z4": 4, "Z5": 5}
REASONS = ["damaged", "wrong_item", "late", "not_as_described", "changed_mind"]


def capstone_extracts(seed: int, orders: list, lines: list, refunds: list, sellers: list, items: list):
    """Shipments, returns and seller payouts, for the capstone subject areas. A second random
    stream, so the extracts the labs use are the same with or without these.

    The trainer pack lists the planted problems. Payout rule: per seller and
    local month of the order, (merchandise value - seller discount) x (1 - commission rate)
    over real, not-cancelled orders, less (1 - rate) x refunds paid in that local month."""
    rnd = random.Random(seed * 1000 + 7)
    shipments, returns, payouts = [], [], []
    s_id = 0
    for o in orders:
        oid, _, placed_s, zone, _, status, _, _ = o
        if status == "cancelled":
            continue
        placed = datetime.strptime(placed_s, "%Y-%m-%d %H:%M:%S")
        local_day = (placed + timedelta(hours=3)).date()
        promised = local_day + timedelta(days=PROMISE_DAYS[zone])
        carrier = rnd.choices(["C1", "C2", "C3"], [0.5, 0.35, 0.15])[0]
        shipped = placed + timedelta(hours=rnd.randint(4, 40), minutes=rnd.randint(0, 59))
        if rnd.random() < 0.02:  # a failed first attempt, shipped again
            s_id += 1
            shipments.append([f"SHP-{s_id:07d}", oid, carrier, promised.isoformat(), shipped.strftime("%Y-%m-%d %H:%M:%S"), ""])
            shipped = shipped + timedelta(days=rnd.randint(1, 3), hours=rnd.randint(0, 10))
        delivered = ""
        if status == "delivered":
            late_p = 0.08 + (0.1 if carrier == "C3" else 0) + (0.08 if zone == "Z5" else 0)
            days = PROMISE_DAYS[zone] - 1 + (rnd.randint(1, 4) if rnd.random() < late_p else rnd.randint(-1, 0))
            delivered = (shipped + timedelta(days=max(0, days), hours=rnd.randint(1, 12))).strftime("%Y-%m-%d %H:%M:%S")
        s_id += 1
        shipments.append([f"SHP-{s_id:07d}", oid, carrier, promised.isoformat(), shipped.strftime("%Y-%m-%d %H:%M:%S"), delivered])

    for i, r in enumerate(refunds, 1):
        if rnd.random() < 0.85:
            when = datetime.strptime(r[4], "%Y-%m-%d %H:%M:%S") - timedelta(days=rnd.randint(1, 5), hours=rnd.randint(0, 12))
            reason = rnd.choices(REASONS, [0.24, 0.16, 0.14, 0.26, 0.20])[0]
            returns.append([f"RET-{i:06d}", r[0], reason, when.strftime("%Y-%m-%d %H:%M:%S")])

    rate = {s[0]: float(s[2]) for s in sellers}
    order_of = {o[0]: o for o in orders}
    line_of = {ln[0]: ln for ln in lines}
    due: dict[tuple[str, str], float] = {}
    for ln in lines:
        o = order_of[ln[1]]
        if o[6] == 1 or o[5] == "cancelled":
            continue
        month = (datetime.strptime(o[2], "%Y-%m-%d %H:%M:%S") + timedelta(hours=3)).strftime("%Y-%m")
        k = (ln[3], month)
        due[k] = due.get(k, 0.0) + (float(ln[5]) * ln[4] - float(ln[6])) * (1 - rate[ln[3]])
    for r in refunds:
        if order_of[r[1]][6] == 1:
            continue
        seller = line_of[r[2]][3]
        month = (datetime.strptime(r[4], "%Y-%m-%d %H:%M:%S") + timedelta(hours=3)).strftime("%Y-%m")
        k = (seller, month)
        due[k] = due.get(k, 0.0) - float(r[3]) * (1 - rate[seller])
    keys = sorted(k for k in due if k[1] < "2026-06")
    twice = set(rnd.sample(keys, 4))  # short by a deduction the rule does not explain
    for n, k in enumerate(keys, 1):
        amt = due[k]
        if k in twice:
            amt -= round(rnd.uniform(20, 120), 2)
        y, m = map(int, k[1].split("-"))
        paid_on = date(y + (m == 12), m % 12 + 1, 10)
        payouts.append([f"PO-{n:05d}", k[0], k[1], money(amt), paid_on.isoformat()])
    return shipments, returns, payouts


def generate(out: Path, seed: int = 202, scale: int = 1) -> dict:
    rnd = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)

    # sellers
    n_sellers = 60
    sellers = []
    for i in range(1, n_sellers + 1):
        tier = rnd.choices(["T1", "T2", "T3"], [0.2, 0.5, 0.3])[0]
        rate = {"T1": 0.08, "T2": 0.11, "T3": 0.14}[tier] + rnd.choice([0.0, 0.005, 0.01])
        onboard = START - timedelta(days=rnd.randint(30, 900))
        sellers.append([f"SEL-{i:03d}", tier, f"{rate:.3f}", rnd.choices(ZONES, ZONE_W)[0], onboard.isoformat()])

    # items: each belongs to one seller and one category
    items = []
    for i in range(1, 401):
        cat, _, (lo, hi) = rnd.choices(CATEGORIES, [c[1] for c in CATEGORIES])[0]
        seller = sellers[rnd.randrange(n_sellers)][0]
        price = round(rnd.uniform(lo, hi) * 4) / 4  # quarter units
        items.append([f"ITM-{i:04d}", cat, seller, money(price)])
    item_w = [rnd.paretovariate(1.4) for _ in items]

    # buyers
    n_buyers = 8000 * scale
    buyers = []
    for i in range(1, n_buyers + 1):
        seg = rnd.choices(["consumer", "school", "business"], [0.86, 0.08, 0.06])[0]
        zone = rnd.choices(ZONES, ZONE_W)[0]
        created = START - timedelta(days=rnd.randint(0, 700))
        buyers.append([f"BUY-{i:05d}", seg, zone, f"buyer-{i:05d}@example.invalid", str(rnd.randint(1956, 2008)),
                       f"DD-{rnd.randint(1, 60):03d}", created.isoformat()])
    buyer_w = [rnd.paretovariate(1.8) for _ in buyers]
    test_buyer = "BUY-00000"  # the internal test account

    orders, lines, payments, refunds = [], [], [], []
    o_id = l_id = p_id = r_id = 0
    for d in range(DAYS):
        day = START + timedelta(days=d)
        base = 140 * scale
        if day.weekday() in (3, 4):  # Thursday and Friday are busier
            base = int(base * 1.25)
        if day.day >= 25:  # end-of-month salary effect
            base = int(base * 1.2)
        n_orders = max(1, int(rnd.gauss(base, base * 0.08)))
        for _ in range(n_orders):
            o_id += 1
            oid = f"ORD-{o_id:07d}"
            is_test = 1 if rnd.random() < 0.008 else 0
            buyer = test_buyer if is_test else rnd.choices(buyers, buyer_w)[0][0]
            # evening peak: a share of orders falls in 21:00 to 23:59 UTC (the next local day)
            hour = rnd.choices(range(24), [1, 1, 1, 1, 1, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 7, 8, 9, 10, 10, 9, 9, 8, 6])[0]
            placed = datetime(day.year, day.month, day.day, hour, rnd.randint(0, 59), rnd.randint(0, 59))
            channel = rnd.choices(["app", "web"], [0.63, 0.37])[0]
            zone = rnd.choices(ZONES, ZONE_W)[0]
            status = rnd.choices(["delivered", "shipped", "cancelled"], [0.9, 0.06, 0.04])[0]
            if day >= date(2026, 6, 24) and status == "delivered":
                status = "shipped"
            shipping = 0.0 if rnd.random() < 0.35 else rnd.choice([12.0, 15.0, 19.0])
            n_lines = rnd.choices([1, 2, 3, 4], [0.45, 0.3, 0.17, 0.08])[0]
            o_lines = []
            for _ in range(n_lines):
                l_id += 1
                it = rnd.choices(items, item_w)[0]
                qty = rnd.choices([1, 2, 3, 5], [0.72, 0.18, 0.07, 0.03])[0]
                unit = float(it[3])
                seller_disc = round(unit * qty * rnd.choice([0.05, 0.1, 0.15]), 2) if rnd.random() < 0.22 else 0.0
                voucher = round(unit * qty * 0.1, 2) if rnd.random() < 0.12 else 0.0
                o_lines.append([f"LN-{l_id:07d}", oid, it[0], it[2], qty, money(unit), money(seller_disc), money(voucher)])
            lines.extend(o_lines)
            orders.append([oid, buyer, placed.strftime("%Y-%m-%d %H:%M:%S"), zone, channel, status, is_test, money(shipping)])
            net = sum(float(l[5]) * l[4] - float(l[6]) - float(l[7]) for l in o_lines)
            total = round((net + shipping) * (1 + VAT), 2)
            if status != "cancelled":
                paid = placed + timedelta(minutes=rnd.randint(1, 40))
                if rnd.random() < 0.06:  # cash on delivery: paid on delivery, days later
                    paid = placed + timedelta(days=rnd.randint(2, 6), hours=rnd.randint(0, 8))
                    method = "cash_on_delivery"
                    parts = [(method, total)]
                elif rnd.random() < 0.18 and total > 40:  # split payment: wallet balance then card
                    wallet = round(min(total - 5, rnd.choice([20.0, 30.0, 50.0])), 2)
                    parts = [("wallet", wallet), ("card", round(total - wallet, 2))]
                else:
                    parts = [(rnd.choices(["card", "wallet"], [0.8, 0.2])[0], total)]
                for method, amt in parts:
                    p_id += 1
                    payments.append([f"PAY-{p_id:07d}", oid, method, money(amt), paid.strftime("%Y-%m-%d %H:%M:%S")])
                # refunds: about 5% of delivered lines, mostly two to five weeks later
                if status == "delivered":
                    for l in o_lines:
                        if rnd.random() < 0.05:
                            r_id += 1
                            line_net = float(l[5]) * l[4] - float(l[6]) - float(l[7])
                            amt = line_net if rnd.random() < 0.8 else round(line_net * 0.5, 2)
                            when = placed + timedelta(days=rnd.randint(9, 40), hours=rnd.randint(0, 20))
                            if when.date() <= date(2026, 6, 30):
                                refunds.append([f"REF-{r_id:06d}", oid, l[0], money(amt), when.strftime("%Y-%m-%d %H:%M:%S")])

    shipments, returns, payouts = capstone_extracts(seed, orders, lines, refunds, sellers, items)
    buyers.insert(0, [test_buyer, "internal", "Z1", "test-account@example.invalid", "2000", "DD-000", "2025-01-01"])
    write(out / "shipments.csv", ["shipment_id", "order_id", "carrier", "promised_on", "shipped_at", "delivered_at"], shipments)
    write(out / "returns.csv", ["return_id", "refund_id", "reason", "received_at"], returns)
    write(out / "payouts.csv", ["payout_id", "seller_id", "period", "amount", "paid_on"], payouts)
    write(out / "sellers.csv", ["seller_id", "tier", "commission_rate", "home_zone", "onboarded_on"], sellers)
    write(out / "items.csv", ["item_id", "category", "seller_id", "list_price"], items)
    write(out / "buyers.csv", ["buyer_id", "segment", "zone", "email", "birth_year", "district", "created_on"], buyers)
    write(out / "orders.csv", ["order_id", "buyer_id", "placed_at", "zone", "channel", "status", "is_test", "shipping_fee"], orders)
    write(out / "order_lines.csv", ["line_id", "order_id", "item_id", "seller_id", "qty", "unit_price", "seller_discount", "voucher_discount"], lines)
    write(out / "payments.csv", ["payment_id", "order_id", "method", "amount", "paid_at"], payments)
    write(out / "refunds.csv", ["refund_id", "order_id", "line_id", "amount", "refunded_at"], refunds)
    return {"orders": len(orders), "order_lines": len(lines), "payments": len(payments), "refunds": len(refunds),
            "buyers": len(buyers), "sellers": len(sellers), "items": len(items)}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    if "--if-missing" in argv and (Path(argv[1]) / "orders.csv").exists():
        print(f"{argv[1]} already holds the data; nothing written")
        return 0
    seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else int(os.environ.get("DD202_SEED", 202))
    scale = int(argv[argv.index("--scale") + 1]) if "--scale" in argv else 1
    counts = generate(Path(argv[1]), seed, scale)
    print("wrote", ", ".join(f"{k} {v}" for k, v in counts.items()), f"(seed {seed}, scale {scale})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
