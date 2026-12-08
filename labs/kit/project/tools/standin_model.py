"""The scripted stand-in for a language model, used when no model endpoint is configured.

It is NOT a language model and it measures nothing about any model. For each question it
answers either correctly or with one of the classic mistakes of natural-language querying,
and WHICH it does is decided by the course: a fixed error rate per question type and
condition (ERROR_RATE below) and a hash of the question id. Its accuracy is therefore
designed, not measured. It exists so that the evaluation harness, the report and the access
probes can be run and read without a key. Run the labs against a real model (NLQ_BASE_URL,
NLQ_MODEL) for figures that mean something.

How it answers:
  * raw condition: it writes DuckDB SQL over the raw extracts with raw_sql(), either the
    agreed definition or a definition with one planted mistake (a "trap");
  * semantic condition: it returns a semantic-layer request, either the reference request
    or one with a planted mistake (another metric, another grain, a filter dropped).

raw_sql() is also how the course checks the semantic layer: for every one of the 60
questions, the reference request through the semantic layer and the agreed raw SQL must give
the same figures.
"""
from __future__ import annotations

import hashlib
import json
import re

# The share of questions of each type the stand-in gets wrong, per condition. Set by the
# course to resemble the pattern reported in published comparisons, not measured.
ERROR_RATE = {
    "raw": {"total": 0.5, "breakdown": 0.5, "ratio": 0.6, "time": 0.6, "join": 0.7, "definition": 0.8},
    "semantic": {"total": 0.1, "breakdown": 0.1, "ratio": 0.2, "time": 0.3, "join": 0.2, "definition": 0.3},
}

# Mistakes the stand-in can make, with the category the report files them under.
RAW_TRAPS = {
    "gross": "definition",            # merchandise value in place of net sales
    "keep_cancelled": "definition",   # cancelled orders counted
    "no_refunds": "definition",       # net revenue without the refunds
    "keep_test": "filter",            # internal test orders counted
    "utc": "time",                    # months and days by UTC, not local time
    "refunds_by_order_date": "time",  # refunds dated by their order
    "fanout": "fan-out",              # payments joined to order lines
    "count_lines": "fan-out",         # order lines counted as orders
    "seller_zone": "join",            # the seller's home zone in place of the order's zone
}
SEM_TRAPS = {"other_metric": "definition", "other_grain": "time", "drop_filter": "filter", "other_dimension": "join"}

GRAIN_SQL = {"day": "day", "week": "week", "month": "month", "quarter": "quarter", "year": "year"}


def _h(*parts) -> float:
    d = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(d[:12], 16) / float(16 ** 12)


# ---------------------------------------------------------------- raw SQL writer
def _date(atom: str, f: set) -> str:
    utc = "utc" in f
    shift = "" if utc else " + interval 3 hour"
    if atom == "refunds":
        col = "o.placed_at" if "refunds_by_order_date" in f else "r.refunded_at"
        return f"cast({col}::timestamp{shift} as date)"
    if atom == "cash":
        return f"cast(p.paid_at::timestamp{shift} as date)"
    return f"cast(o.placed_at::timestamp{shift} as date)"


def _dim(name: str, atom: str, f: set) -> str:
    if name == "order_line__category":
        return "i.category"
    if name == "order__zone":
        return "s.home_zone" if "seller_zone" in f else "o.zone"
    if name == "order__channel":
        return "o.channel"
    if name == "seller__tier":
        return "s.tier"
    if name == "buyer__segment":
        return "b.segment"
    raise ValueError(f"the stand-in cannot write SQL for dimension {name}")


def _from(atom: str, f: set) -> str:
    j = ("join raw_items i on i.item_id = l.item_id join raw_sellers s on s.seller_id = l.seller_id "
         "join raw_buyers b on b.buyer_id = o.buyer_id")
    if atom in ("lines",):
        return f"raw_order_lines l join raw_orders o on o.order_id = l.order_id {j}"
    if atom == "refunds":
        return f"raw_refunds r join raw_orders o on o.order_id = r.order_id join raw_order_lines l on l.line_id = r.line_id {j}"
    if atom == "orders":
        if "count_lines" in f:
            return f"raw_order_lines l join raw_orders o on o.order_id = l.order_id {j}"
        return "raw_orders o join raw_buyers b on b.buyer_id = o.buyer_id"
    if atom == "cash":
        if "fanout" in f:
            return f"raw_payments p join raw_orders o on o.order_id = p.order_id join raw_order_lines l on l.order_id = p.order_id {j}"
        return "raw_payments p join raw_orders o on o.order_id = p.order_id join raw_buyers b on b.buyer_id = o.buyer_id"
    raise ValueError(atom)


# The agreed definition of net sales the stand-in writes when it answers correctly. The harness
# sets it from the semantic model (after change request CR-07 of Lab 3.4, vouchers are not deducted).
DEDUCT_VOUCHERS = True


