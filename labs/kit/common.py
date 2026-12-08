"""Shared helpers of the course kit: where things are, how a lab folder is assembled, git."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
LABS = KIT.parent
COURSE = LABS.parent
PROJECT = KIT / "project"
START = KIT / "start"
AFTER = KIT / "after"
SOLUTIONS = LABS / "solutions"

ORDER = ["1.1", "1.2", "1.3", "1.4", "2.1", "2.2", "2.3", "2.4",
         "3.1", "3.2", "3.3", "3.4", "4.1", "4.2", "4.3", "4.4"]
TITLES = {
    "1.1": "Reconcile three definitions of net revenue (AI-off)",
    "1.2": "Metrics as code with reconciliation tests (part 1 of 4)",
    "1.3": "Metrics as code with reconciliation tests (part 2 of 4)",
    "1.4": "Metrics as code with reconciliation tests (part 3 of 4)",
    "2.1": "Metrics as code with reconciliation tests (part 4 of 4)",
    "2.2": "Semantic model with role-based access (part 1 of 3)",
    "2.3": "Semantic model with role-based access (part 2 of 3)",
    "2.4": "Semantic model with role-based access (part 3 of 3)",
    "3.1": "Addition: the semantic model in an open interchange document",
    "3.2": "Dashboards as code through a pull request (part 1 of 3)",
    "3.3": "Dashboards as code through a pull request (part 2 of 3)",
    "3.4": "Dashboards as code through a pull request (part 3 of 3)",
    "4.1": "Natural-language querying with and without the semantic layer (part 1 of 3)",
    "4.2": "Natural-language querying with and without the semantic layer (part 2 of 3)",
    "4.3": "Natural-language querying with and without the semantic layer (part 3 of 3)",
    "4.4": "Addition: the routing decision memo and the capstone subject area",
}
KIT_AUTHOR = ("Course Kit", "course-kit@example.invalid")
KIT_DATE = "2026-07-01T09:00:00+03:00"
DEFAULT_SEED = 202


def workspace(arg: str | None = None) -> Path:
    ws = arg or os.environ.get("DD202_WS") or str(COURSE.parent / "dd202-labs")
    return Path(ws).resolve()


def seed() -> int:
    return int(os.environ.get("DD202_SEED", DEFAULT_SEED))


def key(lab: str) -> str:
    return lab.replace(".", "_")


def overlay(src: Path, dst: Path) -> None:
    """Copy a folder over another; a file REMOVE.txt lists paths to delete first."""
    if not src.is_dir():
        return
    rm = src / "REMOVE.txt"
    if rm.exists():
        for line in rm.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                p = dst / line
                if p.is_dir():
                    shutil.rmtree(p)
                elif p.exists():
                    p.unlink()
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if rel.name == "REMOVE.txt" or "__pycache__" in rel.parts:
            continue
        t = dst / rel
        if p.is_dir():
            t.mkdir(parents=True, exist_ok=True)
        else:
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, t)


def assemble(lab: str, dst: Path) -> None:
    """The starting state of a lab: the base repository, the reference work of every earlier
    lab and the course's changes after it, then the lab's own starting files."""
    overlay(PROJECT, dst)
    for earlier in ORDER[: ORDER.index(lab)]:
        overlay(SOLUTIONS / key(earlier), dst)
        overlay(AFTER / key(earlier), dst)
    overlay(START / key(lab), dst)


def git(cwd: Path, *args: str, author: tuple[str, str] | None = None, date: str | None = None, check: bool = True) -> str:
    env = dict(os.environ)
    if author:
        env.update(GIT_AUTHOR_NAME=author[0], GIT_AUTHOR_EMAIL=author[1], GIT_COMMITTER_NAME=author[0], GIT_COMMITTER_EMAIL=author[1])
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    r = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", *args],
                       cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def bin_path(name: str) -> str:
    """A console script of the environment this kit runs in (dbt)."""
    d = Path(sys.executable).parent
    for cand in (d / f"{name}.exe", d / name, d / "Scripts" / f"{name}.exe"):
        if cand.exists():
            return str(cand)
    found = shutil.which(name)
    if not found:
        raise SystemExit(f"cannot find {name} next to {sys.executable}: run the kit with the course environment")
    return found


def run(cmd: list[str], cwd: Path, check: bool = False, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, DBT_SEND_ANONYMOUS_USAGE_STATS="False", PYTHONUTF8="1", NO_COLOR="1")
    if env_extra:
        env.update(env_extra)
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"{' '.join(cmd)} failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return r


def dbt(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return run([bin_path("dbt"), *args, "--no-use-colors"], cwd)


def py(cwd: Path, *args: str, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    return run([sys.executable, *args], cwd, env_extra=env_extra)


def sl_batch(cwd: Path, requests: list[dict]) -> list[dict]:
    """Answer many semantic requests with one start of the engine (tools/sl.py batch)."""
    f = cwd / "logs" / "kit_batch.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(requests), encoding="utf-8")
    r = py(cwd, "tools/sl.py", "batch", "logs/kit_batch.json")
    if r.returncode != 0:
        raise SystemExit("tools/sl.py batch failed:\n" + r.stdout[-2000:] + r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])
