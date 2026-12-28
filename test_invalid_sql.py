
from test_sql_execution import execute_sql

report = execute_sql(
    "SELECT * FROM unknown_table;",
    "Show all unknown table records"
)

print("\n========== INVALID SQL TEST ==========")
print(report)
