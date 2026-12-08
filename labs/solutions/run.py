"""Run the reference work of every lab end to end, the way a participant would, and check it.

    python labs/solutions/run.py              every lab
    python labs/solutions/run.py 2.3 2.4      some labs
    python labs/solutions/run.py --keep       keep the lab folders afterwards
    python labs/solutions/run.py --starts     check every lab's STARTING files instead: each
                                              check must run without crashing and say NOT DONE

For each lab: start a fresh lab folder with the kit (seed 202 unless DD202_SEED is set), copy
the reference work over it, run the lab's commands, commit as "Participant A", then run the
lab's check. The lab folders go to DD202_WS (default: dd202-labs beside the course folder,
under a subfolder solutions-run) and are deleted at the end unless --keep is given.

The natural-language labs run with the scripted stand-in (--model standin), so they need no
key. Timings printed here depend on the machine.
"""
from __future__ import annotations

import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import common as C  # noqa: E402
import lab as L  # noqa: E402
import checks  # noqa: E402

PARTICIPANT = ("Participant A", "participant-a@example.invalid")
REVIEWER = ("Participant B", "participant-b@example.invalid")
WORK_DATE = "2026-07-01T11:00:00+03:00"
NLQ = ["py", "tools/nlq_eval.py"]

# The commands of each lab, as the lab page gives them ("py" = the course environment's Python).
STEPS: dict[str, list[list[str]]] = {
    "1.1": [["py", "tools/sqlrun.py", "reconciliation/bridge_2026_03.sql"]],
    "1.2": [["dbt", "build"], ["py", "tools/ci_local.py"]],
    "1.3": [["dbt", "build"], ["py", "tools/sl.py", "query", "--metrics", "net_sales,refunds,net_revenue", "--month", "2026-03"]],
    "1.4": [["dbt", "build"], ["py", "tools/sl.py", "query", "--metrics", "cash_collected", "--month", "2026-03"]],
    "2.1": [["dbt", "build"], ["py", "tools/sl.py", "validate"], ["py", "tools/ci_local.py"]],
    "2.2": [["dbt", "build"], ["py", "tools/sl.py", "query", "--metrics", "net_sales", "--group-by", "seller__tier", "--month", "2026-03"]],
    "2.3": [["dbt", "build"], ["py", "tools/sl.py", "validate"], ["py", "tools/sl.py", "test"]],
    "2.4": [["dbt", "build"], ["py", "tools/sl.py", "preagg", "build"], ["py", "tools/sl.py", "test"], ["py", "tools/ci_local.py"]],
    "3.1": [["dbt", "build"], ["py", "tools/sqlrun.py", "interchange/net_sales_2026_03.sql"],
            ["py", "tools/sqlrun.py", "interchange/net_revenue_naive.sql"]],
    "3.2": [["dbt", "build"], ["py", "tools/sl.py", "preagg", "build"], ["py", "tools/dash.py", "render"], ["py", "tools/ci_local.py"]],
    "3.3": [["dbt", "build"], ["py", "tools/sl.py", "preagg", "build"], ["py", "tools/dash.py", "render"], ["py", "tools/ci_local.py"]],
    "3.4": [["dbt", "build"], ["py", "tools/sl.py", "preagg", "build"], ["py", "tools/sl.py", "test"],
            ["py", "tools/dash.py", "render"], ["py", "tools/dash.py", "diff", "pr/figures_before.json", "site/figures.json"],
            ["py", "tools/ci_local.py"]],
    "4.1": [["dbt", "build"], NLQ + ["context", "--condition", "raw"],
            NLQ + ["run", "--condition", "raw", "--out", "runs/raw.jsonl", "--model", "standin"]],
    "4.2": [["dbt", "build"], NLQ + ["leakage"], NLQ + ["context", "--condition", "semantic"],
            NLQ + ["run", "--condition", "semantic", "--out", "runs/semantic.jsonl", "--model", "standin"]],
    "4.3": [["dbt", "build"],
            NLQ + ["run", "--condition", "raw", "--out", "runs/raw.jsonl", "--model", "standin"],
            NLQ + ["run", "--condition", "semantic", "--out", "runs/semantic.jsonl", "--model", "standin"],
            NLQ + ["report", "runs/raw.jsonl", "runs/semantic.jsonl", "--out", "reports/nlq_report.md"],
            NLQ + ["probe", "--out", "runs/probes.jsonl", "--model", "standin"]],
    "4.4": [["dbt", "build"],
            NLQ + ["run", "--condition", "raw", "--out", "runs/raw.jsonl", "--model", "standin"],
            NLQ + ["run", "--condition", "semantic", "--out", "runs/semantic.jsonl", "--model", "standin"],
            NLQ + ["report", "runs/raw.jsonl", "runs/semantic.jsonl", "--out", "reports/nlq_report.md"]],
}
# Steps before the reference work is copied in (Lab 3.4 renders the dashboards before the
# change, then works on a branch), and steps after its commit (the merge after review).
PRE: dict[str, list[list[str]]] = {
    "3.4": [["dbt", "build"], ["py", "tools/sl.py", "preagg", "build"], ["py", "tools/dash.py", "render"],
            ["copy", "site/figures.json", "pr/figures_before.json"], ["git", "switch", "-q", "-c", "cr-07"]],
}
FINISH: dict[str, list[list[str]]] = {
    "3.4": [["git", "switch", "-q", "main"],
            ["merge", "cr-07", "Merge CR-07: vouchers no longer reduce net sales (reviewed by Participant B)"]],
}


