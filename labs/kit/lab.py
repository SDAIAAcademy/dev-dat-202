"""The lab kit of DEV-DAT-202. From the course folder, with the course environment:

    python labs/kit/lab.py list                 the labs, and which ones you started
    python labs/kit/lab.py start 2.3            a fresh repository for Lab 2.3: <workspace>/2.3
    python labs/kit/lab.py start 2.3 --discard  throw your 2.3 folder away and start again
    python labs/kit/lab.py check 2.3            is the evidence of the lab there?

The workspace is the folder dd202-labs beside the course folder; set DD202_WS or pass
--ws <folder> to put it elsewhere. Each lab folder is a git repository whose first commit,
"Start of lab 2.3", is made by "Course Kit" with a fixed date, so its commit id is the same
on every computer for the same seed. The kit writes the marketplace's synthetic data into
data/raw/ (seed 202, or the seed in DD202_SEED that your trainer gives for graded runs).

Every lab starts from a supplied state, so you never depend on your own result of an earlier
lab: the base repository (kit/project), the reference work of every earlier lab
(solutions/), the course's changes after a lab (kit/after/), and the lab's own files
(kit/start/).
"""
from __future__ import annotations

import argparse
import json
import shutil
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "project" / "tools"))
import common as C  # noqa: E402
import gen_data  # noqa: E402


def _rm_readonly(func, path, _exc):
    Path(path).chmod(stat.S_IWRITE)
    func(path)


def start(lab: str, ws: Path, discard: bool = False, seed: int | None = None, quiet: bool = False) -> Path:
    if lab not in C.ORDER:
        raise SystemExit(f"no lab {lab}; labs are {', '.join(C.ORDER)}")
    dst = ws / lab
    if dst.exists():
        if not discard:
            raise SystemExit(f"{dst} exists: keep working there, or start again with --discard")
        shutil.rmtree(dst, onerror=_rm_readonly)
    dst.mkdir(parents=True)
    C.assemble(lab, dst)
    s = seed if seed is not None else C.seed()
    (dst / ".lab.json").write_text(json.dumps({"lab": lab, "seed": s, "title": C.TITLES[lab]}, indent=1) + "\n", encoding="utf-8")
    counts = gen_data.generate(dst / "data" / "raw", seed=s)
    C.git(dst, "init", "-q")
    C.git(dst, "add", "-A")
    C.git(dst, "commit", "-q", "-m", f"Start of lab {lab}", author=C.KIT_AUTHOR, date=C.KIT_DATE)
    if not quiet:
        print(f"lab {lab}: {C.TITLES[lab]}")
        print(f"  folder  {dst}")
        print(f"  data    data/raw/ (seed {s}): {counts['orders']} orders, {counts['order_lines']} order lines")
        print(f"  commit  {C.git(dst, 'rev-parse', '--short', 'HEAD')} Start of lab {lab}")
        print("  next    cd into the folder; the lab page says what to run first")
    return dst


def check(lab: str, ws: Path) -> int:
    import checks

    dst = ws / lab
    if not (dst / ".lab.json").exists():
        raise SystemExit(f"{dst} is not a started lab: run `python labs/kit/lab.py start {lab}` first")
    results = checks.run_check(lab, dst)
    for ok, msg in results:
        print(("  ok    " if ok else "  MISS  ") + msg)
    done = all(ok for ok, _ in results)
    print("PASS" if done else "NOT DONE YET")
    return 0 if done else 1


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="lab.py")
    ap.add_argument("action", choices=["list", "start", "check"])
    ap.add_argument("lab", nargs="?")
    ap.add_argument("--ws")
    ap.add_argument("--discard", action="store_true")
    a = ap.parse_args(argv[1:])
    ws = C.workspace(a.ws)
    if a.action == "list":
        for lab in C.ORDER:
            mark = "started" if (ws / lab / ".lab.json").exists() else ""
            print(f"  {lab}  {C.TITLES[lab]:78} {mark}")
        print(f"workspace: {ws}")
        return 0
    if not a.lab:
        raise SystemExit("name a lab, for example 1.1")
    if a.action == "start":
        start(a.lab, ws, a.discard)
        return 0
    return check(a.lab, ws)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
