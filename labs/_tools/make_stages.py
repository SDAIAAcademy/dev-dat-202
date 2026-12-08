"""Write the semantic-model YAML of every lab stage, from one description, so the stages agree.

    python labs/_tools/make_stages.py

Writes models/marts/marts.yml and models/marts/metrics.yml into the starting files
(labs/kit/start/<lab>/) and the reference work (labs/solutions/<lab>/) of Labs 1.3 to 2.3,
and the changed definition of Lab 3.4. The YAML follows dbt's semantic-model spec for
dbt 1.12 (semantic_model enabled on a model, entities and dimensions on its columns,
simple metrics on the model, other metrics in a top-level metrics list).
"""
from __future__ import annotations

from pathlib import Path

import yaml

yaml.SafeDumper.ignore_aliases = lambda *args: True
LABS = Path(__file__).resolve().parents[1]
NOT_CANCELLED = "{{ Dimension('order__status') }} != 'cancelled'"
FIN, OPS, CAT = "the finance lead", "the operations lead", "the books category manager"

STAGES = ["1.3s", "1.3", "1.4s", "1.4", "2.1", "2.2", "2.3s", "2.3", "3.4"]


def at(stage: str, first: str) -> bool:
    return STAGES.index(stage) >= STAGES.index(first)


def col(name, desc=None, entity=None, dim=None, gran=None, tests=None, meta=None):
    c = {"name": name}
    if desc:
        c["description"] = desc
    if gran:
        c["granularity"] = gran
    if tests:
        c["data_tests"] = tests
    if meta:
        c["config"] = {"meta": meta}
    if entity:
        c["entity"] = {"type": entity[0], "name": entity[1]}
    if dim:
        c["dimension"] = {"type": dim}
    return c


def metric(stage, name, label, desc, agg, expr, owner, filt=None, meta=None, **extra):
    m = {"name": name, "label": label, "description": desc, "type": "simple", "agg": agg, "expr": expr}
    if filt:
        m["filter"] = filt
    m.update(extra)
    mm = dict(meta or {})
    if at(stage, "2.1"):
        mm = {"owner": owner, **mm}
    if mm:
        m["config"] = {"meta": mm}
    return m


def cls(stage, value, personal=False):
    """Classification meta from Lab 2.3 on."""
    if not at(stage, "2.3"):
        return None
    m = {"classification": value}
    if personal:
        m["personal"] = True
    return m


