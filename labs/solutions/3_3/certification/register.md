# Dashboard register

Every dashboard, its status, its owner, and for exploratory ones the date by which it is
certified or removed. A certified dashboard reads only from the semantic layer, names the
role it is read as, and passes `python tools/dash.py lint`.

| Dashboard | Status | Owner | Role | Review by | Why this status |
|---|---|---|---|---|---|
| finance | certified | the finance lead | finance_analyst | not needed | every tile is a metric of the semantic layer |
| category_books | certified | the books category manager | books_category_manager | not needed | every tile is a metric; the role's row filter keeps it to books |
| operations | certified | the operations lead | operations_analyst | not needed | the cash tile now reads cash_collected, which counts each payment once; the SQL that joined payments to lines (a fan-out) is gone |
| operations_explore | exploratory | the operations lead | operations_analyst | 2026-09-30 | lines per order is a question, not an agreed metric; its SQL is shown with an exploratory banner and is not listed among certified dashboards |

## What changed and why

The operations page was marked certified because it rendered. Two of its tiles had their
own SQL, and one of them summed payments joined to order lines: the fan-out of Lab 1.4,
back on a page people trust. Lint now fails any certified dashboard with its own SQL, and
CI runs lint on every pull request, so a page cannot be certified by editing one word.

## Segregation of duties

The dashboard author asks for certification; the metric owner grants it. An author never certifies their own dashboard, and the register records both names by role.
