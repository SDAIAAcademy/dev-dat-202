"""Write assessments/bank.json, the public practice questions, and audit them.

    python labs/_tools/make_bank.py            write the bank and print the audit
    python labs/_tools/make_bank.py --check    audit only; exit 1 on a problem

Every question is set on the support desk (the decks' parallel example) or on a general
situation, never on a figure or answer of the marketplace labs. Figures quoted come from
labs/_tools/slide_examples.py and labs/_tools/wilson_figures.py. The audit counts questions per
outcome, the positions of the right answers, how often the right answer is the longest or the
shortest option, and the balance of true and false keys.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assessments" / "bank.json"

# (id, day, session, lo, level, prompt, [(option, misconception or "" for the key)], explanation)
SINGLE = [
    ("d1-bridge-step", "day1", 1, "LO2", "apply",
     "The support desk builds a bridge from its own count of tickets resolved in March to the quality dashboard's count. One step changes both the clock that closes the month and the spam filter. What should the analyst do?",
     [("Keep the step, since the bridge still lands on the other figure", "A bridge that lands but changes two rules in one step cannot say which rule caused how much"),
      ("Split it into two steps, one rule each", ""),
      ("Drop the step and note the gap as unexplained", "Leaves a known cause unexplained instead of measuring it"),
      ("Average the two rules' effects", "Effects of rules are measured by changing them one at a time, not estimated")],
     "Each step must change one rule so that each difference has one cause."),
    ("d1-choice-error", "day1", 1, "LO2", "understand",
     "Which difference between two support dashboards is a choice of definition rather than an error?",
     [("One closes the month in UTC, the other in local time", ""),
      ("One counts each ticket once per message", "Counting a ticket per message is a join error, not a definition"),
      ("One counts the test tickets that the developers created last month", "Test tickets are no one's work; counting them is an error"),
      ("One sums a text column without casting it", "A missing cast is a defect, not a definition someone chooses")],
     "Either clock is defensible, so the desk's owner must decide which one closes the month."),
    ("d1-grain-test", "day1", 4, "LO2", "apply",
     "A model of goodwill credits is meant to have one row per credit. Which test catches a join that fans it out?",
     [("not_null on the amount", "A repeated row still has an amount; not_null cannot see repeats"),
      ("A row count that must be above zero after every build", "A fanned-out model has more rows, so the count still passes"),
      ("accepted_values on the queue column", "Repeated rows have valid queues; this tests values, not grain"),
      ("unique and not_null on the credit's key", "")],
     "A key that must be unique at the stated grain fails as soon as any credit appears twice."),
    ("d1-ratio-type", "day1", 3, "LO2", "apply",
     "The desk wants the share of resolved tickets reopened within seven days, correct by queue, by week and by month. How should it be defined?",
     [("A ratio: reopened over resolved", ""),
      ("As the average of a per-ticket reopened flag", "An average of a flag works only on one table and cannot reuse the two metrics' filters and dates"),
      ("As a cumulative metric over seven days", "A running total answers how many so far, not a share"),
      ("As each queue's share, averaged over the queues", "Averaging queue shares weighs a small queue like a large one")],
     "A ratio metric divides the two sums at whatever grain is asked, so it is right by any dimension."),
    ("d2-source-side", "day2", 1, "LO2", "apply",
     "A reconciliation test for monthly credits reads its source side from the staging model of credits. What is the risk?",
     [("The test runs too slowly to keep in CI on every pull request", "Speed is not the problem; the test cannot see a class of errors"),
      ("Staging errors sit on both sides and cancel out", ""),
      ("The test fails every month", "Both sides share the same steps, so it tends to pass, not fail"),
      ("The test needs a tolerance", "Sums of the same decimals match to the cent; a tolerance hides errors")],
     "The source side must read the raw extract and apply its own casts and filters, or it tests the model against itself."),
    ("d2-architecture", "day2", 2, "LO1", "understand",
     "\"Handling time is a calculated field in the staffing workbook. The quality team copied the formula into its own workbook and changed the rounding.\" What kind of model holds this definition?",
     [("A semantic layer", "A semantic layer holds one definition outside every tool and serves it by name"),
      ("A dimensional model", "A dimensional model holds tables at a grain, not a calculated field in a tool"),
      ("A BI tool's internal model, one copy per workbook", ""),
      ("An open interchange document", "Nothing is exported; each tool keeps its own copy")],
     "The definition lives inside each tool's files and has already drifted: a BI tool's internal model."),
    ("d2-entity", "day2", 2, "LO3", "apply",
     "In the desk's semantic model, fct_credits has a column ticket_id and fct_tickets has one row per ticket. How should ticket_id be declared on fct_credits?",
     [("As a primary entity named ticket", "Primary means one row per value here; credits are not the tickets table"),
      ("As a categorical dimension of credits", "A dimension cannot be used to plan a join"),
      ("As a time dimension", "A ticket identifier is not a time"),
      ("As a foreign entity named ticket", "")],
     "Foreign on the credits side and primary on the tickets side tell the engine the join is many-to-one."),
    ("d2-fail-closed", "day2", 3, "LO3", "apply",
     "The queue Q3 lead's role has a row filter on ticket__queue. She asks for messages by day, and messages have no path to a queue. What should the semantic layer do?",
     [("Answer without the filter", "Answering without the filter shows every queue: the layer fails open"),
      ("Return an empty table", "An empty table looks like a real answer and hides that the rule could not apply"),
      ("Refuse the request and log the reason", ""),
      ("Apply the filter to the nearest column called queue", "Guessing a join the model does not declare can fan out or leak")],
     "A rule that cannot be applied must stop the request; refusing with a logged reason fails closed."),
    ("d2-rollup", "day2", 4, "LO3", "apply",
     "A rollup holds credits by local day and queue. Which request may it answer?",
     [("Credits by month and queue", ""),
      ("Distinct tickets with a credit in March", "Distinct counts by day cannot be added into a month"),
      ("Credits by hour", "The rollup has no hour; a finer grain cannot be rebuilt from it"),
      ("Credits by buyer segment", "Buyer segment is not in the rollup, so the request needs the detail tables")],
     "Credits are a sum, month is coarser than day, and queue is in the rollup."),
    ("d3-export", "day3", 1, "LO1", "apply",
     "The desk exports its semantic model to an open interchange document. A month-to-date metric appears with the same expression as the daily metric it is built on. What would a tool reading only the document show?",
     [("The month-to-date figure, correctly", "The window is not in the expression, so the tool cannot compute it"),
      ("An error, since the metric is incomplete", "The expression is valid; nothing tells the tool it is incomplete"),
      ("The daily figure under the month-to-date name", ""),
      ("Nothing, since cumulative metrics are not exported", "The metric is exported; only its window is missing")],
     "With only the daily expression, a tool computes the daily sum and labels it month to date: right name, wrong figure."),
    ("d3-certified", "day3", 3, "LO4", "apply",
     "A certified desk page has a new tile with its own SQL, and CI now fails. The question has no agreed definition yet. What is the right fix?",
     [("Mark the whole page as exploratory so CI passes again", "CI passes, and the team loses its certified page"),
      ("Add the page to a list of exceptions", "An exception switches the rule off for the next SQL tile too"),
      ("Delete the tile", "The question moves to a spreadsheet, and its owner was not asked"),
      ("Move the tile to an exploratory page, owned and dated", "")],
     "The certified page stays certified and the open question stays visible, with an owner and a date."),
    ("d3-role-filter", "day3", 2, "LO4", "understand",
     "Where should the restriction \"queue Q3 only\" for the Q3 lead live?",
     [("In the role's row filter", ""),
      ("In a where on every tile of her pages", "A tile's filter is copied or removed with the tile; it is not a control"),
      ("In the metric's filter", "The metric serves every role; a queue filter there hides other queues from everyone"),
      ("In a mart built only for queue Q3", "A mart per queue multiplies definitions, the drift the layer exists to stop")],
     "The role's filter applies to every request as that role, on any page, and is pinned by tests."),
    ("d3-test-after-change", "day3", 4, "LO4", "apply",
     "After an approved change to tickets_resolved, an expectation that pinned the old March figure fails. What belongs in the pull request?",
     [("Delete the expectation", "Deleting it leaves the new rule untested"),
      ("Widen the expectation's tolerance until the new figure passes", "A wider tolerance hides this change and every later error of its size"),
      ("Update its reference SQL to the new rule, with a reason", ""),
      ("Skip it until next month", "A skipped test is a deleted test that still looks present")],
     "The test keeps checking the metric against the new rule, and the reviewer sees why it changed."),
    ("d3-merge", "day3", 4, "LO4", "understand",
     "Who should merge a pull request that changes the definition of a certified metric?",
     [("The author, once CI is green", "CI checks the tests, not whether the change is what the owner asked for"),
      ("Anyone with write access", "Write access is not review"),
      ("The author, after asking the owner by message", "A message is not a recorded review of the diff"),
      ("A reviewer who did not write it, after reading the evidence", "")],
     "Segregation of duties: the author never merges their own change to a definition."),
    ("d4-plausible", "day4", 1, "LO5", "understand",
     "Which wrong answer from a query tool is most likely to do harm?",
     [("A query that does not run", "An error stops the reader; nobody reports it as a figure"),
      ("A figure 7% too high because spam was counted", ""),
      ("A figure nearly three times too high from a fan-out", "A figure that far off is usually questioned before it is used"),
      ("A refusal because a field is personal", "A refusal is the intended behaviour, not a wrong answer")],
     "A figure close to the right one is believed and goes into reports."),
    ("d4-context", "day4", 2, "LO5", "apply",
     "Which item may go into the context the desk sends to a hosted model?",
     [("The name and description of the public queue dimension", ""),
      ("Ten sample rows with the e-mail removed", "Rows never leave the computer, whatever columns are removed"),
      ("The name of the contact_email column, without values", "A personal field's name is withheld too; it invites requests for it"),
      ("Last month's results, so the model can check its own answers", "Results are data; they stay on the computer")],
     "Only names and descriptions of public fields are shown; no row or result is ever sent."),
    ("d4-leakage", "day4", 2, "LO5", "apply",
     "A worked example in the context asks \"How many tickets were resolved in March?\" and a test question asks \"Tickets resolved in March?\". What does this do to the evaluation?",
     [("Nothing, since the wording differs", "The request is the same; the model is shown the answer"),
      ("It inflates the measured accuracy", ""),
      ("It lowers the measured accuracy", "Seeing the answer helps the model on that question; it does not hurt"),
      ("It makes the run fail", "The run completes; the leak is silent, which is why a check is needed")],
     "An example that repeats a test question gives the model its answer, so the score overstates it."),
    ("d4-interval", "day4", 3, "LO5", "apply",
     "The desk's routing model got 19 of 20 test tickets right. What does the evidence support?",
     [("An accuracy of 95%", "One observed rate inside a wide range is not a guarantee"),
      ("An accuracy of about 99%", "That is the upper end of the range, not a finding"),
      ("Nothing at all: twenty tickets are too few to say anything", "A wide range is still evidence"),
      ("An accuracy likely between about 76% and 99%", "")],
     "The 95% Wilson interval for 19 of 20 runs from 76.4% to 99.1%."),
    ("d4-paired", "day4", 3, "LO5", "understand",
     "Two routing systems are run on the same 40 tickets: A gets 28 right, B 31. Which tickets decide whether B is better?",
     [("All 40", "Tickets both get right, or both get wrong, say nothing about the difference"),
      ("The tickets exactly one of the two got right", ""),
      ("The tickets both got wrong", "These show what neither can do, not which is better"),
      ("The 31 that B got right", "Some of those A also got right; they do not separate the two")],
     "Only the disagreements, 3 for A and 6 for B, tell the two systems apart."),
    ("d4-route", "day4", 4, "LO6", "apply",
     "Tolerance: 10% wrong. Evidence: 19 of 20 right, so the wrong-answer rate may be as high as 23.6%. No confirmation card exists yet. How should the question type be routed?",
     [("Route: 5% observed is inside 10%", "The decision must hold at the upper bound, not the observed rate"),
      ("Raise the tolerance to 25% and route", "The tolerance belongs to the owner and is set before the evaluation"),
      ("Do not route yet: more questions, then the card", ""),
      ("Route with confirmation from today", "Confirmation needs the card that shows the request; it does not exist")],
     "The upper bound is above the tolerance and the safeguard for a supervised route is not built."),
    ("d4-sample-size", "day4", 4, "LO6", "apply",
     "With every answer correct, about how many questions of a type are needed before the 95% Wilson interval keeps the wrong-answer rate under 10%?",
     [("10", "Ten of ten still allows a wrong-answer rate far above 10%"),
      ("20", "Twenty of twenty still allows about 16%"),
      ("35", ""),
      ("100", "Far more than needed when every answer is correct")],
     "From labs/_tools/wilson_figures.py: 35 questions, all correct."),
    ("d4-duties", "day4", 4, "LO6", "understand",
     "Who should set the tolerance for wrong figures on finance questions?",
     [("The finance lead, who owns the figures", ""),
      ("The engineer who runs the evaluation and writes the report", "The person who measures must not set the bar they are measured against"),
      ("The model's vendor", "The vendor does not answer for the organisation's figures"),
      ("Whoever writes the memo", "Writing the memo is not owning the figures")],
     "The owner of the figures sets the tolerance; the person who measures proposes routes."),
]

TF = [
    ("d1-tf-layers", "day1", 2, "LO2", "understand",
     "Removing test tickets once, in the mart every metric reads, is safer than removing them in each dashboard.", True,
     "A rule applied once where every consumer reads cannot be forgotten by the next consumer.",
     "Treats repeating a filter in every dashboard as equally safe"),
    ("d1-tf-spine", "day1", 4, "LO2", "understand",
     "A metric joined to a time spine shows 0 on days without rows, with nothing more to do.", False,
     "The spine gives every day a row; the empty days still need a value, and the compiled artifact must be checked for it.",
     "Assumes the spine alone fills empty days with zero"),
    ("d2-tf-cache", "day2", 4, "LO3", "understand",
     "A cache keyed only on the request can serve one role's filtered answer to another role.", True,
     "The role changes the answer, so it must be part of the cache key.",
     "Assumes the request alone determines the answer"),
    ("d2-tf-labels", "day2", 3, "LO3", "understand",
     "The marketplace's labels public, restricted and personal are the levels of the national Data Classification Policy.", False,
     "The policy's levels are Top Secret, Secret, Restricted and Public; the marketplace's register is its own rule, borrowing two of those names.",
     "Takes the case organisation's own register for the national text"),
    ("d3-tf-conformant", "day3", 1, "LO1", "understand",
     "A document dbt exports in an earlier version of the interchange format conforms to the specification's current draft.", False,
     "An earlier version has another shape; a reader written for the current draft must translate it.",
     "Treats any export in the format as conformant to its latest draft"),
    ("d4-tf-standin", "day4", 3, "LO5", "understand",
     "An accuracy measured with the course's scripted stand-in says nothing about how well a language model answers.", True,
     "The stand-in's error rates were set by the course; it rehearses the method only.",
     "Reads a scripted stand-in's figures as a measurement of a model"),
]


def build() -> dict:
    qs = []
    for qid, day, ses, lo, level, prompt, opts, expl in SINGLE:
        key = [i for i, (_, m) in enumerate(opts) if m == ""]
        assert len(key) == 1, qid
        qs.append({"id": qid, "type": "single", "prompt": prompt, "options": [o for o, _ in opts],
                   "correct": key, "explanation": expl, "misconceptions": [m for _, m in opts],
                   "lo": [lo], "day": day, "session": ses, "level": level, "pool": "practice", "weight": 1})
    for qid, day, ses, lo, level, prompt, truth, expl, why in TF:
        qs.append({"id": qid, "type": "tf", "prompt": prompt, "options": ["True", "False"],
                   "correct": [0 if truth else 1], "explanation": expl,
                   "misconceptions": ["", why] if truth else [why, ""],
                   "lo": [lo], "day": day, "session": ses, "level": level, "pool": "practice", "weight": 1})
    return {"format": "academy-bank", "version": 1, "questions": qs}


def audit(bank: dict) -> list[str]:
    problems, qs = [], bank["questions"]
    per_lo = Counter(q["lo"][0] for q in qs)
    singles = [q for q in qs if q["type"] == "single"]
    pos = Counter(q["correct"][0] for q in singles)
    longest = sum(1 for q in singles if len(q["options"][q["correct"][0]]) == max(map(len, q["options"])))
    shortest = sum(1 for q in singles if len(q["options"][q["correct"][0]]) == min(map(len, q["options"])))
    tf = Counter(q["correct"][0] for q in qs if q["type"] == "tf")
    print(f"questions: {len(qs)}; per outcome: {dict(sorted(per_lo.items()))}")
    print(f"single-answer key positions: {dict(sorted(pos.items()))}; key longest {longest} of {len(singles)}, shortest {shortest} of {len(singles)}")
    print(f"true/false keys: true {tf[0]}, false {tf[1]}")
    for lo in ("LO1", "LO2", "LO3", "LO4", "LO5", "LO6"):
        if per_lo[lo] < 3:
            problems.append(f"{lo}: {per_lo[lo]} questions, fewer than 3")
    if max(pos.values()) - min(pos.values()) > 2 or len(pos) < 4:
        problems.append("key positions are not spread")
    if longest > len(singles) * 0.35 or shortest > len(singles) * 0.35:
        problems.append("the key is the longest or shortest option too often")
    if abs(tf[0] - tf[1]) > 1:
        problems.append("true and false keys are not balanced")
    for q in qs:
        for i, m in enumerate(q["misconceptions"]):
            if (i in q["correct"]) != (m == ""):
                problems.append(f"{q['id']}: misconception {i} does not match the key")
    return problems


if __name__ == "__main__":
    bank = build()
    problems = audit(bank)
    for p in problems:
        print("PROBLEM", p)
    if "--check" not in sys.argv:
        OUT.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {OUT.relative_to(ROOT).as_posix()}")
    sys.exit(1 if problems else 0)
