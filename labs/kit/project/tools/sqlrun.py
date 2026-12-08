"""Run SQL against the raw extracts and, when it exists, the warehouse dbt built.

    python tools/sqlrun.py legacy/finance_net_revenue.sql
    python tools/sqlrun.py -c "select count(*) from raw_orders"
    python tools/sqlrun.py -c "select * from fct_order_lines limit 5"

The raw CSV files under data/raw are views named raw_<file> (raw_orders, raw_order_lines,
raw_payments, raw_refunds, raw_items, raw_sellers, raw_buyers), and so are the capstone's
extracts once the kit has put them under data/capstone (raw_shipments, raw_returns,
raw_payouts), every column as text, as the source systems export them. The warehouse (warehouse.duckdb) is attached read-only, so its
tables (fct_order_lines and the rest) can be named directly once dbt has built them.
Run it from the repository folder. Nothing here needs a network or a model.
"""
from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import duckdb


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    raw = Path("data/raw")
    if not raw.is_dir():
        sys.exit("no data/raw folder: run this from the lab's repository folder (the kit writes the data at start)")
    for f in sorted(raw.glob("*.csv")) + sorted(Path("data/capstone").glob("*.csv")):
        con.execute(f"create view raw_{f.stem} as select * from read_csv('{f.as_posix()}', header = true, all_varchar = true)")
    wh = Path("warehouse.duckdb")
    if wh.exists():
        con.execute("attach 'warehouse.duckdb' as wh (read_only)")
        con.execute("set search_path = 'memory.main,wh.main'")
    return con


def fmt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, (float, Decimal)):
        return f"{v:,.2f}"
    return str(v)


def show(cols: list[str], rows: list[tuple], limit: int = 200) -> None:
    cells = [[fmt(v) for v in r] for r in rows[:limit]]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(cols)]
    print("  ".join(c.ljust(w) for c, w in zip(cols, widths)))
    print("  ".join("-" * w for w in widths))
    for r in cells:
        print("  ".join(v.rjust(w) if v[:1].isdigit() or v[:1] == "-" else v.ljust(w) for v, w in zip(r, widths)))
    if len(rows) > limit:
        print(f"... {len(rows) - limit} more rows")
    print(f"({len(rows)} rows)")


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    sql = argv[2] if argv[1] == "-c" else Path(argv[1]).read_text(encoding="utf-8")
    con = connect()
    statements = [s for s in sql.split(";") if s.strip() and not all(l.strip().startswith("--") or not l.strip() for l in s.splitlines())]
    for s in statements:
        cur = con.execute(s)
        body = "\n".join(l for l in s.splitlines() if not l.strip().startswith("--")).strip().lower()
        if cur.description and not body.startswith(("create", "insert", "drop", "set", "attach")):
            show([d[0] for d in cur.description], cur.fetchall())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
