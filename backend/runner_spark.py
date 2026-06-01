import traceback

_spark = None


def get_spark():
    global _spark
    if _spark is None:
        from pyspark.sql import SparkSession
        _spark = (
            SparkSession.builder
            .appName("sql_hub")
            .master("local[*]")
            .config("spark.sql.shuffle.partitions", "2")
            .config("spark.ui.enabled", "false")
            .config("spark.sql.adaptive.enabled", "true")
            .getOrCreate()
        )
        _spark.sparkContext.setLogLevel("ERROR")
    return _spark


def _normalize(rows):
    return [tuple(None if v is None else v for v in r) for r in rows]


def _compile_solve(user_code: str):
    namespace = {"__builtins__": __builtins__}
    exec(user_code, namespace)
    solve = namespace.get("solve")
    if not callable(solve):
        raise RuntimeError("Define a function `solve(spark, **dfs)` that returns a DataFrame.")
    return solve


def _run_one(spark, input_schemas: dict, case: dict, solve) -> dict:
    expected_rows = case["expected_rows"]
    expected_columns = case["expected_columns"]
    order_matters = case.get("order_matters", False)
    is_sample = case.get("is_sample", False)

    try:
        dfs = {}
        for name, rows in case["input_datasets"].items():
            schema = input_schemas.get(name)
            dfs[name] = spark.createDataFrame(rows, schema=schema) if schema else spark.createDataFrame(rows)
    except Exception as e:
        return {
            "name": case["name"], "is_sample": is_sample, "passed": False,
            "error": f"Failed to build inputs: {type(e).__name__}: {e}",
            "actual_columns": [], "actual_rows": [],
            "expected_columns": expected_columns if is_sample else [],
            "expected_rows": expected_rows if is_sample else [],
            "order_matters": order_matters,
        }

    try:
        result_df = solve(spark, **dfs)
        actual_columns = list(result_df.columns)
        actual_rows = [list(r) for r in result_df.collect()]
    except Exception as e:
        return {
            "name": case["name"], "is_sample": is_sample, "passed": False,
            "error": f"solve() raised: {type(e).__name__}: {e}\n{traceback.format_exc()}",
            "actual_columns": [], "actual_rows": [],
            "expected_columns": expected_columns if is_sample else [],
            "expected_rows": expected_rows if is_sample else [],
            "order_matters": order_matters,
        }

    actual = _normalize(actual_rows)
    expected = _normalize(expected_rows)
    col_match = len(actual_columns) == len(expected_columns)
    if order_matters:
        rows_match = actual == expected
    else:
        key = lambda r: tuple(str(x) for x in r)
        rows_match = sorted(actual, key=key) == sorted(expected, key=key)
    passed = col_match and rows_match

    return {
        "name": case["name"], "is_sample": is_sample, "passed": passed,
        "error": None if passed else "Output does not match expected.",
        "actual_columns": actual_columns if is_sample else [],
        "actual_rows": [list(r) for r in actual] if is_sample else [],
        "expected_columns": expected_columns if is_sample else [],
        "expected_rows": [list(r) for r in expected] if is_sample else [],
        "order_matters": order_matters,
    }


def run_spark(question: dict, user_code: str) -> dict:
    test_cases = question["test_cases"]
    input_schemas = question.get("input_schemas", {})

    try:
        spark = get_spark()
    except Exception as e:
        err = f"Spark unavailable: {type(e).__name__}: {e}. Is Java installed?"
        results = [{
            "name": c["name"], "is_sample": c.get("is_sample", False), "passed": False,
            "error": err,
            "actual_columns": [], "actual_rows": [],
            "expected_columns": c["expected_columns"] if c.get("is_sample") else [],
            "expected_rows": c["expected_rows"] if c.get("is_sample") else [],
            "order_matters": c.get("order_matters", False),
        } for c in test_cases]
        return {"passed": False, "results": results}

    try:
        solve = _compile_solve(user_code)
    except Exception as e:
        err = f"Failed to load solution: {type(e).__name__}: {e}"
        results = [{
            "name": c["name"], "is_sample": c.get("is_sample", False), "passed": False,
            "error": err,
            "actual_columns": [], "actual_rows": [],
            "expected_columns": c["expected_columns"] if c.get("is_sample") else [],
            "expected_rows": c["expected_rows"] if c.get("is_sample") else [],
            "order_matters": c.get("order_matters", False),
        } for c in test_cases]
        return {"passed": False, "results": results}

    results = [_run_one(spark, input_schemas, c, solve) for c in test_cases]
    return {"passed": all(r["passed"] for r in results), "results": results}
