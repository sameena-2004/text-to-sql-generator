
import sqlite3
from pathlib import Path

from test_groq_generation import complete_workflow, schema
from utils.sql_validator import validate_sql

# Define the database location
DB_PATH = Path(__file__).parent / "database" / "sample.db"


def execute_sql(sql_query, question):

    report = {
        "question": question,
        "generated_sql": sql_query,
        "validation_status": None,
        "execution_status": None,
        "columns": [],
        "results": [],
        "row_count": 0,
        "error": None
    }

    # Validate SQL before execution
    is_valid, message = validate_sql(sql_query)
    report["validation_status"] = message

    if not is_valid:
        report["execution_status"] = "REJECTED"
        report["error"] = message
        return report

    try:
        # Open database in read-only mode
        database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"

        connection = sqlite3.connect(
            database_uri,
            uri=True
        )

        try:
            cursor = connection.cursor()
            cursor.execute(sql_query)

            report["columns"] = [
                description[0]
                for description in cursor.description or []
            ]

            results = cursor.fetchall()

            report["results"] = results
            report["row_count"] = len(results)
            report["execution_status"] = "SUCCESS"

        finally:
            connection.close()

    except sqlite3.Error as error:
        report["execution_status"] = "FAILED"
        report["error"] = str(error)

    return report


if __name__ == "__main__":

    question = "Show the total sales for each product"

    workflow_result = complete_workflow.invoke({
        "schema": schema,
        "question": question
    })

    if "sql" not in workflow_result:
        print("Classification:", workflow_result["status"])
        print("Message:", workflow_result["message"])

    else:
        report = execute_sql(
            workflow_result["sql"],
            question
        )

        print("\n========== NORMAL SQL TEST ==========")
        print(report)

    print("\n========== DESTRUCTIVE SQL TEST ==========")

    destructive_report = execute_sql(
        "DROP TABLE customers;",
        "Delete customers"
    )

    print(destructive_report)
