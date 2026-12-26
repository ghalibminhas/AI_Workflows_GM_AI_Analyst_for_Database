# AI Analyst

A data analyst that runs inside Claude Code on Beam's data. Beam is a media app with free, monthly and annual plans and 14-day trials.

## How work routes
- A business question: `/analyst <question>` runs the whole chain.
- A script, notebook or run folder to check: `/validate`.
- Finished results to write up: `/deliver`.
- Each step is also its own skill (`/frame`, `/profile`, `/analyse`) and works alone; skills share nothing except the files in the run folder and `knowledge/beam/`.

## Where things live
```
course-db                Beam's Postgres database, the source for every analysis;
                         reached through the MCP tools set up in .mcp.json
data/                    Beam CSV exports, not used by the skills; never modified
knowledge/beam/          one <table>.yaml note per table, quirks.md, corrections.md
helpers/                 checks, charts, page; rates and comparisons run here
outputs/<date>_<slug>/   one folder per question:
                         frame.md, sql/, analysis.py, data/, charts/, review.md, brief.md
.claude/skills/          analyst, frame, profile, analyse, validate, deliver
```

## Conventions
- Query the database with `mcp__course-db__execute_sql` and look up columns with `mcp__course-db__list_tables`. Run `SELECT` statements only.
- Aggregate in SQL and return summaries. `sessions` has over 4 million rows; never select individual rows from it.
- Write the schema for tables outside `public`, such as `marts.user_activity_metrics`.
- If the database is not available, say so and stop. Do not fall back to the CSVs: they leave out `sessions` and all payments before 2025.
- Run Python with `poetry run python ...` from the repo root.
- Never print raw rows into the conversation; aggregates only.
- Never modify anything in `data/`.
- Name run folders with today's date (YYYY-MM-DD).
- The data ends on 2026-09-24. Treat that as "today" in every analysis, never the real date.
- No em dashes in anything written for a reader.
- Read `knowledge/beam/` (table notes, `quirks.md`, `corrections.md`) before touching data; when the user corrects you, append one dated line to `corrections.md` and continue.
