"""Synthetic immigration arrivals ETL pipeline using Python and SQLite."""
import csv
import logging
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "raw" / "immigration_arrivals.csv"
DB_PATH = ROOT / "output" / "immigration.db"
REJECTS_PATH = ROOT / "output" / "rejected_rows.csv"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def extract(path=SOURCE):
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def transform(rows):
    accepted, rejected, seen = [], [], set()
    required = ("record_id", "arrival_date", "origin_country",
                "destination_country", "visa_category", "arrival_count")
    for row in rows:
        reason = None
        if any(not (row.get(key) or "").strip() for key in required):
            reason = "missing_required_field"
        elif row["record_id"] in seen:
            reason = "duplicate_record_id"
        else:
            try:
                parsed_date = date.fromisoformat(row["arrival_date"])
                count = int(row["arrival_count"])
                if count < 0:
                    reason = "arrival_count_must_be_non_negative"
            except (ValueError, TypeError):
                reason = "invalid_date_or_arrival_count"

        if reason:
            rejected.append({**row, "rejection_reason": reason})
            continue

        seen.add(row["record_id"])
        accepted.append({
            "record_id": row["record_id"].strip(),
            "arrival_date": parsed_date.isoformat(),
            "origin_country": row["origin_country"].strip(),
            "destination_country": row["destination_country"].strip(),
            "visa_category": row["visa_category"].strip().title(),
            "arrival_count": count,
            "arrival_year": parsed_date.year,
            "arrival_month": parsed_date.month,
        })
    return accepted, rejected


def load(rows, database=DB_PATH):
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS immigration_arrivals (
                record_id TEXT PRIMARY KEY, arrival_date TEXT NOT NULL,
                origin_country TEXT NOT NULL, destination_country TEXT NOT NULL,
                visa_category TEXT NOT NULL, arrival_count INTEGER NOT NULL,
                arrival_year INTEGER NOT NULL, arrival_month INTEGER NOT NULL
            )
        """)
        connection.execute("DELETE FROM immigration_arrivals")
        connection.executemany("""
            INSERT INTO immigration_arrivals VALUES (
                :record_id, :arrival_date, :origin_country, :destination_country,
                :visa_category, :arrival_count, :arrival_year, :arrival_month
            )
        """, rows)


def write_rejects(rows, path=REJECTS_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = list(rows[0]) if rows else ["record_id", "rejection_reason"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def run():
    raw = extract()
    accepted, rejected = transform(raw)
    load(accepted)
    write_rejects(rejected)
    result = {"extracted": len(raw), "loaded": len(accepted), "rejected": len(rejected)}
    logger.info("Pipeline finished: %s", result)
    return result


if __name__ == "__main__":
    run()
