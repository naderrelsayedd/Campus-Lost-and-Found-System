
import unittest
import tempfile
import sqlite3
from pathlib import Path

from services.claims_service import ClaimsService


class TestClaimsService(unittest.TestCase):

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

        self.service = ClaimsService(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_submit_claim(self):
        claim = self.service.submit_claim(
            1, "Ahmed", "Black Samsung phone"
        )

        self.assertEqual(claim.status, "PENDING")
        self.assertEqual(self.service.get_queue_size(), 1)

    def test_fifo_order(self):
        self.service.submit_claim(
            1, "Ahmed", "Black Samsung phone"
        )

        # A second pending claim for the same item is not allowed.
        # Add another found item for this test.
        connection = sqlite3.connect(self.db_path)
        connection.execute("""
            INSERT INTO Found_Items (
                name, description, category,
                date_found, location_found, status
            )
            VALUES (
                'Laptop', 'Silver laptop',
                'Electronics', '2026-12-15',
                'Library', 'STORED'
            )
        """)
        connection.commit()
        connection.close()

        self.service.found_service.load_items()

        self.service.submit_claim(
            2, "Omar", "Silver laptop"
        )

        claims = self.service.get_pending_claims()

        self.assertEqual(claims[0].student_name, "Ahmed")
        self.assertEqual(claims[1].student_name, "Omar")

    def test_approve_claim(self):
        self.service.submit_claim(
            1, "Ahmed", "Black Samsung phone"
        )

        claim = self.service.process_next_claim(
            True, "Admin"
        )

        self.assertEqual(claim.status, "APPROVED")

        item = self.service.found_service.search_item(1)
        self.assertEqual(item.status, "CLAIMED")

    def test_reject_claim(self):
        self.service.submit_claim(
            1, "Ahmed", "Incorrect details"
        )

        claim = self.service.process_next_claim(
            False, "Admin"
        )

        self.assertEqual(claim.status, "REJECTED")

        item = self.service.found_service.search_item(1)
        self.assertEqual(item.status, "STORED")

    def test_empty_queue(self):
        result = self.service.process_next_claim(
            True, "Admin"
        )

        self.assertIsNone(result)

    def test_item_not_found(self):
        with self.assertRaises(ValueError):
            self.service.submit_claim(
                999, "Ahmed", "Unknown item"
            )

    def test_duplicate_pending_claim(self):
        self.service.submit_claim(
            1, "Ahmed", "Black Samsung phone"
        )

        with self.assertRaises(ValueError):
            self.service.submit_claim(
                1, "Omar", "Another description"
            )

    def test_missing_verifier(self):
        self.service.submit_claim(
            1, "Ahmed", "Black Samsung phone"
        )

        with self.assertRaises(ValueError):
            self.service.process_next_claim(True, "")

        self.assertEqual(self.service.get_queue_size(), 1)

    def test_pending_claims_persistence(self):
        self.service.submit_claim(
            1, "Ahmed", "Black Samsung phone"
        )

        new_service = ClaimsService(self.db_path)

        self.assertEqual(new_service.get_queue_size(), 1)
        self.assertEqual(
            new_service.get_next_claim().student_name,
            "Ahmed"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
