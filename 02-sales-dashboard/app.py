"""
Sales Dashboard — an interactive business-intelligence dashboard built with
Streamlit and Plotly over the online-retail database (sales.db).

Filter by date range, country and category in the sidebar; the KPIs and charts
update live. Mirrors the kind of self-serve dashboard a BI analyst builds for
stakeholders.

Usage:
    python generate_data.py     # build sales.db (first time only)
    streamlit run app.py
"""

import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

NAVY, TEAL = "#13294B", "#0F9E8E"

st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def load_data():
    """Load a flat order-item table: one row per item, with date/country/category."""
    conn = sqlite3.connect("sales.db")
    df = pd.read_sql("""
        SELECT o.order_id, o.order_date, o.status,
               c.country, p.category, p.name AS product,
               i.quantity, i.unit_price,
               i.quantity * i.unit_price AS revenue
        FROM order_items i
        JOIN orders o    ON o.order_id = i.order_id
        JOIN customers c ON c.customer_id = o.customer_id
        JOIN products p  ON p.product_id = i.product_id
        WHERE o.status = 'completed'
    """, conn, parse_dates=["order_date"])
    conn.close()
    return df


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
min_d, max_d = df["order_date"].min(), df["order_date"].max()
date_range = st.sidebar.date_input("Date range", (min_d, max_d),
                                   min_value=min_d, max_value=max_d)
countries = st.sidebar.multiselect("Country", sorted(df["country"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()))

mask = pd.Series(True, index=df.index)
if len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    mask &= df["order_date"].between(start, end)
if countries:
    mask &= df["country"].isin(countries)
if categories:
    mask &= df["category"].isin(categories)
f = df[mask]

# ---------------- Header + KPIs ----------------
st.title("📊 Online Retail — Sales Dashboard")
st.caption("Interactive BI dashboard over a two-year online-retail dataset.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"£{f['revenue'].sum():,.0f}")
c2.metric("Orders", f"{f['order_id'].nunique():,}")
aov = f.groupby("order_id")["revenue"].sum().mean() if len(f) else 0
c3.metric("Avg order value", f"£{aov:,.0f}")
c4.metric("Units sold", f"{int(f['quantity'].sum()):,}")

st.divider()

# ---------------- Charts ----------------
left, right = st.columns(2)

monthly = (f.set_index("order_date").resample("MS")["revenue"].sum().reset_index())
fig1 = px.line(monthly, x="order_date", y="revenue", markers=True,
               title="Monthly revenue", color_discrete_sequence=[TEAL])
left.plotly_chart(fig1, use_container_width=True)

bycat = f.groupby("category")["revenue"].sum().sort_values(ascending=False).reset_index()
fig2 = px.bar(bycat, x="category", y="revenue", title="Revenue by category",
              color_discrete_sequence=[NAVY])
right.plotly_chart(fig2, use_container_width=True)

bycountry = f.groupby("country")["revenue"].sum().sort_values().reset_index()
fig3 = px.bar(bycountry, x="revenue", y="country", orientation="h",
              title="Revenue by country", color_discrete_sequence=[TEAL])
left.plotly_chart(fig3, use_container_width=True)

top = (f.groupby("product")["revenue"].sum().sort_values(ascending=False)
       .head(10).reset_index())
right.subheader("Top 10 products")
right.dataframe(top, use_container_width=True, hide_index=True)
