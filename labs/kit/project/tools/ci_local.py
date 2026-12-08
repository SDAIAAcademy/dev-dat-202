"""Run this repository's continuous-integration workflow on your own computer.

    python tools/ci_local.py

Reads .github/workflows/ci.yml, the same file a hosted service (GitHub Actions; GitLab CI
reads an equivalent .gitlab-ci.yml) runs on every pull request, and runs the `run:` lines of
its steps in order, in this folder. Steps that set up the machine (`uses:` lines, and lines
that install packages) are skipped: your course environment already holds the same versions
as requirements.txt. The first failing step stops the run, as on the hosted service.

The log goes to ci-logs/latest.log and ci-logs/<commit>.log, with this folder's path
replaced by "." so a log can be shared. It ends with "CI PASS" or "CI FAIL".
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

WORKFLOW = Path(".github/workflows/ci.yml")


def commit() -> str:
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True).stdout.strip()
    return (r.stdout.strip() or "nocommit") + ("-dirty" if dirty else "")


def local_command(line: str) -> str:
    """Use this environment's interpreter and dbt, whatever the PATH says."""
    words = line.split(" ", 1)
    rest = words[1] if len(words) > 1 else ""
    if words[0] in ("python", "python3"):
        return f'"{sys.executable}" {rest}'
    if words[0] == "dbt":
        d = Path(sys.executable).parent
        exe = next((str(p) for p in (d / "dbt.exe", d / "dbt") if p.exists()), shutil.which("dbt") or "dbt")
        return f'"{exe}" {rest}'
    return line


def main() -> int:
    if not WORKFLOW.exists():
        print("no .github/workflows/ci.yml")
        return 2
    wf = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    jobs = wf.get("jobs") or {}
    here = str(Path.cwd())
    env = dict(os.environ, DBT_SEND_ANONYMOUS_USAGE_STATS="False", PYTHONUTF8="1", NO_COLOR="1", CI="true")
    log = [f"workflow: {wf.get('name', 'ci')} at {commit()}"]
    ok = True
    for job_name, job in jobs.items():
        log.append(f"job: {job_name}")
        for step in job.get("steps") or []:
            name = step.get("name") or step.get("uses") or "step"
            if "uses" in step:
                log.append(f"  skip  {name} (sets up the hosted machine)")
                continue
            lines = [l.strip() for l in str(step.get("run", "")).splitlines() if l.strip()]
            if any("pip install" in l or "uv sync" in l for l in lines):
                log.append(f"  skip  {name} (installs packages; the course environment has them)")
                continue
            for line in lines:
                r = subprocess.run(local_command(line), shell=True, capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", env=env)
                out = (r.stdout + r.stderr).replace(here, ".").replace(here.replace("\\", "/"), ".")
                tail = "\n".join("      " + l for l in out.strip().splitlines()[-25:])
                log.append(f"  {'pass' if r.returncode == 0 else 'FAIL'}  {name}: {line}\n{tail}")
                print(f"{'pass' if r.returncode == 0 else 'FAIL'}  {name}: {line}")
                if r.returncode != 0:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            break
    log.append("CI PASS" if ok else "CI FAIL")
    Path("ci-logs").mkdir(exist_ok=True)
    text = "\n".join(log) + "\n"
    Path("ci-logs/latest.log").write_text(text, encoding="utf-8", newline="\n")
    Path(f"ci-logs/{commit()}.log").write_text(text, encoding="utf-8", newline="\n")
    print("CI PASS" if ok else "CI FAIL (see ci-logs/latest.log)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
