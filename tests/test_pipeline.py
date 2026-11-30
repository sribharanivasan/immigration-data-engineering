import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pipeline import transform, load


class TestImmigrationPipeline(unittest.TestCase):
    def valid_row(self):
        return {
            "record_id": "X1", "arrival_date": "2026-04-01",
            "origin_country": "Country_A", "destination_country": "Country_X",
            "visa_category": "work", "arrival_count": "25"
        }

    def test_transform_derives_calendar_fields(self):
        accepted, rejected = transform([self.valid_row()])
        self.assertEqual(rejected, [])
        self.assertEqual(accepted[0]["arrival_year"], 2026)
        self.assertEqual(accepted[0]["arrival_month"], 4)
        self.assertEqual(accepted[0]["visa_category"], "Work")

    def test_negative_count_is_rejected(self):
        row = self.valid_row()
        row["arrival_count"] = "-1"
        accepted, rejected = transform([row])
        self.assertEqual(accepted, [])
        self.assertEqual(len(rejected), 1)

    def test_duplicate_id_is_rejected(self):
        row = self.valid_row()
        accepted, rejected = transform([row, row])
        self.assertEqual(len(accepted), 1)
        self.assertEqual(rejected[0]["rejection_reason"], "duplicate_record_id")

    def test_load_persists_rows(self):
        accepted, _ = transform([self.valid_row()])
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "test.db"
            load(accepted, db)
            with __import__("sqlite3").connect(db) as connection:
                count = connection.execute("SELECT COUNT(*) FROM immigration_arrivals").fetchone()[0]
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
