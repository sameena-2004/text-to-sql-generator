
import sqlite3

connection = sqlite3.connect("database/sample.db")
cursor = connection.cursor()

# Display all customers
cursor.execute("SELECT * FROM customers")

customers = cursor.fetchall()

print("CUSTOMERS TABLE:")
for customer in customers:
    print(customer)

# Display all orders
cursor.execute("SELECT * FROM orders")

orders = cursor.fetchall()

print("\nORDERS TABLE:")
for order in orders:
    print(order)

connection.close()
