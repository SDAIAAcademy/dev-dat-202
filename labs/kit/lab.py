"""The lab kit of DEV-DAT-202. From the course folder, with the course environment:

    python labs/kit/lab.py list                 the labs, and which ones you started
    python labs/kit/lab.py start 2.3            a fresh repository for Lab 2.3: <workspace>/2.3
    python labs/kit/lab.py start 2.3 --discard  throw your 2.3 folder away and start again
    python labs/kit/lab.py check 2.3            is the evidence of the lab there?
    python labs/kit/lab.py capstone             put the capstone's extracts into your 4.4 folder
                                                (labs/capstone/BRIEF.md says what it does)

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
import hashlib
import json
import re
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


CAPSTONE = Path(__file__).resolve().parents[1] / "capstone"
DATA_STEP = "python tools/gen_data.py data/raw --if-missing"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capstone(ws: Path, to: str | None) -> int:
    """Write the lab data of the capstone's seed into a repository and copy the extracts beside it."""
    meta = json.loads((CAPSTONE / "extracts.json").read_text(encoding="utf-8"))
    seed = int(meta["seed"])
    dst = Path(to) if to else ws / "4.4"
    if not (dst / ".git").exists() or not (dst / "models" / "sources.yml").exists():
        raise SystemExit(f"{dst} is not an analytics repository: start Lab 4.4 first, or pass --to <folder>")
    raw = dst / "data" / "raw"
    if raw.exists():
        shutil.rmtree(raw, onerror=_rm_readonly)
    gen_data.generate(raw, seed=seed)
    for name, digest in meta["base"].items():
        if sha256(raw / name) != digest:
            raise SystemExit(f"data/raw/{name} does not match extracts.json: is tools/gen_data.py the course's own?")
    cap = dst / "data" / "capstone"
    cap.mkdir(parents=True, exist_ok=True)
    for name, digest in meta["files"].items():
        shutil.copyfile(CAPSTONE / name, cap / name)
        if sha256(cap / name) != digest:
            raise SystemExit(f"{name} does not match extracts.json: check out the course again")
    ci = dst / ".github" / "workflows" / "ci.yml"
    note = "not found: add --seed to its data step by hand"
    if ci.exists():
        text = ci.read_text(encoding="utf-8")
        new = re.sub(re.escape(DATA_STEP) + r"(?: --seed \d+)?", f"{DATA_STEP} --seed {seed}", text)
        if new != text or f"{DATA_STEP} --seed {seed}" in text:
            ci.write_bytes(new.encode("utf-8"))
            note = f"data step now ends with --seed {seed}"
        else:
            note = "has no data step to change: add --seed to it by hand"
    print(f"capstone data in {dst}")
    print(f"  data/raw/      lab data written again with seed {seed}")
    print(f"  data/capstone/ {', '.join(meta['files'])}")
    print(f"  ci.yml         {note}")
    print("  next           dbt build, then commit data/capstone and .github/workflows/ci.yml")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="lab.py")
    ap.add_argument("action", choices=["list", "start", "check", "capstone"])
    ap.add_argument("lab", nargs="?")
    ap.add_argument("--ws")
    ap.add_argument("--discard", action="store_true")
    ap.add_argument("--to", help="capstone: the repository to put the extracts in (default: the 4.4 folder)")
    a = ap.parse_args(argv[1:])
    ws = C.workspace(a.ws)
    if a.action == "list":
        for lab in C.ORDER:
            mark = "started" if (ws / lab / ".lab.json").exists() else ""
            print(f"  {lab}  {C.TITLES[lab]:78} {mark}")
        print(f"workspace: {ws}")
        return 0
    if a.action == "capstone":
        return capstone(ws, a.to)
    if not a.lab:
        raise SystemExit("name a lab, for example 1.1")
    if a.action == "start":
        start(a.lab, ws, a.discard)
        return 0
    return check(a.lab, ws)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
