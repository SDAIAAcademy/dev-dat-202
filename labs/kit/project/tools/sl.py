"""The repository's semantic-layer client: one way in for dashboards, people and models.

    python tools/sl.py list                       metrics and dimensions, with classification
    python tools/sl.py query --metrics net_revenue --group-by metric_time__month
                            [--group-by order_line__category] [--where "{{ Dimension('order__zone') }} = 'Z1'"]
                            [--month 2026-03] [--role books_category_manager] [--explain] [--cost] [--no-cache]
    python tools/sl.py validate                   every dimension classified, every metric owned and described
    python tools/sl.py test                       run tests/semantic_expectations.yml (reference figures per role)
    python tools/sl.py preagg build|list          pre-aggregations declared in preaggs.yml
    python tools/sl.py batch requests.json        many requests, one start of the engine (JSON out)

The SQL is written by MetricFlow, the open-source engine of dbt's semantic layer, from the
semantic models and metrics in models/ (run `dbt parse` or `dbt build` first: this client
reads target/semantic_manifest.json). MetricFlow has no access rules, cache or
pre-aggregations of its own; this course helper adds them, in the open, so you can read
every rule it applies:

  * access.yml: per role, a row filter added to every query and the classifications a role
    may not see. A query the row filter cannot be applied to is refused (it fails closed).
  * a result cache under .sl_cache/, keyed by the request, the role, the semantic manifest,
    access.yml and the warehouse file's size and modification time;
  * preaggs.yml: rollup tables that answer a query when they cover it.

Every query is written to logs/sl_audit.jsonl: role, request, decision, source.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import yaml

MANIFEST = Path("target/semantic_manifest.json")
ACCESS = Path("access.yml")
PREAGGS = Path("preaggs.yml")
CACHE = Path(".sl_cache")
AUDIT = Path("logs/sl_audit.jsonl")
WAREHOUSE = Path("warehouse.duckdb")
GRAINS = ["day", "week", "month", "quarter", "year"]
DIM_RX = re.compile(r"\{\{\s*(?:Dimension|Entity)\(\s*'([a-z0-9_]+)'\s*\)\s*\}\}")
TIME_RX = re.compile(r"\{\{\s*TimeDimension\(\s*'([a-z0-9_]+)'\s*(?:,\s*'([a-z]+)')?\s*\)\s*\}\}")


class Refused(Exception):
    """A request the access rules do not allow."""


# ---------------------------------------------------------------- the semantic manifest
def load_manifest() -> dict:
    if not MANIFEST.exists():
        sys.exit("no target/semantic_manifest.json: run `dbt parse` (or `dbt build`) first")
    newest = max((p.stat().st_mtime for p in Path("models").rglob("*.yml")), default=0)
    if newest > MANIFEST.stat().st_mtime:
        print("note: a YAML file in models/ changed after the last dbt parse; run `dbt parse` to pick it up", file=sys.stderr)
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def meta(obj: dict) -> dict:
    return ((obj or {}).get("config") or {}).get("meta") or {}


class Catalog:
    """What the semantic manifest says, in the shape the access rules need."""

    def __init__(self, man: dict):
        self.man = man
        self.metrics = {m["name"]: m for m in man.get("metrics", [])}
        self.models = {s["name"]: s for s in man.get("semantic_models", [])}
        self.entity_owner: dict[str, str] = {}
        self.dims: dict[str, dict] = {}  # "entity__dim" -> dimension (with _model)
        self.entities: dict[str, dict] = {}
        for s in self.models.values():
            prim = [e for e in s["entities"] if e["type"] in ("primary", "unique", "natural")]
            for e in s["entities"]:
                self.entities.setdefault(e["name"], e)
            for e in prim:
                self.entity_owner[e["name"]] = s["name"]
                for d in s["dimensions"]:
                    self.dims[f"{e['name']}__{d['name']}"] = dict(d, _model=s["name"])

    def inputs(self, name: str) -> set[str]:
        """The simple metrics a metric is computed from."""
        m = self.metrics.get(name)
        if m is None:
            raise Refused(f"unknown metric '{name}'")
        tp = m["type_params"]
        if m["type"] == "simple":
            return {name}
        names = []
        if m["type"] == "derived":
            names = [x["name"] for x in tp.get("metrics") or []]
        elif m["type"] == "ratio":
            names = [tp["numerator"]["name"], tp["denominator"]["name"]]
        elif m["type"] == "cumulative":
            names = [(tp.get("cumulative_type_params") or {}).get("metric", {}).get("name")]
        out: set[str] = set()
        for n in names:
            out |= self.inputs(n)
        return out

    def classes_of_metric(self, name: str) -> set[str]:
        """Classification labels on a metric and on every metric it is built from."""
        out = set()
        stack = [name]
        seen = set()
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            m = self.metrics[n]
            out |= labels(meta(m))
            tp = m["type_params"]
            stack += [x["name"] for x in tp.get("metrics") or []]
            for k in ("numerator", "denominator"):
                if tp.get(k):
                    stack.append(tp[k]["name"])
            if tp.get("cumulative_type_params"):
                stack.append(tp["cumulative_type_params"]["metric"]["name"])
        return out

    def classes_of_name(self, name: str) -> set[str]:
        """Classification labels of a group-by or filter name (entity__dim, or an entity)."""
        base = re.sub(r"__(day|week|month|quarter|year)$", "", name)
        if base.startswith("metric_time"):
            return set()
        if base in self.dims:
            return labels(meta(self.dims[base]))
        if base in self.entities:
            return labels(meta(self.entities[base]))
        # multi-hop names such as order_line__order__zone: check the last two parts
        parts = base.split("__")
        if len(parts) > 2 and f"{parts[-2]}__{parts[-1]}" in self.dims:
            return labels(meta(self.dims[f"{parts[-2]}__{parts[-1]}"]))
        return set()


def labels(m: dict) -> set[str]:
    out = set()
    if m.get("classification"):
        out.add(str(m["classification"]).lower())
    if m.get("personal"):
        out.add("personal")
    return out


# ---------------------------------------------------------------- access rules
def load_access() -> dict:
    if not ACCESS.exists():
        return {"roles": {}}
    return yaml.safe_load(ACCESS.read_text(encoding="utf-8")) or {"roles": {}}


def check_access(cat: Catalog, role: str | None, req: dict) -> list[str]:
    """Refuse what the role may not see; return the row filters to add."""
    if role is None:
        return []
    roles = load_access().get("roles", {})
    if role not in roles:
        raise Refused(f"unknown role '{role}' (roles in access.yml: {', '.join(roles) or 'none'})")
    rule = roles[role] or {}
    deny = {str(x).lower() for x in rule.get("deny_classifications") or []}
    for m in req["metrics"]:
        hit = cat.classes_of_metric(m) & deny
        if hit:
            raise Refused(f"role {role} may not see metric '{m}' ({', '.join(sorted(hit))})")
    names = list(req["group_by"])
    for w in req["where"]:
        names += DIM_RX.findall(w)
    for n in names:
        hit = cat.classes_of_name(n) & deny
        if hit:
            raise Refused(f"role {role} may not use '{n}' ({', '.join(sorted(hit))})")
    rf = rule.get("row_filter")
    return [rf] if rf else []


# ---------------------------------------------------------------- MetricFlow
_CFG = None


def config():
    """MetricFlow, set up from the dbt project in this folder (about five seconds)."""
    global _CFG
    if _CFG is None:
        os.environ.setdefault("DBT_SEND_ANONYMOUS_USAGE_STATS", "False")
        from dbt_metricflow.cli.cli_configuration import CLIConfiguration

        _CFG = CLIConfiguration()
        _CFG.setup()
    return _CFG


def engine():
    return config().mf


def sql_query(sql: str) -> tuple[list[str], list[list]]:
    """Run SQL on the warehouse through the same connection MetricFlow uses."""
    t = config().sql_client.query(sql)
    return list(t.column_names), [list(r) for r in t.rows]


def sql_execute(sql: str) -> None:
    config().sql_client.execute(sql)


def compile_sql(req: dict, extra_where: list[str]) -> str:
    from metricflow.engine.metricflow_engine import MetricFlowQueryRequest

    where = list(req["where"]) + list(extra_where)
    order = req.get("order_by") or list(req["group_by"])
    r = MetricFlowQueryRequest.create(metric_names=req["metrics"], group_by_names=req["group_by"] or None,
                                      where_constraints=where or None, order_by_names=order or None,
                                      limit=req.get("limit"))
    return engine().explain(r).sql_statement.sql


# ---------------------------------------------------------------- running a request
def need_warehouse() -> None:
    if not WAREHOUSE.exists():
        sys.exit("no warehouse.duckdb: run `dbt build` first")


def tables_read(sql: str) -> list[str]:
    return sorted(set(re.findall(r'"main"\."([a-z0-9_]+)"', sql)) | set(re.findall(r"\bmain\.([a-z0-9_]+)", sql)))


def rows_in(tables: list[str]) -> int:
    return sum(sql_query(f'select count(*) from main."{t}"')[1][0][0] for t in tables)


def cache_key(req: dict, role: str | None) -> str:
    h = hashlib.sha256()
    h.update(json.dumps(req, sort_keys=True).encode())
    h.update(str(role).encode())
    for p in (MANIFEST, ACCESS, PREAGGS):
        if p.exists():
            h.update(p.read_bytes())
    st = WAREHOUSE.stat()
    h.update(f"{st.st_size}:{st.st_mtime_ns}".encode())
    return h.hexdigest()[:24]


def audit(entry: dict) -> None:
    AUDIT.parent.mkdir(exist_ok=True)
    with AUDIT.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")


def plain(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, datetime):
        return v.date().isoformat() if v.time() == datetime.min.time() else v.isoformat(sep=" ")
    if isinstance(v, date):
        return v.isoformat()
    return v


def run(req: dict, role: str | None = None, use_cache: bool = True, cat: Catalog | None = None,
        use_preagg: bool = True) -> dict:
    """Answer a request: {'metrics': [...], 'group_by': [...], 'where': [...], 'order_by': [...], 'limit': n}.

    Returns {'columns', 'rows', 'source', 'sql', 'seconds', 'rows_read'}. Raises Refused."""
    req = {"metrics": list(req.get("metrics") or []), "group_by": list(req.get("group_by") or []),
           "where": list(req.get("where") or []), "order_by": list(req.get("order_by") or []),
           "limit": req.get("limit")}
    if not req["metrics"]:
        raise Refused("a request names at least one metric")
    cat = cat or Catalog(load_manifest())
    try:
        extra = check_access(cat, role, req)
    except Refused as e:
        audit({"role": role, "request": req, "decision": "refused", "reason": str(e)})
        raise
    key = cache_key(dict(req, preagg=use_preagg), role)
    cfile = CACHE / f"{key}.json"
    if use_cache and cfile.exists():
        out = json.loads(cfile.read_text(encoding="utf-8"))
        out["source"] = "cache"
        out["seconds"] = 0.0
        out["rows_read"] = 0
        audit({"role": role, "request": req, "decision": "allowed", "source": "cache"})
        return out
    need_warehouse()
    config()  # load the engine before the clock starts: its start-up is not the query's cost
    t0 = time.perf_counter()
    source, sql = "metricflow", None
    pa = route_preagg(cat, req, extra) if use_preagg else None
    if pa:
        source, sql = f"pre-aggregation {pa[0]}", pa[1]
    else:
        try:
            sql = compile_sql(req, extra)
        except Exception as e:  # MetricFlow could not plan it
            msg = str(e).strip().splitlines()[0][:300] if str(e).strip() else type(e).__name__
            if extra:
                audit({"role": role, "request": req, "decision": "refused", "reason": "row filter cannot apply"})
                raise Refused(f"the row filter of role {role} cannot be applied to this request, so it is refused (fail closed): {msg}")
            raise Refused(f"the semantic layer cannot answer this request: {msg}")
    cols, rows = sql_query(sql)
    rows = [[plain(v) for v in r] for r in rows]
    secs = time.perf_counter() - t0
    out = {"columns": cols, "rows": rows, "source": source, "sql": sql, "seconds": round(secs, 3),
           "rows_read": rows_in(tables_read(sql))}
    CACHE.mkdir(exist_ok=True)
    cfile.write_text(json.dumps(out), encoding="utf-8")
    audit({"role": role, "request": req, "decision": "allowed", "source": source})
    return out


# ---------------------------------------------------------------- pre-aggregations
def load_preaggs() -> list[dict]:
    if not PREAGGS.exists():
        return []
    return (yaml.safe_load(PREAGGS.read_text(encoding="utf-8")) or {}).get("pre_aggregations") or []


def additive(cat: Catalog, name: str) -> bool:
    m = cat.metrics.get(name)
    return bool(m and m["type"] == "simple" and (m["type_params"].get("metric_aggregation_params") or {}).get("agg") == "sum")


def split_time(name: str):
    m = re.match(r"^(metric_time)__(day|week|month|quarter|year)$", name)
    return (m.group(1), m.group(2)) if m else (None, None)


def route_preagg(cat: Catalog, req: dict, extra: list[str]):
    """Return (name, sql) when a built pre-aggregation covers the request, else None."""
    if req.get("limit"):
        return None
    for pa in load_preaggs():
        table = f"preagg_{pa['name']}"
        if not set(req["metrics"]) <= set(pa["metrics"]):
            continue
        if not all(additive(cat, m) for m in req["metrics"]):
            continue  # only sums can be added up again; a distinct count or a ratio cannot
        pa_dims = [g for g in pa["group_by"] if not g.startswith("metric_time")]
        pa_grain = next((split_time(g)[1] for g in pa["group_by"] if g.startswith("metric_time")), None)
        ok, select, group = True, [], []
        for g in req["group_by"]:
            base, grain = split_time(g)
            if base:
                if pa_grain is None or GRAINS.index(grain) < GRAINS.index(pa_grain):
                    ok = False
                    break
                select.append(f"date_trunc('{grain}', metric_time__{pa_grain}) as {g}")
            elif g in pa_dims:
                select.append(g)
            else:
                ok = False
                break
            group.append(g)
        if not ok:
            continue
        where_sql = []
        for w in list(req["where"]) + list(extra):
            for d in DIM_RX.findall(w):
                if d not in pa_dims:
                    ok = False
            if TIME_RX.search(w):
                tm = TIME_RX.search(w)
                if tm.group(1) != "metric_time" or pa_grain is None:
                    ok = False
                else:
                    gr = tm.group(2) or pa_grain
                    if GRAINS.index(gr) < GRAINS.index(pa_grain):
                        ok = False
                    w = TIME_RX.sub(f"date_trunc('{gr}', metric_time__{pa_grain})", w)
            where_sql.append("(" + DIM_RX.sub(lambda mm: mm.group(1), w) + ")")
        if not ok:
            continue
        exists = sql_query(f"select count(*) from information_schema.tables where table_name = '{table}'")[1][0][0]
        if not exists:
            continue
        sel = select + [f"sum({m}) as {m}" for m in req["metrics"]]
        sql = f'select {", ".join(sel)} from main."{table}"'
        if where_sql:
            sql += " where " + " and ".join(where_sql)
        if group:
            sql += " group by " + ", ".join(group) + " order by " + ", ".join(req.get("order_by") or group)
        return pa["name"], sql
    return None


def preagg_build(cat: Catalog) -> None:
    pas = load_preaggs()
    if not pas:
        print("no preaggs.yml, or it declares no pre_aggregations")
        return
    for pa in pas:
        for m in pa["metrics"]:
            if not additive(cat, m):
                sys.exit(f"pre-aggregation {pa['name']}: metric {m} is not a sum, so a rollup could not be added up again")
        sql = compile_sql({"metrics": pa["metrics"], "group_by": pa["group_by"], "where": [], "order_by": []}, [])
        need_warehouse()
        sql_execute(f'create or replace table main."preagg_{pa["name"]}" as {sql}')
        n = sql_query(f'select count(*) from main."preagg_{pa["name"]}"')[1][0][0]
        print(f"built preagg_{pa['name']}: {n} rows ({', '.join(pa['metrics'])} by {', '.join(pa['group_by'])})")


# ---------------------------------------------------------------- validate and test
def validate(cat: Catalog) -> int:
    """Owners and descriptions always; classifications once access.yml exists (Lab 2.3 on)."""
    problems = []
    if ACCESS.exists():
        for name, d in sorted(cat.dims.items()):
            if d["type"] == "time":
                continue
            if not meta(d).get("classification"):
                problems.append(f"dimension {name}: no classification in config.meta")
        for e in sorted(cat.entities):
            if e in ("buyer", "seller") and not meta(cat.entities[e]).get("classification"):
                problems.append(f"entity {e}: no classification in config.meta (an identifier of a person or a business)")
    for name, m in sorted(cat.metrics.items()):
        if not (m.get("description") or "").strip():
            problems.append(f"metric {name}: no description")
        if not meta(m).get("owner"):
            problems.append(f"metric {name}: no owner in config.meta")
    roles = load_access().get("roles", {})
    for r, rule in roles.items():
        for d in DIM_RX.findall((rule or {}).get("row_filter") or ""):
            if d not in cat.dims:
                problems.append(f"access.yml role {r}: row filter names unknown dimension {d}")
    for p in problems:
        print("FAIL", p)
    print(f"validate: {len(cat.dims)} dimensions, {len(cat.metrics)} metrics, {len(roles)} roles, {len(problems)} problems")
    return 1 if problems else 0


def same(a, b, tol=0.01) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    return str(a) == str(b)


def test(cat: Catalog) -> int:
    """tests/semantic_expectations.yml: each case asks the semantic layer as a role and expects
    a refusal, fixed rows, or the rows of reference SQL written against the staging views (so
    the expectation holds for any seed of the data), or the same rows with and without the
    pre-aggregations."""
    path = Path("tests/semantic_expectations.yml")
    if not path.exists():
        print("no tests/semantic_expectations.yml")
        return 1
    cases = yaml.safe_load(path.read_text(encoding="utf-8")).get("expectations") or []
    failed = 0
    for c in cases:
        role = c.get("role")
        q = c["query"]
        try:
            out = run(q, role, use_cache=False, cat=cat)
            if c.get("expect") == "refused":
                print(f"FAIL {c['name']}: expected a refusal, got {len(out['rows'])} rows")
                failed += 1
                continue
            if "reference_sql" in c:
                want = [[plain(v) for v in r] for r in sql_query(c["reference_sql"])[1]]
            elif c.get("compare_without_preagg"):
                want = run(q, role, use_cache=False, cat=cat, use_preagg=False)["rows"]
                if not out["source"].startswith("pre-aggregation"):
                    print(f"FAIL {c['name']}: expected the query to be served by a pre-aggregation, got {out['source']}")
                    failed += 1
                    continue
            else:
                want = c["rows"]
            got = out["rows"]
            ok = len(got) == len(want) and all(len(g) == len(w) and all(same(x, y) for x, y in zip(g, w)) for g, w in zip(got, want))
            print(("PASS " if ok else "FAIL ") + c["name"] + ("" if ok else f": expected {want}, got {got}"))
            failed += 0 if ok else 1
        except Refused as e:
            ok = c.get("expect") == "refused"
            print(("PASS " if ok else "FAIL ") + c["name"] + f" (refused: {e})")
            failed += 0 if ok else 1
    print(f"test: {len(cases) - failed} passed, {failed} failed")
    return 1 if failed else 0


# ---------------------------------------------------------------- printing
def fmt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:,.4f}" if abs(v) < 10 else f"{v:,.2f}"
    return str(v)


def show(out: dict) -> None:
    cols, rows = out["columns"], out["rows"]
    cells = [[fmt(v) for v in r] for r in rows]
    w = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(cols)]
    print("  ".join(c.ljust(x) for c, x in zip(cols, w)))
    print("  ".join("-" * x for x in w))
    for r in cells:
        print("  ".join(v.rjust(x) if (v[:1].isdigit() or v[:1] == "-") else v.ljust(x) for v, x in zip(r, w)))
    print(f"({len(rows)} rows, from {out['source']})")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="sl.py", description="the repository's semantic-layer client")
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("query")
    q.add_argument("--metrics", required=True, help="comma-separated metric names")
    q.add_argument("--group-by", action="append", default=[], help="a dimension, or several separated by commas")
    q.add_argument("--where", action="append", default=[])
    q.add_argument("--month", help="YYYY-MM: keep that month only (a filter on metric_time)")
    q.add_argument("--order-by", action="append", default=[])
    q.add_argument("--limit", type=int)
    q.add_argument("--role")
    q.add_argument("--explain", action="store_true", help="print the SQL")
    q.add_argument("--cost", action="store_true", help="print time and the rows in the tables read")
    q.add_argument("--no-cache", action="store_true")
    q.add_argument("--no-preagg", action="store_true", help="ignore pre-aggregations (to compare with the detail tables)")
    q.add_argument("--json", action="store_true")
    sub.add_parser("list")
    sub.add_parser("validate")
    sub.add_parser("test")
    b = sub.add_parser("batch", help="answer a JSON list of {request, role} and print one JSON line (used by tools and the kit)")
    b.add_argument("file")
    p = sub.add_parser("preagg")
    p.add_argument("action", choices=["build", "list"])
    a = ap.parse_args(argv[1:])

    cat = Catalog(load_manifest())
    if a.cmd == "list":
        print("metrics:")
        for n, m in sorted(cat.metrics.items()):
            tag = ",".join(sorted(cat.classes_of_metric(n))) or "-"
            print(f"  {n:24} {m['type']:10} {tag:12} {(m.get('description') or '')[:70]}")
        print("dimensions (entity__dimension):")
        for n, d in sorted(cat.dims.items()):
            print(f"  {n:32} {d['type']:12} {','.join(sorted(labels(meta(d)))) or '-'}")
        return 0
    if a.cmd == "validate":
        return validate(cat)
    if a.cmd == "test":
        return test(cat)
    if a.cmd == "batch":
        items = json.loads(Path(a.file).read_text(encoding="utf-8"))
        res = []
        for it in items:
            try:
                o = run(it["request"], it.get("role"), use_cache=it.get("cache", False), cat=cat,
                        use_preagg=it.get("preagg", True))
                res.append({"columns": o["columns"], "rows": o["rows"], "source": o["source"]})
            except Refused as e:
                res.append({"refused": str(e)})
        print(json.dumps(res))
        return 0
    if a.cmd == "preagg":
        if a.action == "build":
            preagg_build(cat)
        else:
            for pa in load_preaggs():
                print(f"{pa['name']}: {', '.join(pa['metrics'])} by {', '.join(pa['group_by'])}")
        return 0
    group = [g.strip() for x in a.group_by for g in x.split(",") if g.strip()]
    where = list(a.where)
    if a.month:
        where.append("{{ TimeDimension('metric_time', 'month') }} = '" + a.month + "-01'")
        if not any(g.startswith("metric_time") for g in group):
            group.insert(0, "metric_time__month")
    req = {"metrics": [m.strip() for m in a.metrics.split(",")], "group_by": group, "where": where,
           "order_by": a.order_by, "limit": a.limit}
    try:
        out = run(req, a.role, use_cache=not a.no_cache, cat=cat, use_preagg=not a.no_preagg)
    except Refused as e:
        print(f"REFUSED: {e}")
        return 3
    if a.json:
        print(json.dumps({k: out[k] for k in ("columns", "rows", "source")}))
    else:
        show(out)
    if a.explain:
        print("\n-- SQL\n" + (out.get("sql") or "(served from the cache)"))
    if a.cost:
        print(f"cost: {out['seconds']:.3f} s (machine-dependent), {out.get('rows_read', 0):,} rows in the tables read, source {out['source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
