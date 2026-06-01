import json
from pathlib import Path

QUESTIONS_DIR = Path(__file__).parent / "questions"


def load_all():
    items = []
    for path in sorted(QUESTIONS_DIR.glob("*.json")):
        with open(path) as f:
            items.append(json.load(f))
    return items


def load_one(qid: str):
    path = QUESTIONS_DIR / f"{qid}.json"
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def summary(q: dict) -> dict:
    return {
        "id": q["id"],
        "type": q["type"],
        "title": q["title"],
        "difficulty": q["difficulty"],
        "tags": q.get("tags", []),
    }


def public_view(q: dict) -> dict:
    """Strip hidden fields (reference solution, non-sample test cases) for the API."""
    sample_cases = [c for c in q["test_cases"] if c.get("is_sample")]
    hidden_count = sum(1 for c in q["test_cases"] if not c.get("is_sample"))
    out = {
        "id": q["id"],
        "type": q["type"],
        "title": q["title"],
        "difficulty": q["difficulty"],
        "tags": q.get("tags", []),
        "prompt": q["prompt"],
        "starter_code": q.get("starter_code", ""),
        "hidden_test_count": hidden_count,
    }
    if q["type"] == "sql":
        out["schema_sql"] = q["schema_sql"]
        out["sample_cases"] = [
            {"name": c["name"], "seed_sql": c["seed_sql"],
             "expected_columns": c["expected_columns"],
             "expected_rows": c["expected_rows"],
             "order_matters": c.get("order_matters", False)}
            for c in sample_cases
        ]
    else:
        out["input_schemas"] = q.get("input_schemas", {})
        out["sample_cases"] = [
            {"name": c["name"], "input_datasets": c["input_datasets"],
             "expected_columns": c["expected_columns"],
             "expected_rows": c["expected_rows"],
             "order_matters": c.get("order_matters", False)}
            for c in sample_cases
        ]
    return out