def marts(stage: str) -> dict:
    s = stage
    models = [{
        "name": "metricflow_time_spine", "description": "One row per calendar day, 2025 and 2026.",
        "time_spine": {"standard_granularity_column": "date_day"},
        "columns": [{"name": "date_day", "granularity": "day"}],
    }]
    # ---- order lines
    lines_cols = [
        col("line_id", entity=("primary", "order_line"), tests=["unique", "not_null"]),
        col("order_id", entity=("foreign", "order")),
    ]
    if at(s, "2.2"):
        lines_cols += [col("buyer_id", entity=("foreign", "buyer"), meta=cls(s, "restricted", True)),
                       col("seller_id", entity=("foreign", "seller"), meta=cls(s, "restricted"))]
    lines_cols += [col("order_date", "The order's date in local time (UTC + 3 hours).", gran="day", dim="time"),
                   col("category", "The item's category: BOOKS, STATIONERY, TOYS or HOBBY.", dim="categorical", meta=cls(s, "public"))]
    net_expr = "merch_value - seller_discount" if at(s, "3.4") else "merch_value - seller_discount - voucher_discount"
    net_desc = ("Merchandise value less seller discounts, on orders that were not cancelled. Marketplace vouchers are a "
                "marketing cost and do not reduce net sales (change request CR-07). Excludes VAT and shipping. Dated by the order's local date."
                if at(s, "3.4") else
                "Merchandise value less seller discounts and marketplace vouchers, on orders that were not cancelled. "
                "Excludes VAT and shipping. Dated by the order's local date.")
    lines_metrics = [metric(s, "merchandise_value", "Merchandise value",
                            "Quantity times unit price of every line of a real order, cancelled orders included, before any discount.",
                            "sum", "merch_value", OPS)]
    if at(s, "1.3"):
        lines_metrics.append(metric(s, "net_sales", "Net sales", net_desc, "sum", net_expr, FIN, NOT_CANCELLED))
    if at(s, "2.3s"):  # the commission metric arrives with Lab 2.3, unclassified
        lines_metrics.append(metric(s, "commission", "Commission", "Commission the marketplace earns on net sales, at each seller's rate. Restricted: seller terms.",
                                    "sum", "commission_amount", FIN, NOT_CANCELLED,
                                    meta=({"classification": "restricted"} if at(s, "2.3") else {}) | {"source_columns": ["commission_rate", "commission_amount"]}))
    models.append({"name": "fct_order_lines",
                   "description": "Grain: one row per order line of a real order. Test orders are removed; cancelled orders stay, flagged by status.",
                   "semantic_model": {"enabled": True}, "agg_time_dimension": "order_date",
                   "columns": lines_cols, "metrics": lines_metrics})
    if not at(s, "1.3"):
        # Lab 1.3 starts with one semantic model and one example metric; the other marts keep their tests.
        models.append({"name": "fct_orders", "description": "Grain: one row per real order.",
                       "columns": [col("order_id", tests=["unique", "not_null"])]})
        models.append({"name": "fct_refunds", "description": "Grain: one row per refund on a real order.",
                       "columns": [col("refund_id", tests=["unique", "not_null"])]})
        return {"version": 2, "models": models}
    # ---- orders
    ord_cols = [col("order_id", entity=("primary", "order"), tests=["unique", "not_null"])]
    if at(s, "2.2"):
        ord_cols.append(col("buyer_id", entity=("foreign", "buyer"), meta=cls(s, "restricted", True)))
    ord_cols += [col("order_date", "The order's date in local time.", gran="day", dim="time"),
                 col("zone", "The delivery zone of the order, Z1 to Z5.", dim="categorical", meta=cls(s, "public")),
                 col("channel", "app or web.", dim="categorical", meta=cls(s, "public")),
                 col("status", "delivered, shipped or cancelled.", dim="categorical", meta=cls(s, "public"))]
    models.append({"name": "fct_orders", "description": "Grain: one row per real order.",
                   "semantic_model": {"enabled": True}, "agg_time_dimension": "order_date", "columns": ord_cols,
                   "metrics": [metric(s, "orders", "Orders", "Real orders that were not cancelled, counted once each, by the order's local date.",
                                      "count_distinct", "order_id", OPS, NOT_CANCELLED)]})
    # ---- refunds
    ref_cols = [col("refund_id", entity=("primary", "refund"), tests=["unique", "not_null"]),
                col("line_id", entity=("foreign", "order_line")),
                col("order_id", entity=("foreign", "order"))]
    if at(s, "2.2"):
        ref_cols += [col("buyer_id", entity=("foreign", "buyer"), meta=cls(s, "restricted", True)),
                     col("seller_id", entity=("foreign", "seller"), meta=cls(s, "restricted"))]
    ref_cols.append(col("refund_date", "The refund's date in local time: the month finance closes it in.", gran="day", dim="time"))
    ref_metrics = [metric(s, "refunds", "Refunds", "Refunds paid out on real orders, dated by the refund's local date (the month finance closes them in).",
                          "sum", "amount", FIN)]
    if at(s, "1.4"):
        # fill_nulls_with is not used: dbt-core 1.12.8 accepts it on a simple metric but does not write it to
        # the semantic manifest (Lab 1.4 has participants find this in target/semantic_manifest.json).
        ref_metrics.append(metric(s, "refunds_on_calendar", "Refunds on the calendar",
                                  "Refunds joined to the time spine: every day has a row, empty on a day without refunds. "
                                  "Input of refunds_per_day.", "sum", "amount", FIN, join_to_timespine=True))
    models.append({"name": "fct_refunds", "description": "Grain: one row per refund on a real order.",
                   "semantic_model": {"enabled": True}, "agg_time_dimension": "refund_date", "columns": ref_cols, "metrics": ref_metrics})
    # ---- payments: the planted fan-out (start of 1.4), then the fix
    if s == "1.4s":
        models.append({"name": "fct_order_payments",
                       "description": "Payments with their order lines, so the page can show categories.",
                       "semantic_model": {"enabled": True}, "agg_time_dimension": "paid_date",
                       "columns": [col("payment_id", entity=("primary", "payment")),
                                   col("order_id", entity=("foreign", "order")),
                                   col("paid_date", gran="day", dim="time"),
                                   col("category", dim="categorical")],
                       "metrics": [{"name": "cash_collected", "label": "Cash collected",
                                    "description": "Payments received, VAT and shipping included, by the local date paid.",
                                    "type": "simple", "agg": "sum", "expr": "amount"}]})
    if at(s, "1.4"):
        models.append({"name": "fct_payments", "description": "Grain: one row per payment of a real order. An order paid in two parts has two rows.",
                       "semantic_model": {"enabled": True}, "agg_time_dimension": "paid_date",
                       "columns": [col("payment_id", entity=("primary", "payment"), tests=["unique", "not_null"]),
                                   col("order_id", entity=("foreign", "order")),
                                   col("paid_date", "The local date the payment was received.", gran="day", dim="time"),
                                   col("method", "card, wallet or cash_on_delivery.", dim="categorical", meta=cls(s, "public"))],
                       "metrics": [metric(s, "cash_collected", "Cash collected",
                                          "Payments received on real orders, VAT and shipping included, by the local date paid.",
                                          "sum", "amount", FIN)]})
    # ---- dimensions of people and businesses
    if at(s, "2.2"):
        models.append({"name": "dim_buyers", "description": "Grain: one row per buyer account.",
                       "semantic_model": {"enabled": True},
                       "columns": [col("buyer_id", entity=("primary", "buyer"), tests=["unique", "not_null"]),
                                   col("segment", "consumer, school, business or internal.", dim="categorical", meta=cls(s, "public")),
                                   col("home_zone", "The zone of the buyer's account address.", dim="categorical", meta=cls(s, "public")),
                                   col("district", "Delivery district code of the buyer's address.", dim="categorical", meta=cls(s, "restricted", True)),
                                   col("birth_year", "Year of birth the buyer gave.", dim="categorical", meta=cls(s, "restricted", True)),
                                   col("email", "Contact e-mail.", dim="categorical", meta=cls(s, "restricted", True))]})
        models.append({"name": "dim_sellers", "description": "Grain: one row per seller.",
                       "semantic_model": {"enabled": True},
                       "columns": [col("seller_id", entity=("primary", "seller"), tests=["unique", "not_null"]),
                                   col("tier", "Seller tier T1 to T3.", dim="categorical", meta=cls(s, "public")),
                                   col("home_zone", "The seller's warehouse zone.", dim="categorical", meta=cls(s, "public"))]})
    return {"version": 2, "models": models}


