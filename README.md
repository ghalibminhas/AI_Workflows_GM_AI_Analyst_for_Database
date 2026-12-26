# AI Analyst

An AI data analyst that runs inside Claude Code and answers business questions about Beam's data. Beam is a media app where users browse, listen to and read content on free, monthly and annual plans. You ask a question in plain words; the analyst frames it, profiles the data, analyses it with SQL and Python, checks its own work and hands back a written brief.

## How It Works

1. **Frame** - Pins the question, the decision it informs and the audience
2. **Profile** - Describes each table from the data and writes it down
3. **Analyse** - Queries the database and writes SQL and Python that can be rerun, where every number carries a comparison
4. **Validate** - Peer reviews its own work: mechanics first, then reasoning
5. **Deliver** - Writes a brief with the recommendation first and a Checks section

## Setup

### Prerequisites

- Python 3.10 or 3.11
- [Poetry](https://python-poetry.org/docs/#installation)
- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview)
- [MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox), which connects Claude Code to the database
- A read-only login for Beam's Postgres database

### Installation

1. **Install Poetry** (if not already installed):
   
   **Windows (PowerShell)**:
   ```powershell
   (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
   ```
   
   **macOS/Linux**:
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```
   
   After installation, restart your terminal. If `poetry` command is not found:
   - **Windows**: Add `%APPDATA%\Python\Scripts` to your system PATH
   - **macOS/Linux**: Add `export PATH="$HOME/.local/bin:$PATH"` to your `~/.bashrc` or `~/.zshrc`

2. **Install dependencies**:
   ```bash
   poetry install
   ```

3. **Connect the database**: create `.mcp.json` in the repo root, with `command` set to the path of the Toolbox program on your machine:
   ```json
   {
     "mcpServers": {
       "course-db": {
         "type": "stdio",
         "command": "/path/to/toolbox",
         "args": ["--prebuilt", "postgres", "--stdio"],
         "env": {
           "POSTGRES_HOST": "${POSTGRES_HOST}",
           "POSTGRES_PORT": "${POSTGRES_PORT}",
           "POSTGRES_DATABASE": "${POSTGRES_DATABASE}",
           "POSTGRES_USER": "${POSTGRES_USER}",
           "POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}"
         }
       }
     }
   }
   ```
   Set the five `POSTGRES_*` values as environment variables, then restart your terminal or editor. Claude Code does not read them from a `.env` file. Git ignores `.mcp.json` and `*.env` files, so neither is committed.

4. **Start Claude Code**:
   ```bash
   claude
   ```
   Run `claude` from the repo root so it picks up the project's skills and instructions. Approve `course-db` when asked, and check with `/mcp` that it is connected.

## How the agent is put together

There is no framework and no Python program controlling the model. The agent is a Claude Code project:

- **An entry-point skill:** `.claude/skills/analyst/SKILL.md` lists the five steps in order, and `/analyst <question>` runs them.
- **Routing lines:** a few lines in `AGENTS.md` say which skill handles which kind of request. A business question runs the full chain, a file to check goes to Validate, and finished results go to Deliver.
- **One skill per step:** each step is its own skill under `.claude/skills/`.
- **A knowledge folder:** `knowledge/beam/` holds one YAML note per table (Profile writes these), a file of known quirks, and a corrections file the agent reads before every run and adds to when you correct it.
- **Helpers:** small Python modules in `helpers/`. Claude writes the queries and the analysis script, and the arithmetic runs in SQL and Python, never in the model's head.
- **One output folder per question:** the brief, the charts, and the queries and script that produced the numbers, so anyone can rerun it.

## What is included

All five steps are in place: Frame, Profile, Analyse, Validate and Deliver, each in its own folder under `.claude/skills/`. `/analyst` runs them in order, and each one also works alone. [The reference repo](https://github.com/Future-Proof-DS/ai-analyst) holds the course's finished version, for comparison.

Before touching any data, the analyst reads `knowledge/beam/`, which holds a note on each table, the known quirks of Beam's data and any corrections it has been given. A table without a note is profiled first.

## Project Structure

```
ai-analyst/
├── data/                 # CSV exports of some tables, not used by the skills
├── knowledge/beam/       # Table notes (YAML), known quirks and corrections
├── helpers/              # Shared Python helpers for analysis scripts
├── outputs/              # One folder per question (not tracked)
├── .claude/              # Skills for Claude Code
└── pyproject.toml        # Dependencies
```

## Data

The analyst queries these tables in the database. The data ends on 2026-09-24.

- `users`: 31,165 rows, one per user
- `subscriptions`: 30,747 rows, one per subscription
- `payments`: 144,065 rows, one per payment, from 2022-01-12
- `trials`: 2,073 rows, one per trial
- `sessions`: about 4.3 million rows, one per user session, from 2022-01-12
- `marts.user_activity_metrics`: 998 daily rows of active user counts (dau, wau, mau)

The database also holds `marts.user_revenue_summary`, `ml.churn_snapshot` and `ml.trial_snapshot`, which have no note in `knowledge/beam/` yet.

`data/` is not in the repo, and the skills do not need it. Locally it can hold CSV exports of the same tables, except that `sessions` is missing and `payments.csv` starts on 2025-01-01.

---

*Future Proof Data Science - Teaching data scientists to optimize workflows with AI*
