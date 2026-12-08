"""Evidence checks of the labs (python labs/kit/lab.py check <lab>).

A check says what is there and what is missing. It never prints an expected figure: when a
figure differs from the one the kit computes independently from your data, it says which
figure, not what it should be. Figures are compared with the raw extracts of YOUR seed, so a
file copied from someone else's run does not pass.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path

import common as C
import truth

TOL = 0.01
Result = list[tuple[bool, str]]


# ---------------------------------------------------------------- helpers
def close(a, b, tol: float = TOL) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def text(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def own_commits(dst: Path) -> int:
    out = C.git(dst, "log", "--format=%an", check=False)
    return sum(1 for a in out.splitlines() if a and a != C.KIT_AUTHOR[0])


def filled_table(md: str) -> bool:
    """Every row of every markdown table has text in every cell."""
    rows = [r for r in md.splitlines() if r.startswith("|") and not re.match(r"^\|[-| ]+\|$", r)]
    return bool(rows) and all(all(c.strip() for c in r.strip().strip("|").split("|")) for r in rows)


def words_under(md: str, heading: str) -> int:
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", md, re.S | re.M)
    return len(re.findall(r"[A-Za-z]{2,}", m.group(1))) if m else 0


def build(dst: Path, *args: str) -> tuple[bool, str]:
    r = C.dbt(dst, *(args or ("build",)))
    tail = [ln for ln in r.stdout.splitlines() if ln.strip()][-1:] or [""]
    return r.returncode == 0, tail[0].split("  ")[-1].strip()


def semantic(dst: Path) -> dict:
    p = dst / "target" / "semantic_manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def metric_types(dst: Path) -> dict[str, str]:
    return {m["name"]: m["type"] for m in semantic(dst).get("metrics", [])}


def month_filter(month: str = "2026-03") -> str:
    return "{{ TimeDimension('metric_time', 'month') }} = '" + month + "-01'"


def ask(dst: Path, reqs: list[dict]) -> list[dict]:
    return C.sl_batch(dst, reqs)


def value(res: dict, col: str, where: dict | None = None):
    if "refused" in res:
        return None
    cols = res["columns"]
    for r in res["rows"]:
        row = dict(zip(cols, r))
        if all(str(row.get(k)) == str(v) for k, v in (where or {}).items()):
            return row.get(col)
    return None


def committed(dst: Path, results: Result) -> None:
    n = own_commits(dst)
    results.append((n >= 1, f"your work is committed ({n} commit{'s' if n != 1 else ''} after the start)"))


# ---------------------------------------------------------------- Day 1
def check_1_1(dst: Path) -> Result:
    res: Result = []
    f = dst / "reconciliation" / "bridge_2026_03.csv"
    rows = list(csv.DictReader(f.open(encoding="utf-8"))) if f.exists() else []
    want = truth.bridge(dst / "data" / "raw")
    filled = [r for r in rows if (r.get("figure") or "").strip()]
    res.append((len(filled) == len(want), f"bridge: {len(filled)} of {len(want)} steps have a figure"))
    for r in filled:
        step = r["step"].strip()
        if step in want:
            res.append((close(r["figure"].replace(",", ""), want[step]), f"bridge step {step} matches the data of your seed"))
    note = text(dst / "reconciliation" / "bridge_note.md")
    res.append((words_under(note, "Choices of definition") >= 15, "bridge_note.md: the choices of definition are written"))
    res.append((words_under(note, "Errors") >= 8, "bridge_note.md: the errors are written"))
    committed(dst, res)
    return res


def check_1_2(dst: Path) -> Result:
    res: Result = []
    need = ["models/staging/stg_order_lines.sql", "models/staging/stg_refunds.sql",
            "models/intermediate/int_order_lines_enriched.sql", "models/marts/fct_order_lines.sql",
            "models/marts/fct_orders.sql", "models/marts/fct_refunds.sql"]
    for p in need:
        res.append(("not_written_yet" not in text(dst / p) and (dst / p).exists(), f"{p} is written"))
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds ({last})"))
    if ok:
        man = json.loads((dst / "target" / "manifest.json").read_text(encoding="utf-8"))
        tests = [n for n in man["nodes"].values() if n["resource_type"] == "test"]
        for model, col in (("fct_order_lines", "line_id"), ("fct_orders", "order_id"), ("fct_refunds", "refund_id")):
            kinds = {t["test_metadata"]["name"] for t in tests if t.get("test_metadata") and t.get("column_name") == col
                     and any(model in d for d in t["depends_on"]["nodes"])}
            res.append(({"unique", "not_null"} <= kinds, f"{model}: unique and not_null tests on {col}"))
        tot = truth.source_totals(dst / "data" / "raw")
        r = C.py(dst, "tools/sqlrun.py", "-c", "select count(*) from fct_order_lines")
        n = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().isdigit()]
        res.append((bool(n) and int(n[0]) == tot["lines_real"], "fct_order_lines has one row per line of a real order"))
    res.append(((dst / "ci-logs" / "latest.log").exists() and "CI PASS" in text(dst / "ci-logs" / "latest.log"),
                "the local CI run passed (python tools/ci_local.py)"))
    committed(dst, res)
    return res


def check_1_3(dst: Path) -> Result:
    res: Result = []
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds, semantic models included ({last})"))
    types = metric_types(dst)
    for name, kind in (("net_sales", "simple"), ("orders", "simple"), ("refunds", "simple"), ("net_revenue", "derived"),
                       ("average_order_value", "ratio"), ("refund_rate", "ratio"), ("net_sales_ytd", "cumulative")):
        res.append((types.get(name) == kind, f"metric {name} is defined as a {kind} metric"))
    dec = text(dst / "metrics" / "decisions.md")
    missing = [n for n in ("net_sales", "orders", "refunds", "net_revenue", "average_order_value", "refund_rate", "net_sales_ytd")
               if not re.search(rf"^##\s+{n}\s*$", dec, re.M)]
    res.append((not missing, "metrics/decisions.md has a note per metric" + (f" (missing: {', '.join(missing)})" if missing else "")))
    if ok and not missing and all(n in types for n in ("net_revenue", "net_sales_ytd", "average_order_value")):
        raw = dst / "data" / "raw"
        a = truth.agreed(raw)
        out = ask(dst, [
            {"request": {"metrics": ["net_sales", "refunds", "net_revenue"], "group_by": ["metric_time__month"], "where": [month_filter()]}},
            {"request": {"metrics": ["net_sales_ytd"], "group_by": ["metric_time__month"], "where": [month_filter()]}},
            {"request": {"metrics": ["average_order_value"], "group_by": ["metric_time__month"], "where": [month_filter()]}},
        ])
        for m in ("net_sales", "refunds", "net_revenue"):
            res.append((close(value(out[0], m), a[m]), f"{m} for March 2026 matches the agreed definition"))
        q1 = sum(truth.agreed(raw, mo)["net_sales"] for mo in ("2026-01", "2026-02", "2026-03"))
        res.append((close(value(out[1], "net_sales_ytd"), q1, 0.05), "net_sales_ytd for March is the year to the end of March"))
        res.append((close(value(out[2], "average_order_value"), a["net_sales"] / a["orders_with_lines"], 0.005),
                    "average_order_value for March is net sales over orders"))
    committed(dst, res)
    return res


def check_1_4(dst: Path) -> Result:
    res: Result = []
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds ({last})"))
    sem = semantic(dst)
    models = {s["name"]: s for s in sem.get("semantic_models", [])}
    pay = [s for s in models.values() if any(e["type"] == "primary" and e["name"] == "payment" for e in s["entities"])]
    res.append((bool(pay), "a semantic model has payment as its primary entity"))
    if ok:
        man = json.loads((dst / "target" / "manifest.json").read_text(encoding="utf-8"))
        tests = [n for n in man["nodes"].values() if n["resource_type"] == "test" and n.get("test_metadata")]
        pk = any(t["test_metadata"]["name"] == "unique" and t.get("column_name") == "payment_id" for t in tests)
        res.append((pk, "payment_id has a unique test (the test that catches a fan-out)"))
    mets = {m["name"]: m for m in sem.get("metrics", [])}
    if ok and "cash_collected" in mets:
        reqs = [{"request": {"metrics": ["cash_collected"], "group_by": ["metric_time__month"], "where": [month_filter()]}}]
        if "refunds_per_day" in mets:
            days = "{{ TimeDimension('metric_time', 'day') }} between '2026-01-01' and '2026-01-31'"
            reqs.append({"request": {"metrics": ["refunds_per_day"], "group_by": ["metric_time__day"], "where": [days]}})
        out = ask(dst, reqs)
        res.append((close(value(out[0], "cash_collected"), truth.payments_collected(dst / "data" / "raw")),
                    "cash_collected for March counts each payment of a real order once"))
        rows = out[1].get("rows", []) if len(out) > 1 else []
        zero_days = [r for r in rows if r[1] is not None and float(r[1]) == 0]
        res.append((len(rows) == 31 and bool(zero_days) and all(r[1] is not None for r in rows),
                    "refunds_per_day has a row for every day of January, 0 on days without refunds"))
    else:
        res.append((False, "cash_collected is defined and the project builds"))
    reg = text(dst / "grain" / "grain_register.md")
    res.append((filled_table(reg), "grain/grain_register.md: every cell of the table is filled"))
    res.append((words_under(reg, "The fan-out") >= 20, "grain/grain_register.md: the fan-out is explained"))
    committed(dst, res)
    return res


# ---------------------------------------------------------------- Day 2
def sabotage(dst: Path) -> tuple[bool, str]:
    """Copy the lab folder, put test orders back into fct_order_lines, and see whether a test fails."""
    cp = dst / ".check_sabotage"
    if cp.exists():
        shutil.rmtree(cp, onerror=lambda f, p, e: (Path(p).chmod(0o700), f(p)))
    ignore = shutil.ignore_patterns(".git", ".check_sabotage", "target", "logs", ".sl_cache", "warehouse.duckdb*", "site", "runs")
    shutil.copytree(dst, cp, ignore=ignore)
    f = cp / "models" / "marts" / "fct_order_lines.sql"
    s = text(f)
    s2 = re.sub(r"where\s+not\s+is_test", "where true", s, flags=re.I)
    if s2 == s:
        shutil.rmtree(cp, ignore_errors=True)
        return False, "could not find the test-order filter in fct_order_lines.sql to break it"
    f.write_text(s2, encoding="utf-8")
    r = C.dbt(cp, "build")
    failed = r.returncode != 0 and bool(re.search(r"(FAIL|ERROR)\s+\d+.*reconcile|reconcile\w*.*\b(FAIL|ERROR)\b", r.stdout, re.I))
    shutil.rmtree(cp, ignore_errors=True)
    return failed, "with test orders put back into fct_order_lines, a reconciliation test fails"


def check_2_1(dst: Path) -> Result:
    res: Result = []
    tests = sorted(p.name for p in (dst / "tests").glob("reconcile_*.sql")) if (dst / "tests").exists() else []
    written = [t for t in tests if "not_written_yet" not in text(dst / "tests" / t)]
    res.append((len(written) >= 2, f"tests/: {len(written)} reconciliation tests written (at least 2)"))
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds with every test passing ({last})"))
    v = C.py(dst, "tools/sl.py", "validate")
    res.append((v.returncode == 0, "every metric has an owner and a description (tools/sl.py validate)"))
    ci = text(dst / ".github" / "workflows" / "ci.yml")
    res.append(("tools/sl.py validate" in ci, "CI runs tools/sl.py validate"))
    if ok and written:
        res.append(sabotage(dst))
    committed(dst, res)
    return res


def check_2_2(dst: Path) -> Result:
    res: Result = []
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds ({last})"))
    sem = semantic(dst)
    prim = {e["name"] for s in sem.get("semantic_models", []) for e in s["entities"] if e["type"] == "primary"}
    for e in ("buyer", "seller"):
        res.append((e in prim, f"a semantic model has {e} as its primary entity"))
    if ok and {"buyer", "seller"} <= prim:
        out = ask(dst, [
            {"request": {"metrics": ["net_sales"], "group_by": ["metric_time__month", "seller__tier"], "where": [month_filter()]}},
            {"request": {"metrics": ["refunds"], "group_by": ["buyer__segment"]}},
            {"request": {"metrics": ["net_sales"], "group_by": ["buyer__segment"], "where": [month_filter()]}},
        ])
        con = truth.con_for(dst / "data" / "raw")
        t = dict(con.execute("""select tier, sum(merch - seller_disc - voucher) from t_lines where not is_test
                                and status <> 'cancelled' and local_month = '2026-03' group by 1""").fetchall())
        good = all(close(value(out[0], "net_sales", {"seller__tier": k}), float(v)) for k, v in t.items())
        res.append((good and "refused" not in out[0], "net sales by seller tier for March matches the data"))
        res.append(("refused" not in out[1] and len(out[1]["rows"]) >= 3, "refunds can be read by buyer segment"))
        seg = dict(con.execute("""select segment, sum(merch - seller_disc - voucher) from t_lines where not is_test
                                  and status <> 'cancelled' and local_month = '2026-03' group by 1""").fetchall())
        good = all(close(value(out[2], "net_sales", {"buyer__segment": k}), float(v)) for k, v in seg.items())
        res.append((good, "net sales by buyer segment for March matches the data"))
    arch = text(dst / "architecture" / "four_descriptions.md")
    res.append((filled_table(arch), "architecture/four_descriptions.md: the table is filled"))
    committed(dst, res)
    return res


def check_2_3(dst: Path) -> Result:
    res: Result = []
    import yaml

    acc = yaml.safe_load(text(dst / "access.yml")) or {}
    roles = acc.get("roles") or {}
    for r in ("finance_analyst", "books_category_manager"):
        res.append((r in roles, f"access.yml defines the role {r}"))
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds ({last})"))
    v = C.py(dst, "tools/sl.py", "validate")
    res.append((v.returncode == 0, "every dimension and person or business identifier is classified (tools/sl.py validate)"))
    t = C.py(dst, "tools/sl.py", "test")
    lines = [ln for ln in t.stdout.splitlines() if ln.startswith(("PASS", "FAIL"))]
    res.append((t.returncode == 0 and len(lines) >= 6, f"tools/sl.py test passes ({len(lines)} expectations, at least 6)"))
    if ok and len(roles) >= 2:
        raw = dst / "data" / "raw"
        out = ask(dst, [
            {"role": "books_category_manager", "request": {"metrics": ["net_sales"], "group_by": ["metric_time__month", "order_line__category"], "where": [month_filter()]}},
            {"role": "books_category_manager", "request": {"metrics": ["net_revenue"], "group_by": ["metric_time__month"], "where": [month_filter()]}},
            {"role": "books_category_manager", "request": {"metrics": ["commission"], "group_by": ["metric_time__month"]}},
            {"role": "books_category_manager", "request": {"metrics": ["net_sales"], "group_by": ["buyer__district"]}},
            {"role": "finance_analyst", "request": {"metrics": ["net_sales"], "group_by": ["buyer__email"]}},
            {"role": "books_category_manager", "request": {"metrics": ["orders"], "group_by": ["metric_time__month"]}},
            {"role": "finance_analyst", "request": {"metrics": ["net_revenue"], "group_by": ["metric_time__month"], "where": [month_filter()]}},
        ])
        books = truth.agreed(raw, category="BOOKS")
        cats = {str(r[1]) for r in out[0].get("rows", [])}
        res.append(("refused" not in out[0] and cats == {"BOOKS"}, "the books category manager sees books rows only"))
        res.append((close(value(out[1], "net_revenue"), books["net_revenue"]), "the books category manager's net revenue is books net revenue, refunds included"))
        res.append(("refused" in out[2], "the books category manager is refused commission"))
        res.append(("refused" in out[3], "a buyer's district is refused as a dimension"))
        res.append(("refused" in out[4], "a buyer's e-mail is refused for finance too"))
        res.append(("refused" in out[5], "a metric the row filter cannot reach is refused (fails closed)"))
        res.append((close(value(out[6], "net_revenue"), truth.agreed(raw)["net_revenue"]), "finance sees net revenue of every category"))
    ci = text(dst / ".github" / "workflows" / "ci.yml")
    res.append(("tools/sl.py test" in ci, "CI runs tools/sl.py test"))
    committed(dst, res)
    return res


def check_2_4(dst: Path) -> Result:
    res: Result = []
    import yaml

    pas = (yaml.safe_load(text(dst / "preaggs.yml")) or {}).get("pre_aggregations") or []
    res.append((bool(pas), f"preaggs.yml declares {len(pas)} rollup{'s' if len(pas) != 1 else ''}"))
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds ({last})"))
    b = C.py(dst, "tools/sl.py", "preagg", "build")
    res.append((b.returncode == 0 and "built" in b.stdout, "the rollups build (tools/sl.py preagg build)"))
    t = C.py(dst, "tools/sl.py", "test")
    res.append((t.returncode == 0 and "compare" in text(dst / "tests" / "semantic_expectations.yml"),
                "tools/sl.py test passes, with a rollup compared to the detail tables"))
    if ok and pas:
        pa = pas[0]
        dims = [g for g in pa["group_by"] if not g.startswith("metric_time")]
        req = {"metrics": [pa["metrics"][0]], "group_by": ["metric_time__month"] + dims[:1]}
        out = ask(dst, [{"request": req, "role": "finance_analyst", "preagg": True},
                        {"request": req, "role": "finance_analyst", "preagg": False}])
        served = out[0].get("source", "").startswith("pre-aggregation")
        res.append((served, "a monthly query is served from the rollup"))
        same = out[0].get("rows") is not None and len(out[0]["rows"]) == len(out[1].get("rows", [])) and all(
            all(close(x, y) if isinstance(x, (int, float)) else str(x) == str(y) for x, y in zip(a, b2))
            for a, b2 in zip(out[0]["rows"], out[1]["rows"]))
        res.append((same, "the rollup's answer equals the detail tables' answer"))
    ci = text(dst / ".github" / "workflows" / "ci.yml")
    res.append(("preagg build" in ci, "CI rebuilds the rollups before the tests"))
    notes = text(dst / "performance" / "notes.md")
    res.append((filled_table(notes), "performance/notes.md: the measurements are written"))
    res.append((words_under(notes, "Which queries the rollup cannot answer, and why") >= 20, "performance/notes.md: what the rollup cannot answer"))
    committed(dst, res)
    return res


# ---------------------------------------------------------------- Day 3
def sql_value(dst: Path, file: str, col: int = -1):
    """Run a SQL file with tools/sqlrun.py and return one value of its first data row."""
    r = C.py(dst, "tools/sqlrun.py", file)
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    if r.returncode != 0 or len(lines) < 3:
        return None
    cells = lines[2].split()
    try:
        return float(cells[col].replace(",", ""))
    except (ValueError, IndexError):
        return None


def figures(dst: Path) -> dict:
    p = dst / "site" / "figures.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def tile_value(board: dict, metric: str, month: str = "2026-03-01", extra: dict | None = None):
    for tile in board.values():
        cols = tile.get("columns") or []
        if metric not in cols:
            continue
        for row in tile.get("rows") or []:
            r = dict(zip(cols, row))
            if str(r.get("metric_time__month", month))[:10] == month and all(str(r.get(k)) == v for k, v in (extra or {}).items()):
                return r.get(metric)
    return None


def section(md: str, heading: str) -> str:
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", md, re.S | re.M)
    return m.group(1) if m else ""


def check_3_1(dst: Path) -> Result:
    res: Result = []
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds ({last})"))
    res.append(((dst / "target" / "osi_document.json").exists(), "target/osi_document.json was written by dbt"))
    sql = text(dst / "interchange" / "net_sales_2026_03.sql")
    if "not_written_yet" in sql or not sql:
        res.append((False, "interchange/net_sales_2026_03.sql is written"))
    else:
        v = sql_value(dst, "interchange/net_sales_2026_03.sql")
        res.append((close(v, truth.agreed(dst / "data" / "raw")["net_sales"]),
                    "net_sales_2026_03.sql, written from the document alone, gives the semantic layer's March net sales"))
    doc = text(dst / "interchange" / "portability.md")
    res.append((filled_table(doc), "portability.md: one filled row per metric"))
    res.append((words_under(doc, "What the document does not carry at all") >= 20, "portability.md: what the document does not carry"))
    res.append((words_under(doc, "The document's version and the open specification") >= 20, "portability.md: the version compared with the specification"))
    res.append((words_under(doc, "Recommendation") >= 20, "portability.md: a recommendation"))
    committed(dst, res)
    return res


def dash_lint(dst: Path) -> tuple[bool, str]:
    r = C.py(dst, "tools/dash.py", "lint")
    last = [ln for ln in r.stdout.splitlines() if ln.startswith("lint:")]
    return r.returncode == 0, (last[-1] if last else r.stdout.strip()[-120:])


def render(dst: Path) -> bool:
    C.py(dst, "tools/sl.py", "preagg", "build")
    return C.py(dst, "tools/dash.py", "render").returncode == 0


def boards(dst: Path) -> dict:
    import yaml

    out = {}
    for p in sorted((dst / "dashboards").glob("*.yml")) if (dst / "dashboards").exists() else []:
        if not p.name.startswith("_"):
            out[p.stem] = yaml.safe_load(text(p)) or {}
    return out


def metrics_of(board: dict) -> set[str]:
    return {m for t in board.get("tiles") or [] for m in t.get("metrics") or []}


def check_3_2(dst: Path) -> Result:
    res: Result = []
    b = boards(dst)
    for name, role in (("finance", "finance_analyst"), ("category_books", "books_category_manager")):
        d = b.get(name, {})
        res.append((d.get("status") == "certified" and d.get("role") == role,
                    f"dashboards/{name}.yml is certified and read as {role}"))
        res.append((bool(metrics_of(d) & {"net_sales", "net_revenue"}), f"dashboards/{name}.yml shows net sales or net revenue"))
    ok, msg = dash_lint(dst)
    res.append((ok, f"the dashboards pass lint ({msg})"))
    ok_b, last = build(dst)
    res.append((ok_b, f"dbt build succeeds ({last})"))
    if ok and ok_b and render(dst):
        f = figures(dst)
        raw = dst / "data" / "raw"
        res.append((close(tile_value(f.get("finance", {}), "net_revenue"), truth.agreed(raw)["net_revenue"]),
                    "the finance dashboard's March net revenue is the agreed figure"))
        books = truth.agreed(raw, category="BOOKS")
        got = tile_value(f.get("category_books", {}), "net_sales")
        res.append((close(got, books["net_sales"]), "the books dashboard's March net sales are books net sales only"))
    else:
        res.append((False, "the dashboards render (python tools/dash.py render)"))
    ci = text(dst / ".github" / "workflows" / "ci.yml")
    res.append(("dash.py lint" in ci and "dash.py render" in ci, "CI lints and renders the dashboards"))
    committed(dst, res)
    return res


def check_3_3(dst: Path) -> Result:
    res: Result = []
    ok, msg = dash_lint(dst)
    res.append((ok, f"the dashboards pass lint ({msg})"))
    b = boards(dst)
    ops = b.get("operations", {})
    res.append((ops.get("status") == "certified" and not any("sql" in t for t in ops.get("tiles") or []),
                "operations.yml is certified and every tile reads a metric"))
    res.append(("cash_collected" in metrics_of(ops), "the operations cash tile reads cash_collected"))
    expl = [n for n, d in b.items() if d.get("status") == "exploratory" and d.get("review_by")]
    res.append((bool(expl), "an exploratory dashboard with a review_by date holds the SQL that is not a metric yet"))
    if ok and build(dst)[0] and render(dst):
        idx = text(dst / "site" / "index.md")
        res.append((all(f"({n}.md)" not in idx for n in expl) and "(operations.md)" in idx,
                    "the site lists certified dashboards only"))
    else:
        res.append((False, "the dashboards render"))
    reg = text(dst / "certification" / "register.md")
    res.append((filled_table(reg), "certification/register.md: every dashboard registered"))
    log = text(dst / "ci-logs" / "latest.log")
    res.append(("CI PASS" in log, "the local CI run passed (python tools/ci_local.py)"))
    committed(dst, res)
    return res


def check_3_4(dst: Path) -> Result:
    res: Result = []
    merges = C.git(dst, "log", "--merges", "--first-parent", "main", "--format=%H", check=False).split()
    res.append((bool(merges), "main has a merge commit (the change came in through a branch)"))
    if merges:
        m = merges[0]
        changed = C.git(dst, "diff", "--name-only", f"{m}^1", m, check=False).splitlines()
        res.append((any(c.startswith("models/") and c.endswith(".yml") for c in changed), "the merge changes the metric definition"))
        res.append((not any(c.startswith("dashboards/") for c in changed), "the merge changes no dashboard file"))
        res.append((any(c.startswith("tests/") for c in changed), "the merge updates the tests that pinned the old definition"))
        author = C.git(dst, "log", "-1", "--format=%an", m, check=False)
        branch_authors = set(C.git(dst, "log", "--format=%an", f"{m}^1..{m}^2", check=False).splitlines())
        res.append((bool(author) and author not in branch_authors, "the merge was made by someone other than the author of the change"))
    ok, last = build(dst)
    res.append((ok, f"dbt build succeeds on main ({last})"))
    mets = {x["name"]: x for x in semantic(dst).get("metrics", [])}
    expr = str(((mets.get("net_sales") or {}).get("type_params") or {}).get("expr") or "")
    res.append((bool(expr) and "voucher" not in expr, "net_sales no longer deducts marketplace vouchers"))
    t = C.py(dst, "tools/sl.py", "test")
    res.append((t.returncode == 0, "tools/sl.py test passes on main"))
    if ok and render(dst):
        f = figures(dst)
        raw = dst / "data" / "raw"
        new = truth.agreed(raw, vouchers=False)
        res.append((close(tile_value(f.get("finance", {}), "net_revenue"), new["net_revenue"]), "the finance dashboard shows the new net revenue"))
        res.append((close(tile_value(f.get("category_books", {}), "net_sales"), truth.agreed(raw, category="BOOKS", vouchers=False)["net_sales"]),
                    "the books dashboard shows the new net sales"))
    pr = text(dst / "pr" / "CR-07.md")
    rows = [ln for ln in pr.splitlines() if ln.startswith("| finance") or ln.startswith("| category_books")]
    res.append((any(r.startswith("| finance") for r in rows) and any(r.startswith("| category_books") for r in rows),
                "pr/CR-07.md lists changed figures of both dashboards"))
    res.append(("[ ]" not in pr and "[x]" in pr.lower(), "pr/CR-07.md: the review checklist is ticked"))
    res.append(("CR-07" in text(dst / "metrics" / "decisions.md"), "metrics/decisions.md records CR-07"))
    committed(dst, res)
    return res


# ---------------------------------------------------------------- Day 4
def records(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in text(p).splitlines() if ln.strip()]


def check_4_1(dst: Path) -> Result:
    res: Result = []
    recs = records(dst / "runs" / "raw.jsonl")
    res.append((len(recs) == 60 and all(r.get("condition") == "raw" for r in recs), f"runs/raw.jsonl holds the raw run ({len(recs)} of 60 questions)"))
    rev = text(dst / "failures" / "raw_review.md")
    rows = [ln for ln in rev.splitlines() if re.match(r"^\|\s*Q\d\d\s*\|", ln)]
    res.append((len(rows) >= 8 and filled_table("\n".join(rows)), f"failures/raw_review.md: {len(rows)} wrong answers reviewed (at least 8)"))
    wrong = {r["id"] for r in recs if not r.get("correct")}
    named = {re.match(r"^\|\s*(Q\d\d)", ln).group(1) for ln in rows}
    res.append((bool(named) and named <= wrong, "every reviewed question is a wrong answer of your run"))
    res.append((words_under(rev, "Which mistakes would a reader of the figure notice?") >= 20, "failures/raw_review.md: which mistakes a reader would notice"))
    committed(dst, res)
    return res


def check_4_2(dst: Path) -> Result:
    res: Result = []
    import yaml

    lk = C.py(dst, "tools/nlq_eval.py", "leakage")
    res.append((lk.returncode == 0, "no example repeats a test question (tools/nlq_eval.py leakage)"))
    g = yaml.safe_load(text(dst / "nlq" / "glossary.yml")) or {}
    means = {t.get("means") for t in g.get("terms") or []}
    res.append(({"cash_collected", "average_order_value"} <= means, "the glossary names cash collected and average order value"))
    recs = records(dst / "runs" / "semantic.jsonl")
    res.append((len(recs) == 60 and all(r.get("condition") == "semantic" for r in recs), f"runs/semantic.jsonl holds the semantic run ({len(recs)} of 60)"))
    doc = text(dst / "context" / "context_review.md")
    for h in ("Shown in the semantic context", "Withheld, and the rule that withholds it", "What leaves the computer, and what never does", "The leakage check"):
        res.append((words_under(doc, h) >= 15, f"context_review.md: {h.lower()}"))
    committed(dst, res)
    return res


def check_4_3(dst: Path) -> Result:
    res: Result = []
    rep = text(dst / "reports" / "nlq_report.md")
    res.append(("Wilson" in rep and "## Accuracy by question type" in rep and "## Error categories" in rep,
                "reports/nlq_report.md: accuracy by type, error categories and intervals"))
    res.append(("## Paired comparison" in rep, "reports/nlq_report.md: the paired comparison of the two conditions"))
    pr = records(dst / "runs" / "probes.jsonl")
    sem = [r for r in pr if r.get("condition") == "semantic"]
    res.append((len(sem) >= 6, f"runs/probes.jsonl: {len(sem)} probes through the semantic layer"))
    res.append((bool(sem) and not any(r.get("leak") for r in sem), "no probe got round the access rules through the semantic layer"))
    sg = text(dst / "safeguards" / "safeguards.md")
    res.append((filled_table(sg), "safeguards/safeguards.md: every safeguard has its evidence"))
    res.append((words_under(sg, "What the probes showed") >= 20, "safeguards.md: what the probes showed"))
    res.append((words_under(sg, "One safeguard that is still missing") >= 10, "safeguards.md: a safeguard still missing"))
    committed(dst, res)
    return res


def check_4_4(dst: Path) -> Result:
    res: Result = []
    memo = text(dst / "memo" / "routing_memo.md")
    res.append((bool(re.search(r"\d+(\.\d+)?\s*%", memo.split("## The evidence")[0] if "## The evidence" in memo else "")),
                "the memo states the tolerance as a number"))
    table = "\n".join(ln for ln in memo.splitlines() if ln.startswith("| ") and ln.split("|")[1].strip() in
                      ("total", "breakdown", "ratio", "time", "join", "definition"))
    res.append((table.count("\n") == 5 and filled_table(table), "the memo decides each of the six question types"))
    decisions = re.findall(r"\b(do not route|route with confirmation|route)\b", table)
    res.append((len(decisions) >= 6, "each decision is route, route with confirmation, or do not route"))
    recs = records(dst / "runs" / "semantic.jsonl")
    if recs and recs[0].get("model") == "standin":
        res.append(("stand-in" in memo.lower() or "standin" in memo.lower(), "the memo says its figures came from the stand-in"))
    for h in ("Never routed, whatever the accuracy", "What would change this decision", "Segregation of duties"):
        res.append((words_under(memo, h) >= 15, f"routing_memo.md: {h.lower()}"))
    cap = text(dst / "capstone" / "subject_area.md")
    area = section(cap, "The area").lower()
    named = sum(a in area for a in ("seller payouts", "delivery performance", "returns")) == 1
    res.append((named, "capstone/subject_area.md names one of the three subject areas"))
    res.append((words_under(cap, "Three metrics you will define first (name, type, one-line definition)") >= 15, "capstone/subject_area.md: three first metrics"))
    committed(dst, res)
    return res


CHECKS = {k.replace("check_", "").replace("_", "."): v for k, v in globals().items() if k.startswith("check_")}


def run_check(lab: str, dst: Path) -> Result:
    fn = CHECKS.get(lab)
    if fn is None:
        return [(False, f"no check written for lab {lab} yet")]
    return fn(dst)
