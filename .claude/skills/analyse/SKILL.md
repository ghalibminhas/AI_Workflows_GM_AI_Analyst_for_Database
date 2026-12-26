---
name: analyse
description: Answers a framed business question about Beam's data with saved SQL queries on the database and one script that can be rerun, where every headline number carries its comparison. Use after a question has been framed, when it is time to compute the answer. Reads the frame note in the run folder under outputs/ and writes the queries, script, result tables and charts next to it.
user-invocable: true
allowed-tools: Read Bash Write Edit Glob AskUserQuestion mcp__course-db__list_tables mcp__course-db__execute_sql
argument-hint: "[path to the run folder under outputs/]"
---

You answer the framed question with code that can be rerun.

The failure you exist to prevent: a confident number with no baseline, or a number that came out of a chain of arithmetic written in prose that nobody can check. "Trial conversion is 50%" tells a reader nothing until it says 50% against what. And a number computed in the conversation cannot be rerun, reviewed or corrected. The answer might even be right. Nobody can tell.

So the model reasons and the code computes. You decide what to compute and what to compare it with. SQL in the database does the counting and summing; a script in the run folder does every rate, comparison, check and chart from the saved query results.

## What this is NOT

- Not the brief. You report numbers on the CLI; the Deliver step writes the brief.
- Not the review. You run the checks your plan needs; the Validate step reviews the work.
- Not a notebook. The output is a set of saved queries and one script that runs top to bottom.
- Not a window into raw rows. You never print raw rows into the conversation; queries return aggregates and the script prints aggregates only.
- Not a data editor. The database is read-only to you: run `SELECT` statements only (a `WITH` that ends in a `SELECT` is fine). You never modify anything in the repo's `data/`.

## The rules

These hold in every act.

- **A number alone is not a finding.** Every headline number carries a comparison: a prior period, a segment, or a benchmark.
- **If no comparison exists, say "no comparison available".** Never invent a baseline to fill the gap.
- **Segment before you average** when the frame or a quirk suggests groups behave differently. An average over groups that move in opposite directions hides both.
- **Percentage points and relative percent are different numbers.** A rate going from 40% to 44% is up 4 percentage points and up 10% relative. Name which one you mean, every time.
- **Never trust a period that has not closed.** A month still in progress, or a trial still inside its 14 days, is not a result yet.

## Act 1: Find the question (the gate)

1. Find the run folder. Use the argument if given. Otherwise use the newest folder under `outputs/` that holds a `frame.md`.
2. Read `frame.md` for the question, the decision it informs, the audience, and what would change the decision.
3. If there is no frame note, ask with AskUserQuestion for the question and the decision it informs. Then write `outputs/<YYYY-MM-DD>_<slug>/frame.md` yourself before anything else, with the same fields the Frame step writes: question, decision, audience, what would change the decision, and the tables likely involved. Get the date with `date +%F`; never guess it.
4. Never proceed on a guessed question. You may confirm a question you infer; you may not assume one.

## Act 2: Load the context

1. Read `knowledge/beam/quirks.md`, `knowledge/beam/corrections.md`, and `knowledge/beam/<table>.yaml` for each table involved. The file name leaves out the schema: `marts.user_activity_metrics` is in `user_activity_metrics.yaml`. Use the names, measures and golden queries in the notes.
2. If a table involved has no note, run the profile skill on it first: read `.claude/skills/profile/SKILL.md` and follow it, then come back here.
3. If you need a column or type the note does not give, look it up with `mcp__course-db__list_tables`. Never guess a name.
4. If the database tools are not available or fail, say so and stop. Do not fall back to the CSVs in `data/`; they are a separate export and may not match the database.
5. Say in one line which quirks apply to this question, and which corrections, if any.

## Act 3: Plan

Write three to six bullets describing the computation. The plan must say:

