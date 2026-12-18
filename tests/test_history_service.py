
import unittest
import tempfile
import sqlite3
from pathlib import Path

from services.history_service import HistoryService


class TestHistoryService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        project_root = Path(__file__).resolve().parents[1]
        schema_path = project_root / "database" / "schema.sql"

        connection = sqlite3.connect(self.db_path)

        with open(schema_path, "r", encoding="utf-8") as file:
            connection.executescript(file.read())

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

        self.service = HistoryService(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_event(self):
        event = self.service.add_event(
            1,
            "ITEM_ADDED",
            None,
            "STORED",
            "New item registered"
        )

        self.assertIsNotNone(event.event_id)
        self.assertEqual(event.item_id, 1)
        self.assertEqual(event.action, "ITEM_ADDED")

    def test_get_item_history(self):
        self.service.add_event(
            1, "ITEM_ADDED", None, "STORED"
        )

        events = self.service.get_item_history(1)

        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].new_status, "STORED")

    def test_get_all_history(self):
        self.service.add_event(
            1, "ITEM_ADDED", None, "STORED"
        )

        self.service.add_event(
            1, "STATUS_UPDATED", "STORED", "DISPOSED"
        )

        events = self.service.get_all_history()

        self.assertEqual(len(events), 2)

    def test_history_count(self):
        self.service.add_event(
            1, "ITEM_ADDED", None, "STORED"
        )

        self.service.add_event(
            1, "STATUS_UPDATED", "STORED", "DISPOSED"
        )

        self.assertEqual(
            self.service.get_history_count(1), 2
        )

    def test_empty_history(self):
        self.assertEqual(
            self.service.get_item_history(1), []
        )

    def test_invalid_item_id(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.service.add_event(
                999, "ITEM_ADDED", None, "STORED"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