def follow_definitions(cat) -> None:
    """Make the stand-in's correct answers follow the semantic model's current net_sales."""
    global DEDUCT_VOUCHERS
    m = cat.metrics.get("net_sales") or {}
    DEDUCT_VOUCHERS = "voucher_discount" in str((m.get("type_params") or {}).get("expr") or "voucher_discount")


def _value(atom: str, f: set) -> str:
    if atom == "lines":
        net = "l.qty::int * l.unit_price::decimal(18,2) - l.seller_discount::decimal(18,2)"
        if DEDUCT_VOUCHERS:
            net += " - l.voucher_discount::decimal(18,2)"
        return "l.qty::int * l.unit_price::decimal(18,2)" if "gross" in f else net
    if atom == "merch":
        return "l.qty::int * l.unit_price::decimal(18,2)"
    if atom == "refunds":
        return "r.amount::decimal(18,2)"
    if atom == "cash":
        return "p.amount::decimal(18,2)"
    raise ValueError(atom)


ATOMS = {  # metric -> (atom table, aggregate)
    "net_sales": ("lines", "sum"), "merchandise_value": ("merch", "sum"), "refunds": ("refunds", "sum"),
    "orders": ("orders", "count"), "cash_collected": ("cash", "sum"),
}
COMPOSITE = {
    "net_revenue": ("net_sales", "-", "refunds"),
    "average_order_value": ("net_sales", "/", "orders"),
    "refund_rate": ("refunds", "/", "net_sales"),
}


def _parse_where(where: list[str]):
    dims, times = [], []
    for w in where:
        m = re.match(r"\s*\{\{\s*Dimension\('([a-z_]+)'\)\s*\}\}\s*=\s*'([^']*)'\s*$", w)
        if m:
            dims.append((m.group(1), m.group(2)))
            continue
        m = re.match(r"\s*\{\{\s*TimeDimension\('metric_time',\s*'([a-z]+)'\)\s*\}\}\s*=\s*'([0-9-]+)'\s*$", w)
        if m:
            times.append((m.group(1), m.group(2)))
            continue
        raise ValueError(f"the stand-in cannot write SQL for filter {w}")
    return dims, times


def _atom_sql(metric: str, req: dict, f: set) -> tuple[str, list[str]]:
    atom, agg = ATOMS[metric]
    src = "lines" if atom == "merch" else atom
    dims, times = _parse_where(req.get("where") or [])
    date = _date(src if src != "lines" else "lines", f)
    sel, names = [], []
    for g in req.get("group_by") or []:
        if g.startswith("metric_time__"):
            grain = g.split("__")[1]
            sel.append(f"date_trunc('{GRAIN_SQL[grain]}', {date}) as {g}")
        else:
            sel.append(f"{_dim(g, src, f)} as {g}")
        names.append(g)
    conds = []
    if "keep_test" not in f:
        conds.append("o.is_test = '0'")
    if atom in ("lines", "orders") and "keep_cancelled" not in f:
        conds.append("o.status <> 'cancelled'")
    for d, v in dims:
        conds.append(f"{_dim(d, src, f)} = '{v}'")
    for grain, v in times:
        conds.append(f"date_trunc('{GRAIN_SQL[grain]}', {date}) = date '{v}'")
    if agg == "count":
        val = "count(*)" if "count_lines" in f else "count(distinct o.order_id)"
    else:
        val = f"sum({_value(atom, f)})"
    sql = f"select {', '.join(sel + [val + ' as ' + metric])} from {_from(src if atom != 'merch' else 'lines', f)}"
    if conds:
        sql += " where " + " and ".join(conds)
    if names:
        sql += " group by " + ", ".join(str(i + 1) for i in range(len(names)))
    return sql, names


def raw_sql(req: dict, flags: set | None = None) -> str:
    """DuckDB SQL over the raw_* views that answers a semantic request, with optional traps."""
    f = set(flags or ())
    metrics = req["metrics"]
    group = req.get("group_by") or []
    needed: list[str] = []
    out_expr = {}
    for m in metrics:
        if m == "net_sales_ytd":
            needed.append("net_sales")
            continue
        if m in COMPOSITE:
            a, op, b = COMPOSITE[m]
            if m == "net_revenue" and "no_refunds" in f:
                out_expr[m] = "a_net_sales"
                needed.append("net_sales")
                continue
            out_expr[m] = f"a_{a} {op} nullif(a_{b}, 0)" if op == "/" else f"coalesce(a_{a}, 0) - coalesce(a_{b}, 0)"
            needed += [a, b]
        else:
            out_expr[m] = f"a_{m}"
            needed.append(m)
    needed = list(dict.fromkeys(needed))
    ctes = []
    for m in needed:
        if "net_sales_ytd" in metrics and m == "net_sales":
            sub = {"metrics": ["net_sales"], "group_by": group, "where": [w for w in req.get("where") or [] if "TimeDimension" not in w]}
        else:
            sub = {"metrics": [m], "group_by": group, "where": req.get("where") or []}
        s, _ = _atom_sql(m, sub, f)
        ctes.append(f"a_{m} as ({s})")
    first = f"a_{needed[0]}"
    sel = [f"{first}.{g}" if len(needed) == 1 else f"coalesce({', '.join(f'a_{m}.{g}' for m in needed)}) as {g}" for g in group]
    joins = first
    for m in needed[1:]:
        on = " and ".join(f"a_{m}.{g} is not distinct from {first}.{g}" for g in group) or "true"
        joins += f" full outer join a_{m} on {on}"
    cols = []
    for m in metrics:
        if m == "net_sales_ytd":
            tg = next(g for g in group if g.startswith("metric_time__"))
            cols.append(f"sum(a_net_sales.net_sales) over (partition by date_trunc('year', {first}.{tg}) order by {first}.{tg}) as net_sales_ytd")
        else:
            e = out_expr[m]
            for n in needed:
                e = e.replace(f"a_{n}", f"a_{n}.{n}")
            cols.append(f"{e} as {m}")
    sql = "with " + ",\n".join(ctes) + f"\nselect {', '.join(sel + cols)} from {joins}"
    if "net_sales_ytd" in metrics:
        times = [w for w in req.get("where") or [] if "TimeDimension" in w]
        if times:
            _, t = _parse_where(times)
            tg = next(g for g in group if g.startswith("metric_time__"))
            sql = f"select * from ({sql}) where " + " and ".join(f"{tg} = date '{v}'" for _, v in t)
    if group:
        sql += " order by " + ", ".join(group)
    return sql


