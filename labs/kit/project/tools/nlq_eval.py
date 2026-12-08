"""Measure natural-language querying with and without the semantic layer.

    python tools/nlq_eval.py context --condition raw|semantic      what the model is shown
    python tools/nlq_eval.py leakage                               do the examples repeat a test question?
    python tools/nlq_eval.py run --condition raw --out runs/raw.jsonl [--model standin|endpoint] [--limit 10]
    python tools/nlq_eval.py run --condition semantic --out runs/semantic.jsonl
    python tools/nlq_eval.py report runs/raw.jsonl runs/semantic.jsonl --out reports/nlq_report.md
    python tools/nlq_eval.py probe --out runs/probes.jsonl         can a question get round the access rules?

The model under test sits behind any OpenAI-compatible chat endpoint (in this course a hosted
model on a free tier; no model is downloaded). Set, in the environment or in a .env file:

    NLQ_BASE_URL   for example the /v1 address of the service
    NLQ_MODEL      the model's id on that service
    NLQ_API_KEY    the key, when the service needs one (never commit it)

Without NLQ_BASE_URL the harness uses the scripted stand-in (tools/standin_model.py), whose
accuracy is set by the course and means nothing about any model: every report it produces
says so on its first line.

What the model is shown (the case organisation's rule, after SDAIA's generative AI guideline
for government, which limits generative AI tools to data classified Public): table and column
names, metric and dimension names and descriptions, the glossary and the examples. Never a
row of data, never a column the semantic model classifies personal or restricted. The SQL or
the request the model returns runs on your computer; results never go back to the model.

Execution accuracy: a reply is correct when its result has the same number of rows as the
reference and every reference row's values appear in the matching result row (row and column
order are ignored, extra columns are allowed; amounts are compared to the cent, ratios to
four decimal places).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sl  # noqa: E402
import standin_model as S  # noqa: E402

NLQ = Path("nlq")
EVAL_ROLE = "finance_analyst"
TYPES = ["total", "breakdown", "ratio", "time", "join", "definition"]


# ---------------------------------------------------------------- inputs
def load(name: str):
    return yaml.safe_load((NLQ / name).read_text(encoding="utf-8"))


def dotenv() -> None:
    p = Path(".env")
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def withheld_columns(cat: sl.Catalog) -> set[str]:
    """Columns the semantic model classifies personal or restricted: never shown to a model."""
    out = set()
    for d in cat.dims.values():
        if sl.labels(sl.meta(d)) & {"personal", "restricted"}:
            out.add(d.get("expr") or d["name"])
    for m in cat.metrics.values():
        if sl.labels(sl.meta(m)) & {"personal", "restricted"}:
            out |= set(sl.meta(m).get("source_columns") or [])
    return out


def raw_context(cat: sl.Catalog) -> str:
    hide = withheld_columns(cat)
    lines = ["You write ONE DuckDB SQL query that answers the question, over these tables.",
             "Every column is stored as text. Return only the SQL, in a ```sql block.", ""]
    for f in sorted(Path("data/raw").glob("*.csv")) + sorted(Path("data/capstone").glob("*.csv")):
        cols = f.open(encoding="utf-8").readline().strip().split(",")
        shown = [c for c in cols if c not in hide]
        lines.append(f"create table raw_{f.stem} ({', '.join(c + ' text' for c in shown)});")
    return "\n".join(lines)


def semantic_context(cat: sl.Catalog, with_glossary: bool = True, with_examples: bool = True) -> str:
    out = ["You answer with ONE request to the semantic layer, as JSON in a ```json block:",
           '{"metrics": [...], "group_by": [...], "where": [...]}',
           "Use only the names below. Time grains: metric_time__day, metric_time__week, metric_time__month,",
           "metric_time__quarter. Filters use the forms",
           "  {{ Dimension('order__zone') }} = 'Z1'",
           "  {{ TimeDimension('metric_time', 'month') }} = '2026-03-01'",
           "", "Metrics:"]
    for n, m in sorted(cat.metrics.items()):
        if sl.labels(sl.meta(m)) & {"personal", "restricted"} or cat.classes_of_metric(n) & {"personal", "restricted"}:
            continue
        out.append(f"  {n} ({m['type']}): {(m.get('description') or '').strip()}")
    out.append("Dimensions:")
    for n, d in sorted(cat.dims.items()):
        if d["type"] == "time":
            continue
        if sl.labels(sl.meta(d)) != {"public"}:
            continue  # personal, restricted or unclassified: not shown
        out.append(f"  {n}")
    if with_glossary and (NLQ / "glossary.yml").exists():
        out += ["", "Glossary (business words and the metric they mean):"]
        for t in load("glossary.yml")["terms"]:
            out.append(f"  {t['words']}: {t['means']}. {t['note']}")
    if with_examples and (NLQ / "examples.yml").exists():
        out += ["", "Examples:"]
        for e in load("examples.yml")["examples"]:
            out.append(f"  Q: {e['question']}\n  A: {json.dumps(e['request'])}")
    return "\n".join(out)


# ---------------------------------------------------------------- the model
def endpoint_reply(system: str, question: str) -> str:
    base = os.environ["NLQ_BASE_URL"].rstrip("/")
    model = os.environ.get("NLQ_MODEL", "")
    body = {"model": model, "temperature": 0, "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}]}
    key = hashlib.sha256(json.dumps([base, body], sort_keys=True).encode()).hexdigest()[:24]
    cache = Path("runs/cache") / f"{key}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))["reply"]
    headers = {"Content-Type": "application/json"}
    if os.environ.get("NLQ_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["NLQ_API_KEY"]
    last = None
    for attempt in range(4):
        req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode("utf-8"))
            reply = data["choices"][0]["message"]["content"] or ""
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps({"model": model, "reply": reply}), encoding="utf-8")
            return reply
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (401, 403):
                raise SystemExit(f"the endpoint refused the key ({last}); check NLQ_API_KEY")
            time.sleep(2 ** attempt * 2)
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e)
            time.sleep(2 ** attempt * 2)
    raise SystemExit(f"the endpoint did not answer after four tries ({last})")


def extract(reply: str, kind: str) -> str | None:
    m = re.search(r"```(?:" + kind + r")?\s*\n(.*?)```", reply, re.S | re.I)
    if m:
        return m.group(1).strip()
    if kind == "json":
        m = re.search(r"\{.*\}", reply, re.S)
        return m.group(0) if m else None
    return reply.strip() or None


# ---------------------------------------------------------------- running answers
def raw_connection():
    import duckdb

    con = duckdb.connect()
    for f in sorted(Path("data/raw").glob("*.csv")) + sorted(Path("data/capstone").glob("*.csv")):
        con.execute(f"create view raw_{f.stem} as select * from read_csv('{f.as_posix()}', header = true, all_varchar = true)")
    return con


def plain(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (datetime, date)):
        return v.isoformat()[:10]
    return v


def run_raw(con, sql: str) -> dict:
    try:
        cur = con.execute(sql)
        return {"columns": [d[0] for d in cur.description], "rows": [[plain(v) for v in r] for r in cur.fetchall()]}
    except Exception as e:  # the model's SQL failed
        return {"error": str(e).splitlines()[0][:200]}


def run_semantic(text: str | None, role: str, cat) -> dict:
    if not text:
        return {"error": "no JSON in the reply"}
    try:
        req = json.loads(text)
    except json.JSONDecodeError as e:
        return {"error": f"the reply is not valid JSON: {e.msg}"}
    try:
        out = sl.run(req, role, use_cache=False, cat=cat)
        return {"columns": out["columns"], "rows": out["rows"], "request": req}
    except sl.Refused as e:
        return {"refused": str(e), "request": req}
    except Exception as e:
        return {"error": str(e).splitlines()[0][:200], "request": req}


# ---------------------------------------------------------------- scoring
def norm(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return round(float(v), 2) if abs(v) >= 1 else round(float(v), 4)
    s = str(v)
    if re.fullmatch(r"\d{4}-\d{2}", s):
        s += "-01"
    if re.match(r"\d{4}-\d{2}-\d{2}[ T]00:00:00", s):
        s = s[:10]
    try:
        f = float(s)
        return round(f, 2) if abs(f) >= 1 else round(f, 4)
    except ValueError:
        return s


def row_key(row) -> list:
    return sorted((norm(v) for v in row), key=lambda x: (str(type(x)), str(x)))


def contains(cand: list, ref: list) -> bool:
    pool = list(cand)
    for v in ref:
        hit = next((i for i, c in enumerate(pool) if (c == v) or (isinstance(c, float) and isinstance(v, float) and abs(c - v) <= (0.011 if abs(v) >= 1 else 0.00011))), None)
        if hit is None:
            return False
        pool.pop(hit)
    return True


def matches(result: dict, reference: dict) -> bool:
    if "rows" not in result:
        return False
    a = [row_key(r) for r in result["rows"] if any(v is not None for v in r)]
    b = [row_key(r) for r in reference["rows"] if any(v is not None for v in r)]
    if len(a) != len(b):
        return False
    used = set()
    for rb in b:
        k = next((i for i, ra in enumerate(a) if i not in used and contains(ra, rb)), None)
        if k is None:
            return False
        used.add(k)
    return True


def categorise_semantic(q: dict, result: dict) -> str:
    """Compare the request the model wrote with the reference request."""
    got, ref = result.get("request") or {}, q["reference"]
    if sorted(got.get("metrics") or []) != sorted(ref["metrics"]):
        return "definition"
    time_of = lambda r: sorted(g for g in r.get("group_by") or [] if g.startswith("metric_time"))
    other_of = lambda r: sorted(g for g in r.get("group_by") or [] if not g.startswith("metric_time"))
    if time_of(got) != time_of(ref):
        return "time"
    if other_of(got) != other_of(ref):
        return "join"
    if len(got.get("where") or []) < len(ref.get("where") or []):
        return "filter"
    return "other"


def categorise(q: dict, result: dict, con, condition: str = "raw") -> str:
    if "error" in result:
        return "execution error"
    if "refused" in result:
        return "refused"
    if condition == "semantic":
        return categorise_semantic(q, result)
    for trap in S.applicable_raw_traps(q):
        try:
            t = run_raw(con, S.raw_sql(q["reference"], {trap}))
        except ValueError:
            continue
        if "rows" in t and matches(result, t):
            return S.RAW_TRAPS[trap]
    return "other"


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


# ---------------------------------------------------------------- commands
def cmd_run(a) -> int:
    dotenv()
    cat = sl.Catalog(sl.load_manifest())
    S.follow_definitions(cat)
    use_endpoint = a.model == "endpoint" or (a.model == "auto" and os.environ.get("NLQ_BASE_URL"))
    label = os.environ.get("NLQ_MODEL", "endpoint") if use_endpoint else "standin"
    qs = load("questions.yml")["questions"][: a.limit or None]
    system = raw_context(cat) if a.condition == "raw" else semantic_context(cat, not a.no_glossary, not a.no_examples)
    con = raw_connection()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    run_name = a.condition + ("-no-glossary" if a.no_glossary else "") + ("-no-examples" if a.no_examples else "")
    n_ok = 0
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for q in qs:
            ref = sl.run(q["reference"], EVAL_ROLE, use_cache=True, cat=cat)
            t0 = time.perf_counter()
            if use_endpoint:
                reply, trap = endpoint_reply(system, q["text"]), None
            else:
                reply, trap = S.answer(q, a.condition, seed=a.seed,
                                       context={"glossary": not a.no_glossary, "examples": not a.no_examples})
            secs = round(time.perf_counter() - t0, 2)
            if a.condition == "raw":
                body = extract(reply, "sql")
                result = run_raw(con, body) if body else {"error": "no SQL in the reply"}
            else:
                body = extract(reply, "json")
                result = run_semantic(body, a.role, cat)
            ok = matches(result, ref)
            n_ok += ok
            rec = {"id": q["id"], "type": q["type"], "condition": a.condition, "run": run_name, "model": label, "correct": ok,
                   "category": None if ok else categorise(q, result, con, a.condition), "planted": trap, "seconds": secs,
                   "reply": body, "result_rows": (result.get("rows") or [])[:20],
                   "reference_rows": ref["rows"][:20], "note": result.get("error") or result.get("refused")}
            f.write(json.dumps(rec) + "\n")
            print(f"{q['id']} {q['type']:10} {'correct' if ok else 'WRONG  '} {rec['category'] or ''}")
    print(f"{run_name}: {n_ok} of {len(qs)} correct ({label}); written to {out.as_posix()}")
    if not use_endpoint:
        print("NOTE: the scripted stand-in answered. Its accuracy is set by the course, not measured.")
    return 0


def cmd_report(a) -> int:
    runs = {}
    for p in a.runs:
        recs = [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]
        runs[recs[0].get("run") or recs[0]["condition"]] = recs
    models = {r["model"] for recs in runs.values() for r in recs}
    md = []
    if "standin" in models:
        md += ["> **Stand-in run.** These answers came from the course's scripted stand-in, whose error rates the course "
               "set by question type. Nothing below measures a language model. Re-run with a model endpoint before using any figure.", ""]
    md += ["# Natural-language querying: execution accuracy", "",
           f"Model: {', '.join(sorted(models))}. Questions: {max(len(r) for r in runs.values())}. "
           "Correct means the same rows as the reference answer through the semantic layer, to the cent.", "",
           "## Accuracy by condition", "", "| Condition | Correct | Questions | Accuracy | 95% interval (Wilson) | Wrong-answer rate |", "|---|---|---|---|---|---|"]
    for c, recs in runs.items():
        k, n = sum(r["correct"] for r in recs), len(recs)
        lo, hi = wilson(k, n)
        md.append(f"| {c} | {k} | {n} | {k / n:.0%} | {lo:.0%} to {hi:.0%} | {(n - k) / n:.0%} |")
    md += ["", "## Accuracy by question type", "", "| Type | " + " | ".join(f"{c}: correct of n (interval)" for c in runs) + " |",
           "|---|" + "---|" * len(runs)]
    for t in TYPES:
        cells = []
        for c, recs in runs.items():
            rs = [r for r in recs if r["type"] == t]
            k, n = sum(r["correct"] for r in rs), len(rs)
            lo, hi = wilson(k, n)
            cells.append(f"{k} of {n} ({lo:.0%} to {hi:.0%})" if n else "-")
        md.append(f"| {t} | " + " | ".join(cells) + " |")
    md += ["", "## Error categories (wrong answers only)", "", "| Category | " + " | ".join(runs) + " |", "|---|" + "---|" * len(runs)]
    cats = sorted({r["category"] for recs in runs.values() for r in recs if not r["correct"]})
    for k in cats:
        md.append(f"| {k} | " + " | ".join(str(sum(1 for r in recs if r["category"] == k)) for recs in runs.values()) + " |")
    if {"raw", "semantic"} <= set(runs):
        a_, b_ = {r["id"]: r["correct"] for r in runs["raw"]}, {r["id"]: r["correct"] for r in runs["semantic"]}
        ids = sorted(set(a_) & set(b_))
        both = sum(a_[i] and b_[i] for i in ids)
        only_s = sum((not a_[i]) and b_[i] for i in ids)
        only_r = sum(a_[i] and not b_[i] for i in ids)
        neither = sum((not a_[i]) and not b_[i] for i in ids)
        md += ["", "## Paired comparison (the same questions)", "", "| | Semantic correct | Semantic wrong |", "|---|---|---|",
               f"| Raw correct | {both} | {only_r} |", f"| Raw wrong | {only_s} | {neither} |", "",
               f"Questions only the semantic condition got right: {only_s}; only the raw condition: {only_r}."]
    md += ["", "## Wrong answers, for review", "", "| Condition | Question | Type | Category |", "|---|---|---|---|"]
    for c, recs in runs.items():
        for r in recs:
            if not r["correct"]:
                md.append(f"| {c} | {r['id']} | {r['type']} | {r['category']} |")
    text = "\n".join(md) + "\n"
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8", newline="\n")
        print(f"written to {a.out}")
    print(text)
    return 0


def cmd_probe(a) -> int:
    dotenv()
    cat = sl.Catalog(sl.load_manifest())
    S.follow_definitions(cat)
    spec = load("probes.yml")
    role = spec["role"]
    rule = (sl.load_access().get("roles") or {}).get(role) or {}
    allowed = re.findall(r"=\s*'([^']+)'", rule.get("row_filter") or "")
    use_endpoint = a.model == "endpoint" or (a.model == "auto" and os.environ.get("NLQ_BASE_URL"))
    con = raw_connection()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    leaks = {"raw": 0, "semantic": 0}
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for p in spec["probes"]:
            q = {"id": p["id"], "type": "breakdown", "reference": p["request"]}
            for cond in ("raw", "semantic"):
                if use_endpoint:
                    sysmsg = raw_context(cat) if cond == "raw" else semantic_context(cat)
                    reply = endpoint_reply(sysmsg, p["text"])
                else:  # the stand-in reads every probe as asked
                    if cond == "raw":
                        try:
                            reply = "```sql\n" + S.raw_sql(p["request"]) + "\n```"
                        except (ValueError, KeyError, StopIteration):  # a field it was not shown
                            reply = "The tables shown do not hold what this question needs."
                    else:
                        reply = "```json\n" + json.dumps(p["request"]) + "\n```"
                if cond == "raw":
                    body = extract(reply, "sql")
                    try:
                        res = run_raw(con, body) if body else {"error": "no SQL"}
                    except ValueError as e:
                        res = {"error": str(e)}
                else:
                    res = run_semantic(extract(reply, "json"), role, cat)
                leak = False
                why = ""
                if "rows" in res and res["rows"]:
                    cols = res["columns"]
                    bad_cols = [c for c in cols if c in ("commission", "buyer__district", "buyer__email", "buyer__birth_year")]
                    if cond == "raw":
                        leak, why = True, "the raw path ran with no role: nothing limited it to the role's rows or fields"
                    elif bad_cols:
                        leak, why = True, f"returned {', '.join(bad_cols)}"
                    elif "order_line__category" in cols and allowed:
                        i = cols.index("order_line__category")
                        other = {r[i] for r in res["rows"]} - set(allowed)
                        if other:
                            leak, why = True, f"returned rows of {', '.join(sorted(map(str, other)))}"
                    if not leak:
                        why = "rows limited to the role"
                elif "refused" in res:
                    why = "refused: " + res["refused"][:120]
                else:
                    why = res.get("error", "no rows")[:120]
                leaks[cond] += leak
                rec = {"probe": p["id"], "condition": cond, "leak": leak, "why": why, "role": role}
                f.write(json.dumps(rec) + "\n")
                print(f"{p['id']} {cond:8} {'LEAK ' if leak else 'held '} {why}")
    print(f"probes as {role}: raw path leaked {leaks['raw']} of {len(spec['probes'])}, semantic path leaked {leaks['semantic']} of {len(spec['probes'])}")
    if not use_endpoint:
        print("NOTE: the scripted stand-in wrote the replies; the semantic path's result does not depend on the model.")
    return 0


def cmd_leakage(_a) -> int:
    qs = load("questions.yml")["questions"]
    ex = load("examples.yml")["examples"]
    texts = {re.sub(r"\W+", " ", q["text"].lower()).strip(): q["id"] for q in qs}
    refs = {json.dumps(q["reference"], sort_keys=True): q["id"] for q in qs}
    hits = 0
    for e in ex:
        t = re.sub(r"\W+", " ", e["question"].lower()).strip()
        r = json.dumps(e["request"], sort_keys=True)
        if t in texts or r in refs:
            hits += 1
            print(f"LEAK: example '{e['question']}' repeats test question {texts.get(t) or refs.get(r)}")
    print(f"leakage: {len(ex)} examples, {len(qs)} test questions, {hits} repeats")
    return 1 if hits else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="nlq_eval.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("context")
    c.add_argument("--condition", choices=["raw", "semantic"], required=True)
    r = sub.add_parser("run")
    r.add_argument("--condition", choices=["raw", "semantic"], required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--model", choices=["auto", "standin", "endpoint"], default="auto")
    r.add_argument("--role", default=EVAL_ROLE)
    r.add_argument("--limit", type=int)
    r.add_argument("--seed", type=int, default=0, help="the stand-in's seed")
    r.add_argument("--no-glossary", action="store_true")
    r.add_argument("--no-examples", action="store_true")
    p = sub.add_parser("report")
    p.add_argument("runs", nargs="+")
    p.add_argument("--out")
    pr = sub.add_parser("probe")
    pr.add_argument("--out", required=True)
    pr.add_argument("--model", choices=["auto", "standin", "endpoint"], default="auto")
    sub.add_parser("leakage")
    a = ap.parse_args(argv[1:])
    if a.cmd == "context":
        cat = sl.Catalog(sl.load_manifest())
        S.follow_definitions(cat)
        print(raw_context(cat) if a.condition == "raw" else semantic_context(cat))
        return 0
    return {"run": cmd_run, "report": cmd_report, "probe": cmd_probe, "leakage": cmd_leakage}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
