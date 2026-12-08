"""Dashboards as code: YAML definitions in dashboards/, rendered to Markdown and HTML.

    python tools/dash.py lint                 the certification rules (CI runs this)
    python tools/dash.py render                every dashboard into site/, plus site/figures.json
    python tools/dash.py diff OLD.json NEW.json  what changed between two renders (for a pull request)

A dashboard file:

    dashboard: finance_monthly
    title: Net revenue by month
    status: certified            # or exploratory
    owner: the finance lead
    role: finance_analyst        # every tile is asked as this role (access.yml)
    review_by: 2026-09-30        # exploratory dashboards only: when it is certified or removed
    tiles:
      - title: Net revenue by month
        metrics: [net_revenue]
        group_by: [metric_time__month]
        where: []                # optional, semantic-layer filters
      - title: Lines per order   # exploratory dashboards only
        sql: select ...

Certification rules (lint): a certified dashboard has an owner and a role, and every tile
reads metrics from the semantic layer; a tile with SQL of its own makes a dashboard
exploratory, which needs an owner and a review_by date and is never listed as certified.
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sl  # noqa: E402

DASH = Path("dashboards")
SITE = Path("site")


def load() -> list[tuple[Path, dict]]:
    if not DASH.is_dir():
        return []
    out = []
    for p in sorted(DASH.glob("*.yml")):
        if p.name.startswith("_"):
            continue
        out.append((p, yaml.safe_load(p.read_text(encoding="utf-8")) or {}))
    return out


def lint() -> int:
    problems = []
    boards = load()
    for p, d in boards:
        name = d.get("dashboard") or p.stem
        status = d.get("status")
        tiles = d.get("tiles") or []
        if status not in ("certified", "exploratory"):
            problems.append(f"{p.name}: status must be certified or exploratory")
        if not d.get("owner"):
            problems.append(f"{p.name}: no owner")
        if not tiles:
            problems.append(f"{p.name}: no tiles")
        sql_tiles = [t.get("title", "?") for t in tiles if "sql" in t]
        if status == "certified":
            if not d.get("role"):
                problems.append(f"{p.name}: a certified dashboard names the role its tiles are asked as")
            for t in sql_tiles:
                problems.append(f"{p.name}: tile '{t}' has its own SQL; a certified dashboard reads only from the semantic layer")
        if status == "exploratory" and not d.get("review_by"):
            problems.append(f"{p.name}: an exploratory dashboard needs a review_by date")
        for t in tiles:
            if "sql" not in t and not t.get("metrics"):
                problems.append(f"{p.name}: tile '{t.get('title', '?')}' names no metric")
        if name != p.stem:
            problems.append(f"{p.name}: the dashboard key '{name}' differs from the file name")
    for x in problems:
        print("FAIL", x)
    print(f"lint: {len(boards)} dashboards, {len(problems)} problem{'' if len(problems) == 1 else 's'}")
    return 1 if problems else 0


def tile_data(t: dict, role: str | None, cat) -> dict:
    if "sql" in t:
        cols, rows = sl.sql_query(t["sql"])
        return {"columns": cols, "rows": [[sl.plain(v) for v in r] for r in rows], "source": "own SQL"}
    req = {"metrics": t["metrics"], "group_by": t.get("group_by") or [], "where": t.get("where") or [],
           "order_by": t.get("order_by") or [], "limit": t.get("limit")}
    try:
        return sl.run(req, role, use_cache=False, cat=cat)
    except sl.Refused as e:
        return {"columns": ["refused"], "rows": [[str(e)]], "source": "refused"}


def fmt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:,.4f}" if abs(v) < 10 else f"{v:,.2f}"
    return str(v)


def render() -> int:
    cat = sl.Catalog(sl.load_manifest())
    SITE.mkdir(exist_ok=True)
    figures: dict = {}
    index = []
    for p, d in load():
        name = d.get("dashboard") or p.stem
        role = d.get("role")
        status = d.get("status", "exploratory")
        md = [f"# {d.get('title', name)}", "",
              f"Status: **{status}** · Owner: {d.get('owner', 'none')} · Asked as role: {role or 'none'}", ""]
        if status != "certified":
            md += ["> Exploratory: not certified. Figures here may not match certified dashboards."
                   + (f" Review by {d.get('review_by')}." if d.get("review_by") else ""), ""]
        hp = [f"<h1>{html.escape(d.get('title', name))}</h1>",
              f"<p>Status: <b>{status}</b> · Owner: {html.escape(str(d.get('owner', 'none')))} · Role: {html.escape(str(role))}</p>"]
        figures[name] = {}
        for t in d.get("tiles") or []:
            data = tile_data(t, role, cat)
            figures[name][t.get("title", "?")] = {"columns": data["columns"], "rows": data["rows"], "source": data["source"]}
            md += [f"## {t.get('title', '?')}", "", "| " + " | ".join(data["columns"]) + " |",
                   "|" + "---|" * len(data["columns"])]
            md += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in data["rows"]]
            md += ["", f"Source: {data['source']}", ""]
            hp.append(f"<h2>{html.escape(t.get('title', '?'))}</h2><table><tr>"
                      + "".join(f"<th>{html.escape(c)}</th>" for c in data["columns"]) + "</tr>"
                      + "".join("<tr>" + "".join(f"<td>{html.escape(fmt(v))}</td>" for v in r) + "</tr>" for r in data["rows"])
                      + "</table>")
        (SITE / f"{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
        (SITE / f"{name}.html").write_text("<!doctype html><meta charset='utf-8'><title>" + html.escape(name)
                                           + "</title>" + "\n".join(hp) + "\n", encoding="utf-8", newline="\n")
        if status == "certified":
            index.append(name)
        print(f"rendered {name} ({status})")
    (SITE / "figures.json").write_text(json.dumps(figures, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    (SITE / "index.md").write_text("# Certified dashboards\n\n" + "".join(f"- [{n}]({n}.md)\n" for n in index), encoding="utf-8", newline="\n")
    print(f"render: {len(figures)} dashboards, {len(index)} certified")
    return 0


def diff(old_path: str, new_path: str) -> int:
    old = json.loads(Path(old_path).read_text(encoding="utf-8"))
    new = json.loads(Path(new_path).read_text(encoding="utf-8"))
    print("| Dashboard | Tile | Row | Column | Before | After |")
    print("|---|---|---|---|---|---|")
    changes = 0
    for b in sorted(set(old) | set(new)):
        for t in sorted(set(old.get(b, {})) | set(new.get(b, {}))):
            o, n = old.get(b, {}).get(t), new.get(b, {}).get(t)
            if o is None or n is None:
                print(f"| {b} | {t} | | | {'(absent)' if o is None else 'present'} | {'(absent)' if n is None else 'present'} |")
                changes += 1
                continue
            for i, (ro, rn) in enumerate(zip(o["rows"], n["rows"])):
                for c, vo, vn in zip(n["columns"], ro, rn):
                    if vo != vn:
                        print(f"| {b} | {t} | {i + 1} | {c} | {fmt(vo)} | {fmt(vn)} |")
                        changes += 1
            if len(o["rows"]) != len(n["rows"]):
                print(f"| {b} | {t} | | rows | {len(o['rows'])} | {len(n['rows'])} |")
                changes += 1
    print(f"\n{changes} values changed")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in ("lint", "render", "diff"):
        print(__doc__)
        return 2
    if argv[1] == "lint":
        return lint()
    if argv[1] == "render":
        rc = lint()
        if rc:
            print("render stopped: fix the lint problems first")
            return rc
        return render()
    return diff(argv[2], argv[3])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
