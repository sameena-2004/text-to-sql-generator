import sqlite3
from pathlib import Path

# Define the database location
DB_PATH = Path(__file__).parent / "sample.db"


def create_database():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    # Create customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT,
            city TEXT,
            age INTEGER
        )
    """)

    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product TEXT,
            amount REAL,
            order_date TEXT,
            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    # Insert sample customers
    cursor.executemany("""
        INSERT OR IGNORE INTO customers
        VALUES (?, ?, ?, ?)
    """, [
        (1, "Rahul", "Hyderabad", 25),
        (2, "Priya", "Bengaluru", 28),
        (3, "Amit", "Chennai", 32),
        (4, "Sneha", "Hyderabad", 24),
        (5, "Kiran", "Pune", 30)
    ])

    # Insert sample orders
    cursor.executemany("""
        INSERT OR IGNORE INTO orders
        VALUES (?, ?, ?, ?, ?)
    """, [
        (101, 1, "Laptop", 55000, "2026-01-10"),
        (102, 2, "Mobile", 25000, "2026-01-12"),
        (103, 1, "Mouse", 800, "2026-01-15"),
        (104, 3, "Laptop", 60000, "2026-02-01"),
        (105, 4, "Keyboard", 1500, "2026-02-05"),
        (106, 5, "Mobile", 22000, "2026-02-10")
    ])

    connection.commit()
    connection.close()

    print("Database created successfully!")


if __name__ == "__main__":
    create_database()