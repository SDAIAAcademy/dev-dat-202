# The marketplace's analytics repository

The repository you inherit in DEV-DAT-202. The online marketplace is fictional; every row of
its data is synthetic and generated on your computer.

| Path | What it is |
|---|---|
| `legacy/` | The three old dashboard queries, which disagree on net revenue |
| `models/` | The dbt models: `sources.yml` reads the CSV extracts in `data/raw/` in place |
| `tools/gen_data.py` | Writes the synthetic extracts of the labs (seed 202, or `DD202_SEED`) |
| `data/capstone/` | The capstone's extracts, once `python labs/kit/lab.py capstone` has copied them from the course (the course's `labs/capstone/BRIEF.md`) |
| `tools/sqlrun.py` | Runs SQL on the raw extracts and on the warehouse dbt built |
| `tools/sl.py` | The semantic-layer client: MetricFlow writes the SQL; the course adds access rules, a cache and rollups in the open |
| `tools/dash.py` | Dashboards as code: lint, render, diff |
| `tools/ci_local.py` | Runs `.github/workflows/ci.yml` on your computer |
| `tools/nlq_eval.py`, `tools/standin_model.py`, `nlq/` | The natural-language querying evaluation and its scripted stand-in |
| `.env.example` | The three settings of a model endpoint; copy to `.env`, which git ignores |

Run everything from this folder with the course environment active:

```
dbt build
python tools/sl.py list
python tools/ci_local.py
```

The data has planted problems on purpose (listed at the top of `tools/gen_data.py`). Nothing
here needs a network except the model endpoint of Day 4, and that is optional.
