
import sqlite3
import time
from pathlib import Path

from utils.sql_validator import validate_sql


DB_PATH = Path(__file__).parent / "database" / "sample.db"

# Cache settings
CACHE_TTL = 300  # 5 minutes
QUERY_CACHE = {}


def execute_sql(sql_query, question):

    cache_key = (sql_query.strip(), question.strip())
    current_time = time.time()

    # Check whether a successful result is already cached
    cached_item = QUERY_CACHE.get(cache_key)

    if cached_item:

        cached_result, cached_time = cached_item

        if current_time - cached_time < CACHE_TTL:

            report = cached_result.copy()
            report["cache_hit"] = True

            return report

        # Remove expired cache entry
        del QUERY_CACHE[cache_key]

    report = {
        "question": question,
        "generated_sql": sql_query,
        "validation_status": None,
        "execution_status": None,
        "columns": [],
        "results": [],
        "row_count": 0,
        "error": None,
        "cache_hit": False
    }

    # Validate SQL
    is_valid, message = validate_sql(sql_query)
    report["validation_status"] = message

    if not is_valid:
        report["execution_status"] = "REJECTED"
        report["error"] = message
        return report

    try:

        # Read-only database connection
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

            report["results"] = cursor.fetchall()
            report["row_count"] = len(report["results"])
            report["execution_status"] = "SUCCESS"

        finally:
            connection.close()

    except sqlite3.Error as error:
        report["execution_status"] = "FAILED"
        report["error"] = str(error)

    # Cache only successful SQL executions
    if report["execution_status"] == "SUCCESS":

        QUERY_CACHE[cache_key] = (
            report.copy(),
            current_time
        )

    return report


# -----------------------------------
# Local Cache Test
# -----------------------------------

if __name__ == "__main__":

    sql_query = """
        SELECT product, SUM(amount) AS total_sales
        FROM orders
        GROUP BY product
        ORDER BY total_sales DESC
    """

    question = "Show total sales for each product"

    print("\n========== FIRST EXECUTION ==========")

    first_report = execute_sql(sql_query, question)
    print(first_report)
    print("Cache Hit:", first_report["cache_hit"])

    print("\n========== SECOND EXECUTION ==========")

    second_report = execute_sql(sql_query, question)
    print(second_report)
    print("Cache Hit:", second_report["cache_hit"])

    print("\n========== DESTRUCTIVE SQL TEST ==========")

    destructive_report = execute_sql(
        "DROP TABLE customers;",
        "Delete customers"
    )

    print(destructive_report)
