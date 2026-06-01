import duckdb


def _normalize(rows):
    return [tuple(None if v is None else v for v in r) for r in rows]


def _run_one(schema_sql: str, case: dict, user_sql: str) -> dict:
    expected_rows = case["expected_rows"]
    expected_columns = case["expected_columns"]
    order_matters = case.get("order_matters", False)
    is_sample = case.get("is_sample", False)

    con = duckdb.connect(":memory:")
    try:
        con.execute(schema_sql)
        con.execute(case["seed_sql"])
        try:
            cur = con.execute(user_sql)
            actual_rows = cur.fetchall()
            actual_columns = [d[0] for d in cur.description] if cur.description else []
        except Exception as e:
            return {
                "name": case["name"],
                "is_sample": is_sample,
                "passed": False,
                "error": f"Query failed: {type(e).__name__}: {e}",
                "actual_columns": [] if not is_sample else [],
                "actual_rows": [],
                "expected_columns": expected_columns if is_sample else [],
                "expected_rows": expected_rows if is_sample else [],
                "order_matters": order_matters,
            }
    finally:
        con.close()

    actual = _normalize(actual_rows)
    expected = _normalize(expected_rows)
    col_match = len(actual_columns) == len(expected_columns)
    rows_match = (actual == expected) if order_matters else (sorted(actual) == sorted(expected))
    passed = col_match and rows_match

    return {
        "name": case["name"],
        "is_sample": is_sample,
        "passed": passed,
        "error": None if passed else "Output does not match expected.",
        "actual_columns": actual_columns if is_sample else [],
        "actual_rows": [list(r) for r in actual] if is_sample else [],
        "expected_columns": expected_columns if is_sample else [],
        "expected_rows": [list(r) for r in expected] if is_sample else [],
        "order_matters": order_matters,
    }


def run_sql(question: dict, user_sql: str) -> dict:
    schema_sql = question["schema_sql"]
    results = [_run_one(schema_sql, c, user_sql) for c in question["test_cases"]]
    return {
        "passed": all(r["passed"] for r in results),
        "results": results,
    }
