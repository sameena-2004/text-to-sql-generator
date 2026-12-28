
import sqlglot
from sqlglot import exp


def validate_sql(sql_query):

    try:
        # Reject empty queries
        if not sql_query or not sql_query.strip():
            return False, "SQL query cannot be empty."

        # Parse SQL using SQLite dialect
        parsed_queries = sqlglot.parse(
            sql_query,
            read="sqlite"
        )

        # Reject multiple statements
        if len(parsed_queries) != 1 or parsed_queries[0] is None:
            return False, "Only one SQL query is allowed."

        parsed = parsed_queries[0]

        # Allow only SELECT queries
        if not isinstance(parsed, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Reject modifying operations
        blocked_operations = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Drop,
            exp.Create,
            exp.Alter,
            exp.Command
        )

        for operation in blocked_operations:
            if parsed.find(operation):
                return False, "Database modification operations are not allowed."

        # Allow only approved database tables
        allowed_tables = {"customers", "orders"}

        tables = list(parsed.find_all(exp.Table))

        if not tables:
            return False, "Query must access an allowed database table."

        for table in tables:
            if table.name.lower() not in allowed_tables:
                return False, f"Table not allowed: {table.name}"

        return True, "SQL query is valid."

    except Exception as error:
        return False, f"Invalid SQL: {error}"


if __name__ == "__main__":

    test_queries = [
        "SELECT * FROM customers;",
        "SELECT * FROM orders;",
        "SELECT * FROM customers WHERE city = 'Hyderabad';",
        "SELECT product, SUM(amount) FROM orders GROUP BY product;",
        "DROP TABLE customers;",
        "DELETE FROM customers;",
        "SELECT * FROM employees;",
        "SELECT 1;",
        "SELECT * FROM customers; SELECT * FROM orders;",
        ""
    ]

    for query in test_queries:

        is_valid, message = validate_sql(query)

        print("\nQuery:", query)
        print("Valid:", is_valid)
        print("Message:", message)
