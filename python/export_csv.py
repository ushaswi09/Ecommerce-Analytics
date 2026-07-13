DB_PATH = "data/ecommerce.db"
import sqlite3
import pandas as pd
import os

DB_PATH = "data/ecommerce.db"

OUTPUT_DIR = "data/csv"

os.makedirs(OUTPUT_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

tables = [
    "customers",
    "categories",
    "products",
    "orders",
    "order_items",
    "payments",
    "reviews",
    "inventory"
]

for table in tables:
    df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
    df.to_csv(f"{OUTPUT_DIR}/{table}.csv", index=False)
    print(f"✅ Exported {table}.csv")

conn.close()

print("\n🎉 All tables exported successfully!")
