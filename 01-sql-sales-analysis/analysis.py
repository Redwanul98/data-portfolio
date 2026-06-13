"""
Online Retail Sales Analysis — runs the SQL queries in queries.sql against
sales.db, prints key findings, and saves charts to the charts/ folder.

Usage:
    python generate_data.py   # build the database first (if not already)
    python analysis.py
"""

import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # render charts to files without a display
import matplotlib.pyplot as plt

NAVY, TEAL = "#13294B", "#0F9E8E"
os.makedirs("charts", exist_ok=True)
conn = sqlite3.connect("sales.db")


def q(sql):
    return pd.read_sql(sql, conn)


# ---- Q1 monthly revenue ----
monthly = q("""
    SELECT strftime('%Y-%m', o.order_date) AS month,
           SUM(i.quantity * i.unit_price)  AS revenue,
           COUNT(DISTINCT o.order_id)      AS orders
    FROM orders o JOIN order_items i ON i.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY month ORDER BY month;
""")
plt.figure(figsize=(10, 4.5))
plt.plot(monthly["month"], monthly["revenue"], color=TEAL, marker="o")
plt.title("Monthly Revenue", color=NAVY, fontweight="bold")
plt.xticks(rotation=45, ha="right"); plt.ylabel("Revenue (£)")
plt.tight_layout(); plt.savefig("charts/01_monthly_revenue.png", dpi=120); plt.close()

# ---- Q2 category revenue ----
cat = q("""
    SELECT p.category, SUM(i.quantity * i.unit_price) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    JOIN products p ON p.product_id = i.product_id
    WHERE o.status = 'completed'
    GROUP BY p.category ORDER BY revenue DESC;
""")
plt.figure(figsize=(8, 4.5))
plt.bar(cat["category"], cat["revenue"], color=NAVY)
plt.title("Revenue by Category", color=NAVY, fontweight="bold")
plt.xticks(rotation=30, ha="right"); plt.ylabel("Revenue (£)")
plt.tight_layout(); plt.savefig("charts/02_category_revenue.png", dpi=120); plt.close()

# ---- Q5 country revenue ----
country = q("""
    SELECT c.country, SUM(i.quantity * i.unit_price) AS revenue
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY c.country ORDER BY revenue DESC;
""")
plt.figure(figsize=(8, 4.5))
plt.barh(country["country"][::-1], country["revenue"][::-1], color=TEAL)
plt.title("Revenue by Country", color=NAVY, fontweight="bold")
plt.xlabel("Revenue (£)")
plt.tight_layout(); plt.savefig("charts/03_country_revenue.png", dpi=120); plt.close()

# ---- Q7 new vs returning ----
seg = q("""
    SELECT CASE WHEN orders > 1 THEN 'returning' ELSE 'one-time' END AS segment,
           COUNT(*) AS customers, SUM(lifetime_value) AS revenue
    FROM (SELECT c.customer_id, COUNT(DISTINCT o.order_id) AS orders,
                 SUM(i.quantity * i.unit_price) AS lifetime_value
          FROM customers c
          JOIN orders o ON o.customer_id = c.customer_id
          JOIN order_items i ON i.order_id = o.order_id
          WHERE o.status = 'completed' GROUP BY c.customer_id)
    GROUP BY segment;
""")

# ---- print findings ----
total = monthly["revenue"].sum()
print("=" * 50)
print("KEY FINDINGS")
print("=" * 50)
print(f"Total revenue (2 yrs): £{total:,.0f}")
print(f"Best month: {monthly.loc[monthly.revenue.idxmax(),'month']} "
      f"(£{monthly.revenue.max():,.0f})")
print(f"Top category: {cat.iloc[0]['category']} (£{cat.iloc[0]['revenue']:,.0f})")
print(f"Top country: {country.iloc[0]['country']} (£{country.iloc[0]['revenue']:,.0f})")
print("\nCustomer segments:")
for _, r in seg.iterrows():
    print(f"  {r['segment']:>9}: {int(r['customers']):>4} customers, "
          f"£{r['revenue']:,.0f} revenue")
print("\nCharts saved to charts/")
conn.close()
