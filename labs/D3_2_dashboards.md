---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "3.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D3_2_dashboards.html"
---

# Lab 3.2 · Dashboards as code through a pull request (part 1 of 3)

Write the finance and books dashboards as files that read only from the semantic layer, render them as their roles, and add lint and render to CI

Day 3 · Session 2: Version-controlled definitions

### Goal

The finance and books dashboards as files of tiles that name metrics, rendered as their roles from the semantic layer, with lint and render added to CI.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 3.1 and `dashboards/_example.yml`)
- `tools/dash.py`: a small Markdown-and-HTML report generator in the repository, standing in for the dashboard tool in the tool slot; its rules are in its first lines
- AI policy: **tutor**

### Start the lab and render the example 4 min

```bash
# file: terminal
python labs/kit/lab.py start 3.2
cd ../dd202-labs/3.2
dbt build
python tools/sl.py preagg build
python tools/dash.py render
```

Files starting with `_` are not rendered, so the site is empty. Copy the example to `dashboards/finance.yml` and render again; open `site/finance.html`.

### Write the finance dashboard 9 min

Certified, owned by the finance lead, read as `finance_analyst`. Tiles: net sales, refunds and net revenue by month; net sales by category for March 2026; average order value and refund rate by month; commission by month.

### Write the books dashboard and render it as its role 9 min

Certified, owned by the books category manager, read as `books_category_manager`. Tiles: net sales and net revenue by month; net sales by delivery zone and by seller tier for March 2026. Add a tile with `commission` once, render, read what the page shows, and remove it.

### Compare a tile with the semantic layer's answer 6 min

```bash
# file: terminal
python tools/sl.py query --metrics net_sales,net_revenue --month 2026-03 --role books_category_manager
```

The figure on `site/category_books.md` must be the same: the page is a view of the layer, not a second calculation.

### Lint and render in CI; commit 7 min

Add `python tools/dash.py lint` and `python tools/dash.py render` after the semantic tests in `.github/workflows/ci.yml`.

```bash
# file: terminal
python tools/ci_local.py
git add dashboards .github
git commit -m "Finance and books dashboards as code"
python labs/kit/lab.py check 3.2     # in the course folder
```

### ✱ Stretch

Add a tile the books role may not see, render, and read what the page shows.

## Check yourself

1. Where does the books dashboard's category filter live, and why not in the dashboard file?
2. What changes on both pages if the definition of net sales changes?
3. What would a reviewer read in a pull request that changes one tile?
