"""Self-test: run each question's reference_solution against all test cases.

Usage:  ./.venv/bin/python -m tests.check_solutions
"""
import sys
from backend import loader
from backend.runner_sql import run_sql


def main():
    failures = 0
    for q in loader.load_all():
        qid = q["id"]
        ref = q.get("reference_solution")
        if not ref:
            print(f"[skip] {qid} — no reference_solution")
            continue
        r = run_sql(q, ref)
        if r["passed"]:
            print(f"[pass] {qid} ({len(r['results'])} cases)")
        else:
            print(f"[FAIL] {qid}")
            for case in r["results"]:
                if not case["passed"]:
                    print(f"        - {case['name']}: {case.get('error')}")
                    if case.get("is_sample"):
                        print(f"          actual:   {case['actual_rows']}")
                        print(f"          expected: {case['expected_rows']}")
            failures += 1
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