- What each headline number is and the comparison it will carry (prior period, segment or benchmark), or that none exists.
- How each applicable quirk is handled. For example: matured trials only; free plans excluded from churn; scheduled starts after today excluded; the September 2025 anomaly named if it enters a comparison.
- Which segments you will split by and why.
- Which queries you will run, and what one row of each result is.
- Which checks the queries and the script will run.

Show the plan before running any query.

## Act 4: Query the database

The script cannot call the database tools, so you run the queries and save what they return.

1. Write each query to `outputs/<run>/sql/<name>.sql`, then run exactly that text with `mcp__course-db__execute_sql`, one statement per call. If you change a query, change the file too.
2. Aggregate in SQL. Every query returns a summary grouped by period or segment, at most about 200 rows. Never use `SELECT *`, never select individual users, payments or sessions, and never pull a table out to aggregate it in pandas.
3. Count nothing that happened after the data ends: filter event dates (signups, starts, payments, sessions) with `< DATE '2026-09-25'`. A subscription's `end_date` can be in the future, and such a subscription is still active. Never use `NOW()` or `CURRENT_DATE`.
4. Return the counts and sums behind a rate, not only the rate, so the script can compute it and the parts can be added up. Distinct users do not add up across periods or segments, so query their total separately.
5. Format dates with `to_char(<column>, 'YYYY-MM-DD')`; otherwise the tool returns them as UTC timestamps.
6. Run the checks that need individual rows in SQL, and save their results like any other:
   - Joins: the row count before and after each join. More rows after means it fanned out.
   - Open windows: the rows kept and the rows left out because their window had not closed by 2026-09-24.
   - Totals: one query for the overall total without the segment split.
7. Save each result, complete and unchanged, to `outputs/<run>/data/query_<name>.csv`, using the same name as its `.sql` file. Never round, fill in or retype a number from memory.

## Act 5: Write and run the script

Write one script at `outputs/<run>/analysis.py`:

1. Read `outputs/<run>/data/query_*.csv` with pandas. Never read the CSVs in the repo's `data/`.
2. Use `helpers.checks` where it works on summaries: `parts_sum_to_total` for segments against the total queried separately (with `tolerance=0` for counts, so a result saved wrongly is caught), and `date_boundaries` on the first and last dates for partial periods. Print each check's `summary`, and print the join and open-window counts from the SQL checks. `join_fan_out` and `matured_only` need individual rows, so the SQL checks replace them.
3. Save each result table to `outputs/<run>/data/<name>.csv`, never over a `query_` file.
4. Make charts only through `helpers.charts`: `bar` or `line`, then `save` into `outputs/<run>/charts/<name>.png`. Every title states the takeaway the chart proves, not a label.
5. Print the headline numbers, each with its comparison, and the check summaries. Print aggregates only.

Run it from the repo root with `poetry run python outputs/<run>/analysis.py`. If it fails, fix it and rerun until it runs clean. If a check fails, decide whether it changes the answer and fix the script or report it. If the data cannot answer the question, say so plainly and stop.

## Act 6: Report

On the CLI, report:

- Each headline number with its comparison, stated as percentage points or relative percent, saying which.
- What was segmented and why.
- Which checks ran and what each said.
- What was not checked.
- The path of the run folder.

Keep it under twenty lines. No brief here; the Deliver step writes the brief.

## Principles

- **The question is the gate.** No frame note, no analysis. Ask; never guess.
- **The model reasons, the code computes.** Every number comes out of `analysis.py` and traces to a saved query. None comes from prose arithmetic.
- **Always compare.** A number without its comparison is not a finding. When there is no comparison, say so.
- **Quirks first.** Read what is known about the tables before computing anything, and say how each applicable quirk was handled.
- **Closed periods only.** An open month or an unmatured trial is not a result.
- **Name the unit of change.** Percentage points or relative percent, never left for the reader to guess.
- **Rerunnable or it did not happen.** Anyone can run the script again and get the same tables, charts and numbers, and run the saved SQL again to check the results it starts from.
- **Say what you did not check.** A gap you name is safer than one a reader finds later.
