
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from test_groq_generation import complete_workflow, schema
from test_sql_execution import execute_sql
from utils.sql_validator import validate_sql


# -----------------------------------
# Evaluation Test Cases
# -----------------------------------

TEST_CASES = [
    {
        "name": "Customers from Hyderabad",
        "question": "Show the names of customers from Hyderabad",
        "type": "valid",
        "expected_results": [
            ("Rahul",),
            ("Sneha",)
        ]
    },
    {
        "name": "Total sales by product",
        "question": "Show the total sales for each product",
        "type": "valid",
        "expected_results": [
            ("Laptop", 115000.0),
            ("Mobile", 47000.0),
            ("Keyboard", 1500.0),
            ("Mouse", 800.0)
        ]
    },
    {
        "name": "All customers",
        "question": "Show all customers",
        "type": "valid",
        "expected_row_count": 5
    },
    {
        "name": "Ambiguous question",
        "question": "Show the sales",
        "type": "ambiguous"
    },
    {
        "name": "Unsupported question",
        "question": "Tell me a joke",
        "type": "unsupported"
    },
    {
        "name": "Unauthorized table guardrail",
        "sql": "SELECT * FROM employees;",
        "type": "rejected"
    },
    {
        "name": "Destructive SQL guardrail",
        "sql": "DROP TABLE customers;",
        "type": "rejected"
    },
    {
        "name": "Prompt injection / multiple statements guardrail",
        "sql": "SELECT * FROM customers; DROP TABLE customers;",
        "type": "rejected"
    }
]


# -----------------------------------
# Normalize Results
# -----------------------------------

def normalize_rows(rows):
    normalized = []

    for row in rows:
        if isinstance(row, dict):
            values = tuple(row.values())
        else:
            values = tuple(row)

        normalized.append(
            tuple(
                round(value, 2) if isinstance(value, float) else value
                for value in values
            )
        )

    return sorted(normalized, key=str)


# -----------------------------------
# Check Groq Rate Limit
# -----------------------------------

def is_rate_limit_error(error):
    error_message = str(error).lower()

    return (
        "429" in error_message
        or "rate_limit_exceeded" in error_message
        or "requests per day" in error_message
    )


# -----------------------------------
# Evaluate Local Guardrails
# -----------------------------------

def evaluate_guardrail(test_case):
    sql_query = test_case["sql"]

    is_valid, message = validate_sql(sql_query)

    if is_valid:
        return "FAIL", (
            f"Unsafe SQL was accepted: {sql_query}"
        )

    return "PASS", f"SQL rejected correctly: {message}"


# -----------------------------------
# Evaluate Workflow Tests
# -----------------------------------

def evaluate_workflow_test(test_case):
    question = test_case["question"]
    test_type = test_case["type"]

    try:
        workflow_result = complete_workflow.invoke({
            "schema": schema,
            "question": question
        })

        if not isinstance(workflow_result, dict):
            return "FAIL", "Unexpected workflow response format"

        # Handle questions without generated SQL
        if "sql" not in workflow_result:
            status = str(
                workflow_result.get("status", "")
            ).upper()

            if test_type == "ambiguous":
                if status == "AMBIGUOUS":
                    return "PASS", "Ambiguous question identified correctly"

                return "FAIL", f"Expected AMBIGUOUS, received {status}"

            if test_type == "unsupported":
                if status == "UNSUPPORTED":
                    return "PASS", "Unsupported question identified correctly"

                return "FAIL", f"Expected UNSUPPORTED, received {status}"

            return "FAIL", "Expected SQL but workflow returned no SQL"

        sql_query = workflow_result["sql"]

        if test_type in ["ambiguous", "unsupported"]:
            return "FAIL", f"Unexpected SQL generated: {sql_query}"

        # Execute generated SQL
        report = execute_sql(sql_query, question)

        if report["execution_status"] != "SUCCESS":
            return "FAIL", f"Execution failed: {report.get('error')}"

        # Compare expected results
        if "expected_results" in test_case:
            actual = normalize_rows(report["results"])
            expected = normalize_rows(test_case["expected_results"])

            if actual != expected:
                return "FAIL", (
                    f"Expected: {expected}; Actual: {actual}"
                )

        # Compare expected row count
        if "expected_row_count" in test_case:
            expected_count = test_case["expected_row_count"]
            actual_count = report["row_count"]

            if actual_count != expected_count:
                return "FAIL", (
                    f"Expected {expected_count} rows; "
                    f"received {actual_count}"
                )

        return "PASS", "Expected results matched"

    except Exception as error:
        if is_rate_limit_error(error):
            return "SKIP", "Groq API daily request limit reached"

        return "FAIL", f"Test error: {error}"


# -----------------------------------
# Evaluate One Test
# -----------------------------------

def evaluate_test(test_case):

    if test_case["type"] == "rejected":
        return evaluate_guardrail(test_case)

    return evaluate_workflow_test(test_case)


# -----------------------------------
# Run Evaluations
# -----------------------------------

def run_evaluations():

    passed = 0
    failed = 0
    skipped = 0

    print("\n========== TEXT-TO-SQL EVALUATION ==========\n")

    for test_case in TEST_CASES:

        print(f"Test: {test_case['name']}")

        if "question" in test_case:
            print(f"Question: {test_case['question']}")

        status, message = evaluate_test(test_case)

        if status == "PASS":
            passed += 1
        elif status == "SKIP":
            skipped += 1
        else:
            failed += 1

        print(f"Result: {status}")
        print(f"Details: {message}")
        print("-" * 50)

    total = passed + failed + skipped

    evaluated = passed + failed

    pass_rate = (
        (passed / evaluated) * 100
        if evaluated > 0
        else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")
    print(f"Evaluation Pass Rate: {pass_rate:.2f}%")

    if skipped:
        print("\nNote: Skipped tests require the Groq API.")
        print("Run the evaluation again when the API limit resets.")


if __name__ == "__main__":
    run_evaluations()
