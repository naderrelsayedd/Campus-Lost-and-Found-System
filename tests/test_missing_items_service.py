
import unittest
import tempfile
from pathlib import Path
import sqlite3

from services.missing_items_service import MissingItemsService


class TestMissingItemsService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        project_root = Path(__file__).resolve().parents[1]
        schema_path = project_root / "database" / "schema.sql"

        connection = sqlite3.connect(self.db_path)

        with open(schema_path, "r", encoding="utf-8") as file:
            connection.executescript(file.read())

        connection.close()

        self.service = MissingItemsService(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_report(self):
        report = self.service.add_report(
            "Ahmed",
            "Phone",
            "Black Samsung phone",
            "Electronics",
            "2026-12-15",
            "Library"
        )

        self.assertIsNotNone(report.report_id)
        self.assertEqual(report.item_name, "Phone")

    def test_get_all_reports(self):
        self.service.add_report(
            "Ahmed", "Phone", "Black phone",
            "Electronics", "2026-12-15", "Library"
        )

        reports = self.service.get_all_reports()

        self.assertEqual(len(reports), 1)

    def test_search_reports(self):
        self.service.add_report(
            "Ahmed", "Phone", "Black Samsung phone",
            "Electronics", "2026-12-15", "Library"
        )

        results = self.service.search_reports("Samsung")

        self.assertEqual(len(results), 1)

    def test_search_no_results(self):
        results = self.service.search_reports("Laptop")

        self.assertEqual(len(results), 0)

    def test_find_possible_matches(self):
        connection = sqlite3.connect(self.db_path)

        connection.execute("""
            INSERT INTO Found_Items (
                name, description, category,
                date_found, location_found, status
            )
            VALUES (
                'Phone', 'Black Samsung phone',
                'Electronics', '2026-12-15',
                'Library', 'STORED'
            )
        """)

        connection.commit()
        connection.close()

        self.service.found_service.load_items()

        report = self.service.add_report(
            "Ahmed",
            "Phone",
            "Black Samsung phone",
            "Electronics",
            "2026-12-15",
            "Library"
        )

        matches = self.service.find_possible_matches(report.report_id)

        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0][0].name, "Phone")

    def test_missing_report_matches_not_found(self):
        matches = self.service.find_possible_matches(999)

        self.assertEqual(matches, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
