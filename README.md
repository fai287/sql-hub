# SQL Hub

A web-based, Codility-style practice platform for **SQL analytics-engineering** interview questions. Solve in a Monaco editor, hit Run, see your output diffed against expected.

## Stack

- **Backend:** FastAPI
- **SQL runner:** DuckDB (in-memory, Postgres-compatible syntax)
- **Frontend:** Vanilla HTML/JS + Monaco editor (CDN), `marked` for prompt rendering

## Quick start

```bash
./run.sh
# open http://127.0.0.1:8000
```

`run.sh` creates `.venv`, installs `requirements.txt`, and starts uvicorn with reload.

## Question type

| Type  | Editor | Runner                                 | Submission format           |
|-------|--------|----------------------------------------|-----------------------------|
| `sql` | SQL    | DuckDB in-memory; schema + seed loaded | A single `SELECT` statement |

Each question loads its schema and per-test seed data into an in-memory DuckDB
database, runs your `SELECT`, and compares the result against the expected output.

## Question bank (seed)

- **Telecom 10-min clients** (the Codility/Safaricom sample)
- **Second highest distinct salary**
- **Longest consecutive-day login streak** (gaps-and-islands)
- **Funnel conversion**, **YoY growth**, **cohort retention**, **median latency**,
  **pivot monthly revenue**, **missing IDs**

## Adding a new question

Drop a JSON file in `backend/questions/`. Schema:

```json
{
  "id": "sql_my_question",
  "type": "sql",
  "title": "Short title",
  "difficulty": "easy|medium|hard",
  "tags": ["join", "window-function"],
  "prompt": "Markdown problem statement.",
  "starter_code": "-- starter shown in editor",
  "schema_sql": "CREATE TABLE ...;",
  "test_cases": [
    {
      "name": "case 1",
      "is_sample": true,
      "seed_sql": "INSERT INTO ...;",
      "expected_columns": ["col1", "col2"],
      "expected_rows": [["a", 1]],
      "order_matters": true
    }
  ],
  "reference_solution": "SELECT ..."
}
```

Cases with `is_sample: true` are shown in the UI; the rest are hidden and only
affect pass/fail. When `order_matters` is false, rows are sorted before comparison.

## Self-test

`tests/check_solutions.py` exercises every question with its reference solution:

```bash
./.venv/bin/python -m tests.check_solutions
```

## Project layout

```
sql_hub/
├── api/
│   └── index.py             Vercel serverless entrypoint (exposes ASGI app)
├── backend/
│   ├── main.py              FastAPI app & routes
│   ├── loader.py            Question JSON loader
│   ├── runner_sql.py        DuckDB-based runner
│   └── questions/*.json     Question bank
├── frontend/
│   ├── index.html           Question list
│   ├── question.html        Workbench (prompt + Monaco + results)
│   ├── cheatsheet-sql.html  SQL reference
│   └── style.css
├── tests/check_solutions.py Reference-solution self-test
├── vercel.json
├── requirements.txt
└── run.sh
```

## Deploying to Vercel

The app runs as a Python serverless function on Vercel:

- `api/index.py` — exposes the FastAPI ASGI `app` (Vercel auto-detects it).
- `vercel.json` — rewrites all routes to the function and bundles `backend/` + `frontend/`.
- `requirements.txt` — FastAPI, DuckDB, Pydantic (all serverless-friendly).

Deploy by importing the GitHub repo at [vercel.com/new](https://vercel.com/new) (zero
config), or with the CLI:

```bash
npm i -g vercel
vercel        # preview
vercel --prod # production
```

## Security note

The SQL runner executes user-submitted `SELECT` statements against a fresh,
in-memory DuckDB instance with only the question's seed data — there is no
persistent or shared state between submissions.
