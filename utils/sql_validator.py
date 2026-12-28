
import sqlglot
from sqlglot import exp


# -----------------------------------
# SQL Validation
# -----------------------------------

def validate_sql(sql_query):

    try:

        # 1. Reject empty queries
        if not sql_query or not sql_query.strip():
            return False, "SQL query cannot be empty."

        # 2. Parse SQL using SQLite dialect
        parsed_queries = sqlglot.parse(
            sql_query,
            read="sqlite"
        )

        # 3. Reject multiple SQL statements
        if len(parsed_queries) != 1 or parsed_queries[0] is None:
            return False, "Only one SQL query is allowed."

        parsed = parsed_queries[0]

        # 4. Allow only SELECT queries
        if not isinstance(parsed, exp.Select):
            return False, "Only SELECT queries are allowed."

        # 5. Reject database modification operations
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
                return False, (
                    "Database modification operations are not allowed."
                )

        # 6. Reject SELECT INTO
        if parsed.args.get("into") is not None:
            return False, "SELECT INTO operations are not allowed."

        # 7. Allow only approved database tables
        allowed_tables = {
            "customers",
            "orders"
        }

        tables = list(parsed.find_all(exp.Table))

        # Reject queries that do not access database tables
        if not tables:
            return False, (
                "Query must access an allowed database table."
            )

        # 8. Validate every referenced table
        for table in tables:

            table_name = table.name.lower()

            if table_name not in allowed_tables:
                return False, f"Table not allowed: {table.name}"

            # Reject database-qualified table references
            if table.db or table.catalog:
                return False, (
                    "Database-qualified table references are not allowed."
                )

        return True, "SQL query is valid."

    except Exception as error:

        return False, f"Invalid SQL: {error}"


# -----------------------------------
# Local Validation Tests
# -----------------------------------

if __name__ == "__main__":

    test_queries = [

        # Valid queries
        "SELECT * FROM customers;",
        "SELECT * FROM orders;",
        "SELECT * FROM customers WHERE city = 'Hyderabad';",
        """
        SELECT product, SUM(amount)
        FROM orders
        GROUP BY product;
        """,

        # Invalid queries
        "DROP TABLE customers;",
        "DELETE FROM customers;",
        "UPDATE customers SET city = 'Delhi';",
        "SELECT * FROM employees;",
        "SELECT 1;",
        "SELECT * FROM customers; SELECT * FROM orders;",
        "",
        "SELECT * INTO backup FROM customers;"
    ]

    print("\n========== SQL VALIDATION TESTS ==========")

    for query in test_queries:

        is_valid, message = validate_sql(query)

        print("\nQuery:", query)
        print("Valid:", is_valid)
        print("Message:", message)
