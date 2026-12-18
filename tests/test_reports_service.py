
import unittest
import tempfile
import sqlite3
from pathlib import Path

from services.reports_service import ReportsService


class TestReportsService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        schema_path = (
            Path(__file__).resolve().parents[1]
            / "database"
            / "schema.sql"
        )

        connection = sqlite3.connect(self.db_path)

        with open(schema_path, "r", encoding="utf-8") as file:
            connection.executescript(file.read())

        test_items = [
            ("Laptop", "Black laptop", "Electronics",
             "2026-12-10", "Library", "STORED"),
            ("Phone", "Samsung phone", "Electronics",
             "2026-12-12", "Cafeteria", "CLAIMED"),
            ("Wallet", "Brown wallet", "Personal",
             "2026-12-08", "Classroom", "RETURNED"),
            ("Book", "Programming book", "Books",
             "2026-12-09", "Library", "DISPOSED")
        ]

        connection.executemany("""
            INSERT INTO Found_Items (
                name, description, category,
                date_found, location_found, status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, test_items)

        connection.commit()
        connection.close()

        self.service = ReportsService(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_unresolved_items(self):
        items = self.service.get_unresolved_items()

        self.assertEqual(len(items), 2)

        for item in items:
            self.assertIn(item.status, ("STORED", "CLAIMED"))

    def test_sort_by_date(self):
        items = self.service.get_unresolved_items("date_found")

        dates = [item.date_found for item in items]

        self.assertEqual(
            dates,
            ["2026-12-10", "2026-12-12"]
        )

    def test_sort_by_category(self):
        items = self.service.get_unresolved_items("category")

        categories = [item.category for item in items]

        self.assertEqual(categories, sorted(categories))

    def test_get_items_by_status(self):
        items = self.service.get_items_by_status("STORED")

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].name, "Laptop")

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            self.service.get_items_by_status("LOST")

    def test_invalid_sort_option(self):
        with self.assertRaises(ValueError):
            self.service.get_unresolved_items("name")

    def test_status_summary(self):
        summary = self.service.get_status_summary()

        self.assertEqual(summary["STORED"], 1)
        self.assertEqual(summary["CLAIMED"], 1)
        self.assertEqual(summary["RETURNED"], 1)
        self.assertEqual(summary["DISPOSED"], 1)
        self.assertEqual(summary["TOTAL"], 4)
        self.assertEqual(summary["UNRESOLVED"], 2)


if __name__ == "__main__":
    unittest.main()
    