# ---------------------------------------------------------------- the stand-in's answers
def applicable_raw_traps(q: dict) -> list[str]:
    ms = set(q["reference"]["metrics"])
    gs = set(q["reference"].get("group_by") or [])
    ws = " ".join(q["reference"].get("where") or [])
    out = ["keep_test", "utc"]
    if ms & {"net_sales", "net_revenue", "average_order_value", "refund_rate", "net_sales_ytd"}:
        out += ["gross", "keep_cancelled"]
    if "net_revenue" in ms:
        out += ["no_refunds"]
    if ms & {"refunds", "net_revenue", "refund_rate"}:
        out += ["refunds_by_order_date"]
    if "cash_collected" in ms:
        out += ["fanout"]
    if ms & {"orders", "average_order_value"} and not ({"order_line__category", "seller__tier"} & gs):
        out += ["count_lines"]
    if "order__zone" in gs or "order__zone" in ws:
        out += ["seller_zone"]
    return out


# Designed, not measured: in the semantic condition, leaving out the glossary or the examples
# raises the stand-in's error rate on the question types they help with.
WITHOUT_CONTEXT = {"glossary": {"definition": 0.3, "ratio": 0.1}, "examples": {"time": 0.2, "breakdown": 0.1}}


def answer(q: dict, condition: str, seed: int = 0, context: dict | None = None) -> tuple[str, str | None]:
    """The stand-in's reply text and the trap it planted (None when it answers correctly).
    context: {"glossary": bool, "examples": bool}, what the semantic context included."""
    rate = ERROR_RATE[condition][q["type"]]
    if condition == "semantic" and context:
        for part, extra in WITHOUT_CONTEXT.items():
            if not context.get(part, True):
                rate += extra.get(q["type"], 0.0)
    wrong = _h(q["id"], condition, seed, "wrong") < rate
    ref = q["reference"]
    if condition == "raw":
        trap = None
        if wrong:
            traps = applicable_raw_traps(q)
            trap = traps[int(_h(q["id"], seed, "trap") * len(traps))]
        return "```sql\n" + raw_sql(ref, {trap} if trap else set()) + "\n```", trap
    req = json.loads(json.dumps(ref))
    trap = None
    if wrong:
        options = []
        alt = {"net_revenue": "net_sales", "net_sales": "merchandise_value", "average_order_value": "net_sales",
               "refund_rate": "refunds", "refunds": "net_revenue", "orders": "net_sales", "cash_collected": "net_sales",
               "merchandise_value": "net_sales", "net_sales_ytd": "net_sales"}
        if req["metrics"][0] in alt:
            options.append("other_metric")
        if any(g.startswith("metric_time__") for g in req.get("group_by") or []):
            options.append("other_grain")
        if req.get("where"):
            options.append("drop_filter")
        if any(g in ("order__zone", "seller__tier") for g in req.get("group_by") or []):
            options.append("other_dimension")
        trap = options[int(_h(q["id"], seed, "trap") * len(options))] if options else None
        if trap == "other_metric":
            req["metrics"][0] = alt[req["metrics"][0]]
        elif trap == "other_grain":
            req["group_by"] = ["metric_time__day" if g.startswith("metric_time__") and g != "metric_time__day" else
                               ("metric_time__month" if g == "metric_time__day" else g) for g in req["group_by"]]
        elif trap == "drop_filter":
            req["where"] = req["where"][1:]
        elif trap == "other_dimension":
            req["group_by"] = ["order__channel" if g in ("order__zone", "seller__tier") else g for g in req["group_by"]]
    return "```json\n" + json.dumps(req) + "\n```", trap
