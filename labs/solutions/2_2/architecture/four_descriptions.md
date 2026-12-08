# Four architecture descriptions

Four teams describe where their business logic lives. For each, say which it is:

- **S**: a semantic layer (metrics and joins defined once, in code, served to every tool through one interface)
- **D**: a dimensional model only (facts and dimensions in the warehouse; every tool writes its own aggregation)
- **B**: a BI tool's internal model (definitions live inside one dashboard tool and serve only that tool)

Then give the one sentence of the description that decided it.

1. "Our marts are star schemas: fact tables at line grain, conformed dimensions for buyer and seller. Analysts query them in SQL and each dashboard computes its own totals from the facts."
2. "Metrics are YAML files in the analytics repository, reviewed by pull request. The dashboards, the spreadsheet add-in and the notebook client all send metric names and dimensions to the same service, which writes the SQL."
3. "The reporting team built calculated fields and relationships in the dashboard tool's data model. The finance spreadsheet copies the figures by hand each month because it cannot connect to that model."
4. "We have star schemas in the warehouse and a metric registry in code; our notebooks call the registry, but the main dashboard tool still uses its own calculated fields, copied from the registry once in January."

| # | S, D or B | The sentence that decided it |
|---|---|---|
| 1 | D | "each dashboard computes its own totals from the facts": the definitions of the metrics are repeated in every tool |
| 2 | S | "all send metric names and dimensions to the same service, which writes the SQL": one definition, one interface, every tool |
| 3 | B | "calculated fields and relationships in the dashboard tool's data model" that another tool "cannot connect to" |
| 4 | S for the notebooks, B for the main dashboard | "still uses its own calculated fields, copied from the registry once" |

Description 4 is two things at once. Say which risk it carries, in one sentence.

Risk of description 4: the copy in the dashboard tool drifts from the registry at the first
change of definition, and the two disagree without any test noticing, which is the
three-numbers problem of Day 1 again. Every tool must read from the one interface.

## Segregation of duties

Each description has an owner: the analytics engineer for the semantic layer, the data engineer for the dimensional model, the dashboard author for the BI model. A change to any of them is reviewed by someone other than its author.
