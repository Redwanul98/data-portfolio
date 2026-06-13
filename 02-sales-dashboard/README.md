# Sales Dashboard (Streamlit + Plotly)

An interactive **business-intelligence dashboard** over a two-year online-retail
dataset. Filter by date range, country and category in the sidebar, and the KPIs
and charts update live — the kind of self-serve dashboard a BI analyst builds so
stakeholders can explore the numbers themselves.

![dashboard](preview.png)

## Tools
- **Streamlit** — dashboard / web-app framework
- **Plotly** — interactive charts
- **pandas** + **SQLite** — data access and aggregation

## Features
- KPI cards: revenue, orders, average order value, units sold
- Monthly revenue trend, revenue by category, revenue by country
- Top-10 products table
- Sidebar filters (date range, country, category) that update everything live

## How to run
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (source venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python generate_data.py        # build sales.db (first time only)
streamlit run app.py
```
Streamlit opens the dashboard in your browser at http://localhost:8501.

> Tip: add a screenshot named `preview.png` once it's running, so the image at the
> top of this README displays on GitHub.

## Data
Same four-table SQLite dataset as the SQL analysis project (`generate_data.py`,
seeded). Revenue is from completed orders only.

## Skills demonstrated
Building an interactive dashboard, BI/KPI design, data aggregation with pandas,
SQL data access, turning raw data into a stakeholder-facing tool.