def metrics_yml(stage: str) -> dict:
    s = stage
    if not at(s, "1.3"):
        return {"version": 2, "metrics": []}

    def m(d, owner):
        if at(s, "2.1"):
            d["config"] = {"meta": {"owner": owner}}
        return d
    nr_desc = "Net sales less refunds. Each part keeps its own date, so a refund lowers the month it was paid out in."
    return {"version": 2, "metrics": [
        *([m({"name": "refunds_per_day", "label": "Refunds per day",
              "description": "Refunds on every day of the calendar, 0 on a day without refunds. For daily charts; filter the dates, "
                             "or every day of the time spine is returned.",
              "type": "derived", "expr": "coalesce(refunds_on_calendar, 0)",
              "input_metrics": [{"name": "refunds_on_calendar"}]}, FIN)] if at(s, "1.4") else []),
        m({"name": "net_revenue", "label": "Net revenue", "description": nr_desc, "type": "derived",
           "expr": "net_sales - refunds", "input_metrics": [{"name": "net_sales"}, {"name": "refunds"}]}, FIN),
        m({"name": "average_order_value", "label": "Average order value", "description": "Net sales divided by orders, both excluding cancelled orders.",
           "type": "ratio", "numerator": "net_sales", "denominator": "orders"}, FIN),
        m({"name": "refund_rate", "label": "Refund rate",
           "description": "Refunds divided by net sales in the same period. A refund and its sale can fall in different months.",
           "type": "ratio", "numerator": "refunds", "denominator": "net_sales"}, FIN),
        m({"name": "net_sales_ytd", "label": "Net sales, year to date",
           "description": "Net sales from the first day of the year to the end of each period. At month grain it reports the last day of the month.",
           "type": "cumulative", "input_metric": "net_sales", "grain_to_date": "year", "period_agg": "last"}, FIN),
    ]}


def write(path: Path, data: dict, head: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + yaml.safe_dump(data, sort_keys=False, width=110, allow_unicode=True), encoding="utf-8", newline="\n")


def main() -> None:
    head_m = "# The marts, their tests and their semantic models (dbt 1.12 spec). Simple metrics sit with their model.\n"
    head_x = "# Metrics built from other metrics: derived, ratio and cumulative.\n"
    targets = {"1.3s": LABS / "kit/start/1_3", "1.3": LABS / "solutions/1_3", "1.4s": LABS / "kit/start/1_4",
               "1.4": LABS / "solutions/1_4", "2.1": LABS / "solutions/2_1", "2.2": LABS / "solutions/2_2",
               "2.3s": LABS / "kit/start/2_3", "2.3": LABS / "solutions/2_3", "3.4": LABS / "solutions/3_4"}
    for st, root in targets.items():
        write(root / "models/marts/marts.yml", marts(st), head_m)
        if st not in ("1.4s",):
            write(root / "models/marts/metrics.yml", metrics_yml(st), head_x)
        print(f"stage {st}: {root.relative_to(LABS).as_posix()}")


if __name__ == "__main__":
    main()
