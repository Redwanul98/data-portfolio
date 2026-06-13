"""
Generate a synthetic but realistic online-retail dataset and load it into SQLite.

Creates four related tables that model a small e-commerce business over ~2 years:
    customers, products, orders, order_items
and writes them to sales.db.

The data is randomly generated (seeded, so it is reproducible) to model realistic
patterns: steady growth, seasonal peaks (Nov/Dec), repeat customers, and a mix of
product categories. Run this once to (re)build the database.

Usage:
    python generate_data.py
"""

import sqlite3
import random
from datetime import date, timedelta

import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

N_CUSTOMERS = 800
START = date(2024, 1, 1)
DAYS = 730  # roughly two years

COUNTRIES = ["United Kingdom", "Germany", "France", "Spain", "Italy",
             "Netherlands", "Ireland", "Bangladesh", "India", "USA"]
COUNTRY_W = [0.42, 0.12, 0.10, 0.07, 0.06, 0.05, 0.04, 0.06, 0.04, 0.04]

CATEGORIES = {
    "Electronics": (40, 800),
    "Home & Kitchen": (8, 200),
    "Books": (5, 40),
    "Clothing": (10, 120),
    "Sports & Outdoors": (12, 300),
    "Beauty": (6, 90),
}
ADJ = ["Pro", "Eco", "Ultra", "Smart", "Classic", "Premium", "Mini", "Max", "Lite", "Urban"]
NOUN = {
    "Electronics": ["Headphones", "Speaker", "Charger", "Webcam", "Keyboard", "Monitor", "Earbuds"],
    "Home & Kitchen": ["Kettle", "Blender", "Mug Set", "Lamp", "Cutlery", "Cookware"],
    "Books": ["Novel", "Guide", "Cookbook", "Textbook", "Journal"],
    "Clothing": ["T-Shirt", "Hoodie", "Jacket", "Cap", "Socks"],
    "Sports & Outdoors": ["Bottle", "Backpack", "Yoga Mat", "Tent", "Dumbbell"],
    "Beauty": ["Serum", "Lotion", "Lipstick", "Perfume", "Brush Set"],
}


def make_products():
    rows, pid = [], 1
    for cat, (lo, hi) in CATEGORIES.items():
        for noun in NOUN[cat]:
            for adj in random.sample(ADJ, 2):  # two variants per noun
                price = round(random.uniform(lo, hi), 2)
                rows.append((pid, f"{adj} {noun}", cat, price))
                pid += 1
    return pd.DataFrame(rows, columns=["product_id", "name", "category", "price"])


def make_customers():
    rows = []
    for cid in range(1, N_CUSTOMERS + 1):
        signup = START + timedelta(days=int(np.random.uniform(0, DAYS - 30)))
        country = np.random.choice(COUNTRIES, p=COUNTRY_W)
        rows.append((cid, f"Customer {cid:04d}", country, signup.isoformat()))
    return pd.DataFrame(rows, columns=["customer_id", "name", "country", "signup_date"])


def seasonal_weight(d: date) -> float:
    # gentle growth over time + a holiday bump in Nov/Dec
    t = (d - START).days / DAYS
    growth = 1.0 + 0.6 * t
    holiday = 1.8 if d.month in (11, 12) else 1.0
    return growth * holiday


def make_orders(customers, products):
    orders, items = [], []
    oid, iid = 1, 1
    prod = products.to_dict("records")
    for c in customers.itertuples():
        signup = date.fromisoformat(c.signup_date)
        # how many orders this customer places (most place few, some many)
        n_orders = np.random.choice([0, 1, 2, 3, 5, 8], p=[0.15, 0.35, 0.25, 0.13, 0.08, 0.04])
        for _ in range(n_orders):
            span = (START + timedelta(days=DAYS) - signup).days
            if span <= 1:
                continue
            d = signup + timedelta(days=int(np.random.uniform(0, span)))
            if np.random.random() > seasonal_weight(d) / 2.8:  # thin out by season
                continue
            status = np.random.choice(["completed", "cancelled"], p=[0.93, 0.07])
            orders.append((oid, c.customer_id, d.isoformat(), status))
            for _ in range(np.random.choice([1, 2, 3, 4], p=[0.5, 0.3, 0.15, 0.05])):
                p = random.choice(prod)
                qty = int(np.random.choice([1, 2, 3], p=[0.7, 0.22, 0.08]))
                items.append((iid, oid, p["product_id"], qty, p["price"]))
                iid += 1
            oid += 1
    od = pd.DataFrame(orders, columns=["order_id", "customer_id", "order_date", "status"])
    it = pd.DataFrame(items, columns=["order_item_id", "order_id", "product_id", "quantity", "unit_price"])
    return od, it


def main():
    products = make_products()
    customers = make_customers()
    orders, items = make_orders(customers, products)

    with sqlite3.connect("sales.db") as conn:
        products.to_sql("products", conn, if_exists="replace", index=False)
        customers.to_sql("customers", conn, if_exists="replace", index=False)
        orders.to_sql("orders", conn, if_exists="replace", index=False)
        items.to_sql("order_items", conn, if_exists="replace", index=False)

    print("Built sales.db")
    print(f"  customers   : {len(customers):>6}")
    print(f"  products    : {len(products):>6}")
    print(f"  orders      : {len(orders):>6}")
    print(f"  order_items : {len(items):>6}")


if __name__ == "__main__":
    main()
