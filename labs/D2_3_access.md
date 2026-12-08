---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "2.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D2_3_access.html"
---

# Lab 2.3 · Semantic model with role-based access (part 2 of 3)

Classify the fields, write the finance and books roles, and pin each role's reference figures and refusals in tests CI runs

Day 2 · Session 3: Access rules and classification-aware fields

### Goal

Every dimension and identifier classified, two roles written as access rules (finance sees every category but no personal data; the books category manager sees books rows only, and neither seller terms nor personal data), and each role's reference figures and refusals pinned in tests that CI runs.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 2.2, a commission metric, and an empty `access.yml`)
- The classification levels of the Data Classification Policy (top secret, secret, restricted, public) and the case organisation's own rule, on the slides
- AI policy: **tutor**

### Start the lab; run validate and read its failures 4 min

```bash
# file: terminal
python labs/kit/lab.py start 2.3
cd ../dd202-labs/2.3
dbt build
python tools/sl.py validate
```

Once `access.yml` exists, validate asks for a classification on every dimension and on the buyer and seller identifiers.

### Classify the dimensions and identifiers 8 min

On each column, `config: meta: classification:` public or restricted, and `personal: true` for data about an identifiable buyer.

```yaml
# file: models/marts/marts.yml
      - name: postcode_area          # an example column, not one of the lab
        config:
          meta: {classification: restricted, personal: true}
        dimension: {type: categorical}
```

### Write the two roles in access.yml 7 min

Each role lists `deny_classifications` and, for the books category manager, a `row_filter` in the semantic layer's filter syntax. Try both roles on a few queries; a refused query prints `REFUSED` and the reason.

```bash
# file: terminal
python tools/sl.py query --metrics net_sales --group-by order_line__category --month 2026-03 --role books_category_manager
python tools/sl.py query --metrics orders --month 2026-03 --role books_category_manager
```

The second query cannot apply the books filter (an order has no single category), so it is refused: the layer fails closed.

### Write the expectations: figures and refusals 11 min

In `tests/semantic_expectations.yml`, at least six cases: reference figures for each role from `reference_sql` written against the staging views (not the marts), and the refusals each role must get. Run `python tools/sl.py test`.

### Add the test to CI and commit 5 min

```bash
# file: terminal
python tools/ci_local.py
git add -A
git commit -m "Classified fields, two roles, expectations in CI"
python labs/kit/lab.py check 2.3     # in the course folder
```

### ✱ Stretch

Add an operations role and say which expectations it needs.

## Check yourself

1. Why is the reference SQL written on staging views and not on the marts?
2. Which of your rules is national guidance and which is the case organisation's own?
3. What would the books category manager see if the layer failed open on `orders`?