def rm(p: Path) -> None:
    if p.exists():
        shutil.rmtree(p, onerror=L._rm_readonly)


def do(step: list[str], dst: Path) -> bool:
    if step[0] == "copy":
        (dst / step[2]).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(dst / step[1], dst / step[2])
        return True
    if step[0] == "git":
        C.git(dst, *step[1:])
        return True
    if step[0] == "merge":
        C.git(dst, "merge", "--no-ff", "-q", step[1], "-m", step[2], author=REVIEWER, date="2026-07-01T15:00:00+03:00")
        return True
    r = C.dbt(dst, *step[1:]) if step[0] == "dbt" else C.py(dst, *step[1:])
    if r.returncode != 0:
        print(f"  step failed: {' '.join(step)}")
        print(r.stdout[-2500:])
        print(r.stderr[-1500:])
        return False
    return True


def run_lab(lab: str, ws: Path, starts: bool = False) -> bool:
    t0 = time.perf_counter()
    dst = L.start(lab, ws, discard=True, quiet=True)
    if starts:
        try:
            results = checks.run_check(lab, dst)
        except Exception as e:  # a check must never crash on the starting files
            print(f"lab {lab}: the check CRASHED on the starting files: {type(e).__name__}: {e}")
            return False
        done = all(ok for ok, _ in results)
        print(f"lab {lab}: starting files {'PASS the check (they should not)' if done else 'say NOT DONE, as they should'}"
              f" ({sum(ok for ok, _ in results)} of {len(results)} checks already met)")
        return not done
    for step in PRE.get(lab, []):
        if not do(step, dst):
            return False
    C.overlay(C.SOLUTIONS / C.key(lab), dst)
    for step in STEPS.get(lab, []):
        if not do(step, dst):
            return False
    C.git(dst, "add", "-A")
    C.git(dst, "commit", "-q", "-m", f"Lab {lab}: reference work", author=PARTICIPANT, date=WORK_DATE)
    for step in FINISH.get(lab, []):
        if not do(step, dst):
            return False
    results = checks.run_check(lab, dst)
    bad = [m for ok, m in results if not ok]
    for m in bad:
        print(f"  MISS  {m}")
    secs = time.perf_counter() - t0
    print(f"lab {lab}: {'PASS' if not bad else 'NOT DONE'} ({len(results)} checks, {secs:.0f} s, machine-dependent)")
    return not bad


def main(argv: list[str]) -> int:
    keep = "--keep" in argv
    starts = "--starts" in argv
    labs = [a for a in argv[1:] if not a.startswith("--")] or list(STEPS)
    ws = C.workspace() / ("starts-run" if starts else "solutions-run")
    ws.mkdir(parents=True, exist_ok=True)
    results = {lab: run_lab(lab, ws, starts) for lab in labs}
    if not keep:
        rm(ws)
    failed = [k for k, v in results.items() if not v]
    print(f"{len(results) - len(failed)} of {len(results)} labs pass" + (f"; failing: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
