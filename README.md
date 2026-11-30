# Immigration Data Engineering Pipeline

A portfolio project that turns a raw immigration-arrivals CSV into a cleaned analytical SQLite dataset. The pipeline standardizes fields, validates records, derives reporting columns, and produces SQL analysis examples.

> The bundled dataset is entirely synthetic. It does not represent real people, actual border events, or official immigration statistics.

## Architecture

Raw CSV → Python validation & transformation → SQLite warehouse-style table → SQL analysis

## Skills demonstrated

- Batch ETL with Python and CSV
- Data validation and rejected-row handling
- Date parsing and derived calendar attributes
- Dimensional-style analytical table design
- SQL aggregations for monthly and country-level reporting

## Project structure

```
immigration-data-engineering/
├── data/raw/immigration_arrivals.csv
├── output/                 # generated SQLite database and rejects
├── sql/analytics.sql
├── src/pipeline.py
├── tests/test_pipeline.py
└── README.md
```

## Requirements

Python 3.10+; standard library only.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
python src/pipeline.py
python -m unittest discover -s tests -v
```

The pipeline creates `output/immigration.db` and `output/rejected_rows.csv`.

## Example analysis

```sql
SELECT arrival_year, arrival_month, SUM(arrival_count) AS arrivals
FROM immigration_arrivals
GROUP BY arrival_year, arrival_month
ORDER BY arrival_year, arrival_month;
```

See [sql/analytics.sql](sql/analytics.sql) for more examples.

## Data dictionary

| Column | Description |
| --- | --- |
| record_id | Unique source row identifier |
| arrival_date | Date represented by the record (YYYY-MM-DD) |
| origin_country | Synthetic country label |
| destination_country | Synthetic destination label |
| visa_category | Broad fictional visa category |
| arrival_count | Non-negative count represented by the row |
| arrival_year / arrival_month | Derived calendar fields |

## Data quality rules

- Required fields must be present.
- Dates must use valid ISO format.
- Arrival counts must be whole numbers greater than or equal to zero.
- Duplicate record IDs are rejected.

## Extensions

- Ingest official open datasets after reviewing their licensing and documentation
- Add Airflow scheduling and incremental partitions
- Model dimensions and facts in dbt
- Load into PostgreSQL or a cloud data warehouse
