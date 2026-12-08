# Routing memo: which questions may go to natural-language querying

To: the finance lead, the books category manager, the operations lead, the data protection
officer. From: the analytics engineer. Evidence: reports/nlq_report.md, runs/probes.jsonl.

## The tolerance

At most 5% wrong figures for any question type routed without confirmation, judged on the upper
end of the 95% interval, not on the observed rate. The finance lead set it, because finance
figures go to the monthly close; the books category manager accepted it for books questions.

## The evidence, and how sure it is

Model: standin. These figures came from the course's scripted stand-in, not from a language
model: this memo is a rehearsal of the decision, not the decision. Ten questions per type is
also too few for the tolerance: with ten of ten correct, the Wilson interval still allows an
accuracy as low as 72% (a wrong-answer rate up to 28%). Showing a wrong-answer rate below 5%
with every answer correct takes about 73 questions of that type.

## Decision by question type

| Type | Semantic: correct of n | 95% interval | Upper bound of the wrong-answer rate | Decision | Safeguards |
|---|---|---|---|---|---|
| total | 9 of 10 | 60% to 98% | 40% | route with confirmation | request and definition shown before the figure; role applied; audit log |
| breakdown | 10 of 10 | 72% to 100% | 28% | route with confirmation | request and definition shown before the figure; role applied; audit log |
| ratio | 8 of 10 | 49% to 94% | 51% | do not route | answered from a certified dashboard or by the analytics team |
| time | 7 of 10 | 40% to 89% | 60% | do not route | answered from a certified dashboard or by the analytics team |
| join | 9 of 10 | 60% to 98% | 40% | route with confirmation | request and definition shown before the figure; role applied; audit log |
| definition | 7 of 10 | 40% to 89% | 60% | do not route | the glossary entry is shown instead of a figure |

Decision is one of: route, route with confirmation (the asker sees the request and the
definition and confirms before the figure is shown), do not route.

No type is routed without confirmation: no upper bound is under the 5% tolerance. The confirmation
route starts only once the answer card is built that shows the request and the definition
before the figure (the safeguard still missing in safeguards/safeguards.md); until then, these
types are not routed either.

## Never routed, whatever the accuracy

Any question about restricted or personal fields (seller commission terms, buyer districts and
contact fields): the access rules refuse them for most roles, and no accuracy figure makes it
right to send their names or values to a generative AI tool. Figures for the monthly close and
any figure published outside the organisation come from the certified dashboards, with a named
owner, not from a typed question.

## What would change this decision

A run against the model that would actually be used (not the stand-in), with at least 73 new
questions per type that no example repeats, written by someone other than the person who wrote
the glossary. A change to the definition of net sales or net revenue, a new model version, or a
change to the glossary or examples means a new run before the routes stay as they are.

## Segregation of duties

The analytics engineer changes metric definitions and the glossary by pull request; the finance
lead (finance metrics) or the operations lead (operations metrics) reviews and merges, and the
author never merges their own change. The access rules change only by pull request reviewed by
the data protection officer. The tolerance belongs to the finance lead; the analytics engineer
who runs the evaluation may propose a change but may not set it.
