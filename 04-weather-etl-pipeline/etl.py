"""
Weather ETL Pipeline.

A small but complete Extract → Transform → Load pipeline:

    Extract   pull daily weather for several cities from the free Open-Meteo API
              (no API key required)
    Transform reshape the nested JSON into tidy one-row-per-city-per-day records
    Load      upsert into a SQLite database (re-running updates rows instead of
              creating duplicates — an idempotent load)

Run it on a schedule (e.g. Windows Task Scheduler / cron) to keep a growing
weather history.

Usage:
    python etl.py                       # last 30 days for the default cities
    python etl.py --start 2024-01-01 --end 2024-03-31
"""

import argparse
import sqlite3
from datetime import date, timedelta

import requests

DB = "weather.db"
API = "https://archive-api.open-meteo.com/v1/archive"

# city -> (latitude, longitude)
CITIES = {
    "London": (51.5074, -0.1278),
    "Dhaka": (23.8103, 90.4125),
    "New York": (40.7128, -74.0060),
    "Berlin": (52.5200, 13.4050),
}


# ---------------- Extract ----------------
def extract(lat, lon, start, end):
    """Fetch daily weather for one location. Returns the parsed JSON 'daily' block."""
    resp = requests.get(API, params={
        "latitude": lat, "longitude": lon,
        "start_date": start, "end_date": end,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "UTC",
    }, timeout=30)
    resp.raise_for_status()
    return resp.json()["daily"]


# ---------------- Transform ----------------
def transform(city, daily):
    """Turn the column-oriented API response into a list of row tuples."""
    rows = []
    for d, tmax, tmin, precip in zip(
        daily["time"],
        daily["temperature_2m_max"],
        daily["temperature_2m_min"],
        daily["precipitation_sum"],
    ):
        rows.append((city, d, tmax, tmin, precip))
    return rows


# ---------------- Load ----------------
def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS weather (
            city        TEXT,
            date        TEXT,
            temp_max    REAL,
            temp_min    REAL,
            precip_mm   REAL,
            PRIMARY KEY (city, date)
        )
    """)


def load(conn, rows):
    """Idempotent upsert: existing (city, date) rows are updated, not duplicated."""
    conn.executemany("""
        INSERT INTO weather (city, date, temp_max, temp_min, precip_mm)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(city, date) DO UPDATE SET
            temp_max = excluded.temp_max,
            temp_min = excluded.temp_min,
            precip_mm = excluded.precip_mm
    """, rows)


# ---------------- Orchestration ----------------
def run(start, end):
    conn = sqlite3.connect(DB)
    init_db(conn)
    total = 0
    for city, (lat, lon) in CITIES.items():
        daily = extract(lat, lon, start, end)
        rows = transform(city, daily)
        load(conn, rows)
        total += len(rows)
        print(f"  {city:<10} {len(rows):>4} days loaded")
    conn.commit()

    # tiny summary so the run is verifiable
    n, ncity = conn.execute(
        "SELECT COUNT(*), COUNT(DISTINCT city) FROM weather").fetchone()
    print(f"\nDatabase now holds {n} rows across {ncity} cities.")
    conn.close()
    return total


def main():
    ap = argparse.ArgumentParser()
    today = date.today()
    ap.add_argument("--start", default=(today - timedelta(days=30)).isoformat())
    ap.add_argument("--end", default=today.isoformat())
    args = ap.parse_args()
    print(f"Running weather ETL for {args.start} -> {args.end}")
    run(args.start, args.end)


if __name__ == "__main__":
    main()
