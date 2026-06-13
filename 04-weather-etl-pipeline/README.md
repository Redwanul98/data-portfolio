# Weather ETL Pipeline (Python + SQLite)

A small but complete **Extract → Transform → Load** pipeline that pulls daily
weather for several cities from the free **Open-Meteo API**, reshapes it, and stores
it in a SQLite database. Re-running it updates existing days instead of duplicating
them (an **idempotent** load), so it's safe to run on a schedule to build a growing
weather history.

## Pipeline
| Stage | What happens |
|-------|--------------|
| **Extract** | Call the Open-Meteo archive API for each city (no API key needed) |
| **Transform** | Reshape the nested JSON into tidy one-row-per-city-per-day records |
| **Load** | Upsert into SQLite (`ON CONFLICT ... DO UPDATE`) so reruns don't duplicate |

## Tools
- **requests** — API calls
- **SQLite** — storage
- Clear separation of `extract()` / `transform()` / `load()` functions

## How to run
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (source venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python etl.py                          # last 30 days, default cities
python etl.py --start 2024-01-01 --end 2024-03-31
```

## Run it on a schedule
Because the load is idempotent, you can run it daily to accumulate history:
- **Windows** — Task Scheduler → new task → action: `python C:\path\to\etl.py`
- **macOS/Linux** — a cron entry, e.g. `0 6 * * * python /path/to/etl.py`

## What this demonstrates
ETL design, consuming a REST API, parsing nested JSON, database schema design with a
composite primary key, idempotent/upsert loading, and writing a job that's safe to
automate — core data-engineering fundamentals.

## Next steps
- Add more weather variables or cities (edit the `CITIES` dict).
- Add a small `analyze.py` to chart trends from the collected data.
