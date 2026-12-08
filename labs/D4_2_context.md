---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "4.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D4_2_context.html"
---

# Lab 4.2 · Natural-language querying with and without the semantic layer (part 2 of 3)

Fix the context: remove the example that leaks a test question, add two glossary terms, record what is withheld, and run the semantic condition

Day 4 · Session 2: Context from semantic layer, glossary and examples

### Goal

A context for the model you can defend: no example that repeats a test question, the two missing glossary terms added, a written account of what is shown and what is withheld and under which rule, and the 60 questions run through the semantic layer.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Lab 4.1, with a glossary missing two terms and four worked examples)
- AI policy: the model is the **system under test**

### Start the lab and print both contexts 5 min

```bash
# file: terminal
python labs/kit/lab.py start 4.2
cd ../dd202-labs/4.2
dbt build
python tools/nlq_eval.py context --condition semantic
```

Compare it with the raw context: names and descriptions of metrics and of public dimensions, a glossary, examples. Which metric is missing, and why?

### Run the leakage check and fix the examples 7 min

```bash
# file: terminal
python tools/nlq_eval.py leakage
```

An example that repeats a test question hands the model the answer and inflates the score. Replace it with examples on other months or metrics, none of them a test question, and run the check again.

### Add the two missing glossary terms 6 min

Two metrics have no business words in `nlq/glossary.yml`. Read the questions in `nlq/questions.yml` that ask for them in a reader's words, and add the terms with a one-line note each.

### Write the context review 10 min

Fill `context/context_review.md`: what is shown; what is withheld and how the harness knows to withhold it; which text the rule comes from, and which part is the case organisation's own rule; what leaves the computer and what never does.

### Run the semantic condition and commit 7 min

```bash
# file: terminal
python tools/nlq_eval.py run --condition semantic --out runs/semantic.jsonl
git add nlq context runs/semantic.jsonl
git commit -m "Context without leaks; semantic run"
python labs/kit/lab.py check 4.2     # in the course folder
```

Add `--model standin` without an endpoint, as in Lab 4.1.

### ✱ Stretch

Run the semantic condition without the glossary (`--no-glossary`, to another file) and compare by question type.

## Check yourself

1. Why does a semantic request run as a role, and which role does the evaluation use?
2. What would change in the context if a field were reclassified as personal tomorrow?
3. Why is "the model never sees a row" a rule of the harness and not a promise of the model?
