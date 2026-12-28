import sqlite3
from pathlib import Path

# Define the database location
DB_PATH = Path(__file__).parent.parent / "database" / "sample.db"


def get_database_schema():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Get all table names
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """)

    tables = cursor.fetchall()

    schema = ""

    for table in tables:
        table_name = table[0]

        # Get column details
        cursor.execute(f"PRAGMA table_info('{table_name}')")
        columns = cursor.fetchall()

        schema += f"\nTable: {table_name}\n"

        for column in columns:
            column_name = column[1]
            data_type = column[2]

            schema += f"- {column_name} ({data_type})\n"

    connection.close()

    return schema


if __name__ == "__main__":
    print(get_database_schema())