
import sqlite3
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test.db"

        self.connection = sqlite3.connect(db_path)
        self.connection.execute("PRAGMA foreign_keys = ON")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            self.connection.executescript(file.read())

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def test_tables_exist(self):
        cursor = self.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )

        tables = [row[0] for row in cursor.fetchall()]

        for table in [
            "Found_Items",
            "Missing_Reports",
            "Claims",
            "History"
        ]:
            self.assertIn(table, tables)

    def test_insert_found_item(self):
        cursor = self.connection.execute("""
            INSERT INTO Found_Items
            (name, description, category, date_found, location_found)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "Black Wallet",
            "Black leather wallet",
            "Personal Items",
            "2026-12-17",
            "University Library"
        ))

        self.assertGreater(cursor.lastrowid, 0)

    def test_insert_claim(self):
        cursor = self.connection.execute("""
            INSERT INTO Found_Items
            (name, description, category, date_found, location_found)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "Phone",
            "Black smartphone",
            "Electronics",
            "2026-12-17",
            "Cafeteria"
        ))

        item_id = cursor.lastrowid

        self.connection.execute("""
            INSERT INTO Claims
            (item_id, student_name, identifying_details, claim_date)
            VALUES (?, ?, ?, ?)
        """, (
            item_id,
            "Ahmed",
            "Has a blue phone case",
            "2026-12-17"
        ))

        result = self.connection.execute(
            "SELECT * FROM Claims WHERE item_id = ?",
            (item_id,)
        ).fetchone()

        self.assertIsNotNone(result)
        self.assertEqual(result[2], "Ahmed")

    def test_insert_history(self):
        cursor = self.connection.execute("""
            INSERT INTO Found_Items
            (name, description, category, date_found, location_found)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "Keys",
            "Set of keys",
            "Personal Items",
            "2026-12-17",
            "Room A"
        ))

        item_id = cursor.lastrowid

        self.connection.execute("""
            INSERT INTO History
            (item_id, action, new_status, event_date, details)
            VALUES (?, ?, ?, ?, ?)
        """, (
            item_id,
            "Item Found",
            "STORED",
            "2026-12-17",
            "Initial registration"
        ))

        result = self.connection.execute(
            "SELECT * FROM History WHERE item_id = ?",
            (item_id,)
        ).fetchone()

        self.assertIsNotNone(result)

    def test_foreign_key_constraint(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute("""
                INSERT INTO Claims
                (item_id, student_name, identifying_details, claim_date)
                VALUES (?, ?, ?, ?)
            """, (
                99999,
                "Ahmed",
                "Test details",
                "2026-12-17"
            ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
