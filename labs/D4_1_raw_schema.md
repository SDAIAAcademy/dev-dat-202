---
course: "Analytics Engineering and Semantic Layers"
code: "DEV-DAT-202"
version: "2027.1.1"
lab: "4.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-202/labs/D4_1_raw_schema.html"
---

# Lab 4.1 · Natural-language querying with and without the semantic layer (part 1 of 3)

Run the 60 questions against the raw tables, read the generated SQL of the wrong answers and confirm each one's failure category

Day 4 · Session 1: Text-to-SQL failure modes

### Goal

The 60 business questions answered over the raw tables, and eight wrong answers read line by line: what the generated SQL did, which failure category it falls in, and whether a reader would notice.

## What you need

- The course environment active; the lab's folder from the kit (the reference of Day 3, `nlq/questions.yml` and `tools/nlq_eval.py`)
- A model behind an OpenAI-compatible chat endpoint, if your trainer gives one: a hosted model on a free tier (the course downloads no model to your computer). Without one, the harness uses the course's scripted stand-in, whose accuracy is set by the course and measures nothing
- AI policy: the model is the **system under test**. Do not use an assistant to judge its answers: that is your job in this lab

### Start the lab and read what the model is shown 5 min

```bash
# file: terminal
python labs/kit/lab.py start 4.1
cd ../dd202-labs/4.1
dbt build
python tools/nlq_eval.py context --condition raw
```

Table and column names only, all as text. Which business rules of Day 1 does this context say nothing about?

### Run the 60 questions over the raw tables 6 min

With an endpoint, copy `.env.example` to `.env` and fill in its three lines (git ignores `.env`). Without one, add `--model standin`.

```bash
# file: terminal
python tools/nlq_eval.py run --condition raw --out runs/raw.jsonl
```

Each answer runs on your computer; its rows are compared with the reference answer through the semantic layer. Only the question and the context leave the computer, never a row.

### Read the SQL of eight wrong answers 14 min

Open `runs/raw.jsonl`. Pick eight wrong answers, at least one per category the harness used. For each, read the SQL in `reply`, compare `result_rows` with `reference_rows`, and fill a row of `failures/raw_review.md`: the harness's category, yours, and what the SQL did wrong in one line.

### Say which wrong answers look plausible 6 min

A failed query shows an error; a wrong figure that looks right goes into a report. Sort your eight: which would a finance reader notice, which would they believe?

### Commit 4 min

```bash
# file: terminal
git add runs/raw.jsonl failures
git commit -m "Raw-schema run and a review of eight wrong answers"
python labs/kit/lab.py check 4.1     # in the course folder
```

### ✱ Stretch

Point the harness at a model endpoint for ten questions (`--limit 10 --model endpoint`) and compare with the stand-in.

## Check yourself

1. Which failure category gives a figure off by a few percent, and which by several times?
2. Where would the model have had to learn that months are counted in local time?
3. If your run came from the stand-in, what may you say about language models from it?
