"""
Quick look at the database: lists the tables, their columns, row counts,
and a few sample rows from each. Run this after generate_data.py to confirm
everything loaded correctly.

Usage:
    python explore.py
"""

import sqlite3
import pandas as pd

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)

conn = sqlite3.connect("sales.db")

tables = ["customers", "products", "orders", "order_items"]
for t in tables:
    count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"\n=== {t}  ({count} rows) ===")
    print(pd.read_sql(f"SELECT * FROM {t} LIMIT 3", conn).to_string(index=False))

conn.close()
