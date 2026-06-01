# SQL Hub

A web-based, Codility-style practice platform for **SQL analytics-engineering** and **PySpark / data-engineering** interview questions. Solve in a Monaco editor, hit Run, see your output diffed against expected.

## Stack

- **Backend:** FastAPI
- **SQL runner:** DuckDB (in-memory, Postgres-compatible syntax)
- **Spark runner:** PySpark in local mode (requires Java)
- **Frontend:** Vanilla HTML/JS + Monaco editor (CDN), `marked` for prompt rendering

## Quick start

```bash
./run.sh
# open http://127.0.0.1:8000
```

`run.sh` creates `.venv`, installs `requirements.txt`, and starts uvicorn with reload.

### Spark prerequisites

PySpark needs a JRE. On Debian/Ubuntu:

```bash
sudo apt install default-jre
```

If Java is missing, SQL questions still work; Spark questions will return a clear "Spark unavailable" error from the runner.

## Question types

| Type    | Editor  | Runner                                | Submission format            |
|---------|---------|----------------------------------------|------------------------------|
| `sql`   | SQL     | DuckDB in-memory; schema + seed loaded | A single `SELECT` statement  |
| `spark` | Python  | Local SparkSession + input DataFrames  | Define `solve(spark, **dfs)` |

For Spark questions, your file must define a top-level function:

```python
def solve(spark, events):     # parameter names match input_datasets keys
    ...
    return result_dataframe
```

The runner builds each input DataFrame from the question's `input_datasets` and passes them as keyword arguments. Return a DataFrame (not collected rows).

## Question bank (seed)

- **SQL — telecom 10-min clients** (the Codility/Safaricom sample)
- **SQL — second highest distinct salary**
- **SQL — longest consecutive-day login streak** (gaps-and-islands)
- **Spark — word count with length filter**
- **Spark — top-3 events per user** (window function)
- **Spark — sessionize page views** (30-min inactivity gap)

## Adding a new question

Drop a JSON file in `backend/questions/`. Schema:

```json
{
  "id": "sql_my_question",
  "type": "sql",                          // or "spark"
  "title": "Short title",
  "difficulty": "easy|medium|hard",
  "tags": ["join", "window-function"],
  "prompt": "Markdown problem statement.",
  "starter_code": "-- starter shown in editor",

  // SQL only:
  "schema_sql":  "CREATE TABLE ...;",
  "seed_sql":    "INSERT INTO ...;",

  // Spark only:
  "input_datasets": {
    "events": {
      "schema": "user_id INT, value INT",
      "rows":   [[1, 10], [2, 20]]
    }
  },

  "expected_columns": ["col1", "col2"],
  "expected_rows":    [["a", 1]],
  "order_matters":    true
}
```

When `order_matters` is false, rows are sorted before comparison.

## Self-test

`tests/check_solutions.py` exercises every question with a reference solution:

```bash
./.venv/bin/python -m tests.check_solutions
```

Spark cases will fail with a clear "Spark unavailable" message until Java + PySpark are installed.

## Project layout

```
sql_hub/
├── backend/
│   ├── main.py              FastAPI app & routes
│   ├── loader.py            Question JSON loader
│   ├── runner_sql.py        DuckDB-based runner
│   ├── runner_spark.py      PySpark-based runner
│   └── questions/*.json     Question bank
├── frontend/
│   ├── index.html           Question list
│   ├── question.html        Workbench (prompt + Monaco + results)
│   └── style.css
├── tests/check_solutions.py Reference-solution self-test
├── requirements.txt
└── run.sh
```

## Deploying to Vercel

The app is configured to run as a Python serverless function on Vercel:

- `api/index.py` — exposes the FastAPI ASGI `app` (Vercel auto-detects it).
- `vercel.json` — rewrites all routes to the function and bundles `backend/` + `frontend/`.
- `requirements.txt` — deploy deps only (FastAPI, DuckDB, Pydantic).

**Spark on Vercel:** PySpark needs a JVM and exceeds the serverless size limit, so it
is intentionally excluded from the deployed bundle. SQL/DuckDB questions work fully;
Spark questions return the runner's "Spark unavailable" message. PySpark stays in
`requirements-dev.txt` for full local use.

Deploy by importing the GitHub repo at [vercel.com/new](https://vercel.com/new) (zero
config), or with the CLI:

```bash
npm i -g vercel
vercel        # preview
vercel --prod # production
```

## Security note

The Spark runner `exec`s user-submitted Python. This is fine for **local, single-user practice**. Do not expose this server to the internet without sandboxing (e.g. running the runner in a container or seccomp jail).
