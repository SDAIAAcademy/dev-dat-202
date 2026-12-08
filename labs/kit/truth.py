"""Reference figures computed straight from the raw CSV files, independently of the
participant's dbt models and semantic layer. The checks compare against these, so they hold
for any seed. Every rule here is the agreed definition of the course:

  net sales    = quantity x unit price - seller discount - voucher, lines of orders that are
                 not test and not cancelled, by the order's local date (UTC + 3 hours)
  refunds      = refunds of non-test orders, by the refund's local date
  net revenue  = net sales - refunds
"""
from __future__ import annotations

from pathlib import Path

import duckdb

LOCAL = "interval 3 hour"


def con_for(data: Path) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    for f in sorted(Path(data).glob("*.csv")):
        con.execute(f"create view raw_{f.stem} as select * from read_csv('{f.as_posix()}', header = true, all_varchar = true)")
    con.execute(f"""
      create view t_lines as
      select o.order_id, l.line_id, o.status, o.is_test = '1' as is_test, o.zone, o.channel, i.category,
             s.tier, b.segment,
             strftime(o.placed_at::timestamp, '%Y-%m') as utc_month,
             strftime(o.placed_at::timestamp + {LOCAL}, '%Y-%m') as local_month,
             cast(o.placed_at::timestamp + {LOCAL} as date) as local_date,
             l.qty::int * l.unit_price::decimal(18,2) as merch,
             l.seller_discount::decimal(18,2) as seller_disc, l.voucher_discount::decimal(18,2) as voucher,
             s.commission_rate::decimal(6,3) as rate
      from raw_orders o join raw_order_lines l on l.order_id = o.order_id
      join raw_items i on i.item_id = l.item_id join raw_sellers s on s.seller_id = l.seller_id
      join raw_buyers b on b.buyer_id = o.buyer_id""")
    con.execute(f"""
      create view t_refunds as
      select r.refund_id, r.amount::decimal(18,2) as amount, o.is_test = '1' as is_test, o.zone, i.category,
             strftime(r.refunded_at::timestamp, '%Y-%m') as utc_month,
             strftime(r.refunded_at::timestamp + {LOCAL}, '%Y-%m') as local_month
      from raw_refunds r join raw_orders o on o.order_id = r.order_id
      join raw_order_lines l on l.line_id = r.line_id join raw_items i on i.item_id = l.item_id""")
    return con


def one(con, sql: str) -> float:
    v = con.execute(sql).fetchone()[0]
    return float(v or 0)


def bridge(data: Path, month: str = "2026-03") -> dict[str, float]:
    con = con_for(data)
    m = month
    real = "not is_test"
    sales = lambda where, expr="merch - seller_disc - voucher": one(con, f"select sum({expr}) from t_lines where {where}")
    ref_utc = one(con, f"select sum(amount) from t_refunds where not is_test and utc_month = '{m}'")
    pay = lambda where, join="": one(con, f"select sum(p.amount::decimal(18,2)) from raw_payments p {join} where {where}")
    out = {
        "F0": sales(f"{real} and status <> 'cancelled' and utc_month = '{m}'") - ref_utc,
        "C1": sales(f"{real} and status <> 'cancelled' and utc_month = '{m}'"),
        "C2": sales(f"{real} and utc_month = '{m}'"),
        "C3": sales(f"{real} and utc_month = '{m}'", "merch - seller_disc"),
        "C4": sales(f"{real} and local_month = '{m}'", "merch - seller_disc"),
        "O2": pay(f"o.is_test = '0' and o.status <> 'cancelled' and strftime(o.placed_at::timestamp, '%Y-%m') = '{m}'",
                  "join raw_orders o on o.order_id = p.order_id"),
        "O3": pay(f"o.status <> 'cancelled' and strftime(o.placed_at::timestamp, '%Y-%m') = '{m}'",
                  "join raw_orders o on o.order_id = p.order_id"),
        "O4": pay(f"strftime(p.paid_at::timestamp, '%Y-%m') = '{m}'"),
        "O5": pay(f"strftime(p.paid_at::timestamp, '%Y-%m') = '{m}'", "join raw_order_lines l on l.order_id = p.order_id"),
    }
    return {k: round(v, 2) for k, v in out.items()}


def agreed(data: Path, month: str = "2026-03", category: str | None = None, vouchers: bool = True) -> dict[str, float]:
    """Net sales, refunds and net revenue for a local month (optionally one category).
    vouchers=False is the definition after the change of Lab 3.4 (vouchers are a marketing cost)."""
    con = con_for(data)
    cat = f" and category = '{category}'" if category else ""
    expr = "merch - seller_disc - voucher" if vouchers else "merch - seller_disc"
    ns = one(con, f"select sum({expr}) from t_lines where not is_test and status <> 'cancelled' and local_month = '{month}'{cat}")
    rf = one(con, f"select sum(amount) from t_refunds where not is_test and local_month = '{month}'{cat}")
    orders = one(con, f"select count(distinct order_id) from t_lines where not is_test and status <> 'cancelled' and local_month = '{month}'{cat}")
    return {"net_sales": round(ns, 2), "refunds": round(rf, 2), "net_revenue": round(ns - rf, 2), "orders_with_lines": int(orders)}


def payments_collected(data: Path, month: str = "2026-03") -> float:
    """Payments of real orders, by the local date the order was placed (Lab 1.4's cash_collected)."""
    con = con_for(data)
    return round(one(con, f"""select sum(p.amount::decimal(18,2)) from raw_payments p join raw_orders o on o.order_id = p.order_id
                             where o.is_test = '0' and strftime(p.paid_at::timestamp + {LOCAL}, '%Y-%m') = '{month}'"""), 2)


def source_totals(data: Path) -> dict[str, float]:
    con = con_for(data)
    return {
        "net_sales_all": round(one(con, "select sum(merch - seller_disc - voucher) from t_lines where not is_test and status <> 'cancelled'"), 2),
        "refunds_all": round(one(con, "select sum(amount) from t_refunds where not is_test"), 2),
        "lines_real": int(one(con, "select count(*) from t_lines where not is_test")),
    }
