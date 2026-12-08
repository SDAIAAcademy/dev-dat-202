# Labs of DEV-DAT-202

Sixteen labs, one per session, each a page (`D<day>_<n>_<slug>.html`) and a folder the kit
writes. Every lab starts from a supplied state, so a lab you miss never blocks the next one.

## Set up once

```
cd labs
uv sync            # Python 3.11 to 3.13, dbt-core, dbt-duckdb, MetricFlow, DuckDB (pinned in uv.lock)
cd ..
```

The first `uv sync` needs a network connection and time: besides the packages, dbt-core 1.12
needs a parser program (dbt-core-experimental-parser) that is fetched while it installs: about
280 MB on Windows. Run it during the pre-work, not in the first session.

Then, in every new terminal, activate the environment from the course folder:

```
source labs/.venv/bin/activate          # Linux and macOS
labs\.venv\Scripts\Activate.ps1         # Windows PowerShell
```

If Windows PowerShell answers that running scripts is disabled on this system, allow scripts for
this terminal only, then activate again:

```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
labs\.venv\Scripts\Activate.ps1
```

## Each lab

```
python labs/kit/lab.py list
python labs/kit/lab.py start 1.1        # writes ../dd202-labs/1.1 (set DD202_WS to change)
python labs/kit/lab.py check 1.1
```

A lab folder is a git repository whose first commit, "Start of lab 1.1", is made by "Course
Kit" at a fixed date. The kit writes the synthetic data with seed 202, or with the seed in
`DD202_SEED` your trainer gives for graded runs; the checks compare your figures with figures
computed from your own seed and never print the expected value.

## What is here

| Path | What it is |
|---|---|
| `kit/project/` | The base analytics repository (start of Lab 1.1) |
| `kit/start/<lab>/` | Each lab's own starting files |
| `kit/after/<lab>/` | Changes the course makes after a lab (an operations role after Lab 3.2) |
| `kit/lab.py`, `kit/checks.py`, `kit/truth.py` | Start and check labs; independent figures from the raw extracts |
| `solutions/<lab>/` | The reference work of each lab (public: labs are for learning) |
| `solutions/run.py` | Runs every lab's reference work end to end and checks it |
| `_tools/` | How the course made its files: semantic YAML stages, the 60 questions, the practice bank, the decks' figures and interval figures |

## Running the reference work

```
python labs/solutions/run.py            # every lab, about 15 to 25 minutes (machine-dependent)
python labs/solutions/run.py --starts   # every lab's starting files must say NOT DONE, without crashing
```

The natural-language labs run with the scripted stand-in, so they need no key. Its accuracy is
set by the course and measures nothing about any model.
