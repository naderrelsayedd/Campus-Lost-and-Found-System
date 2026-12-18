
import sys
import sqlite3
import tempfile
import unittest

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from services.found_items_service import FoundItemsService


class TestFoundItemsService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        connection = sqlite3.connect(self.db_path)

        schema_path = (
            PROJECT_ROOT / "database" / "schema.sql"
        )

        with open(schema_path, "r", encoding="utf-8") as file:
            connection.executescript(file.read())

        connection.close()

        self.service = FoundItemsService(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_item(self):
        item = self.service.add_item(
            "Black Wallet",
            "Leather wallet",
            "Personal Items",
            "2026-12-17",
            "Library",
            "Staff Member"
        )

        self.assertEqual(item.item_id, 1)
        self.assertEqual(item.status, "STORED")

    def test_search_item(self):
        item = self.service.add_item(
            "Phone",
            "Black smartphone",
            "Electronics",
            "2026-12-17",
            "Cafeteria"
        )

        result = self.service.search_item(item.item_id)

        self.assertIsNotNone(result)
        self.assertEqual(result.name, "Phone")

    def test_search_missing_item(self):
        self.assertIsNone(self.service.search_item(999))

    def test_get_all_items(self):
        self.service.add_item(
            "Wallet", "Black wallet", "Personal",
            "2026-12-17", "Library"
        )

        self.service.add_item(
            "Phone", "Black phone", "Electronics",
            "2026-12-16", "Cafeteria"
        )

        items = self.service.get_all_items()

        self.assertEqual(len(items), 2)
        self.assertLess(
            items[0].item_id,
            items[1].item_id
        )

    def test_persistence(self):
        item = self.service.add_item(
            "Keys", "Three keys", "Personal",
            "2026-12-17", "Room A"
        )

        new_service = FoundItemsService(self.db_path)

        result = new_service.search_item(item.item_id)

        self.assertIsNotNone(result)
        self.assertEqual(result.name, "Keys")

    def test_update_status(self):
        item = self.service.add_item(
            "Bag", "Black bag", "Bags",
            "2026-12-17", "Hall"
        )

        result = self.service.update_status(
            item.item_id,
            "DISPOSED",
            "Test disposal"
        )

        self.assertTrue(result)
        self.assertEqual(item.status, "DISPOSED")

    def test_invalid_status_transition(self):
        item = self.service.add_item(
            "Watch", "Silver watch", "Accessories",
            "2026-12-17", "Library"
        )

        with self.assertRaises(ValueError):
            self.service.update_status(
                item.item_id,
                "RETURNED"
            )

    def test_history_recorded(self):
        item = self.service.add_item(
            "Book", "Math book", "Books",
            "2026-12-17", "Classroom"
        )

        connection = sqlite3.connect(self.db_path)

        result = connection.execute(
            "SELECT action FROM History WHERE item_id = ?",
            (item.item_id,)
        ).fetchone()

        connection.close()

        self.assertEqual(result[0], "ITEM_ADDED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
