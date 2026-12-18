"""End-to-end system tests matching the CSE111 Campus Lost and Found specification."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from data_structures.linked_list import LinkedList
from services.claims_service import ClaimsService
from services.found_items_service import FoundItemsService
from services.history_service import HistoryService
from services.missing_items_service import MissingItemsService
from services.reports_service import ReportsService


class TestCampusLostAndFoundSystem(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_system.db"

        schema_path = (
            Path(__file__).resolve().parents[1]
            / "database"
            / "schema.sql"
        )
        connection = sqlite3.connect(self.db_path)
        with open(schema_path, "r", encoding="utf-8") as file:
            connection.executescript(file.read())
        connection.close()

        # Wire shared services exactly like console.py and gui/app.py
        self.history_service = HistoryService(self.db_path)
        self.found_service = FoundItemsService(
            self.db_path, history_service=self.history_service
        )
        self.missing_service = MissingItemsService(
            self.db_path, found_service=self.found_service
        )
        self.claims_service = ClaimsService(
            self.db_path,
            found_service=self.found_service,
            history_service=self.history_service
        )
        self.reports_service = ReportsService(
            self.db_path, found_service=self.found_service
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_pdf_blue_backpack_workflow(self):
        """Example workflow from CSE111 project description (page 2)."""
        backpack = self.found_service.add_item(
            "Blue Backpack",
            "Navy blue backpack with laptop sleeve and red keychain",
            "Bags",
            "2026-12-10",
            "Library",
            "Staff A"
        )

        # Student submits missing report with slightly different wording
        report = self.missing_service.add_report(
            "Noor",
            "Backpack",
            "Lost my blue backpack with red keychain",
            "Bags",
            "2026-12-10",
            "Library"
        )

        # Search stored items by category, date, location, and description
        search_results = self.found_service.search_stored_items(
            category="Bags",
            date_found="2026-12-10",
            location="Library",
            description="keychain"
        )
        self.assertEqual([item.item_id for item in search_results], [backpack.item_id])

        # Possible matches use simple shared-word matching and descending selection sort
        matches = self.missing_service.find_possible_matches(report.report_id)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0][0].item_id, backpack.item_id)
        self.assertGreaterEqual(matches[0][1], 7)

        # Claim cannot jump straight to RETURNED before verification
        with self.assertRaises(ValueError):
            self.found_service.update_status(backpack.item_id, "RETURNED")

        # Claim placed in FIFO queue, verified, then item marked RETURNED
        claim = self.claims_service.submit_claim(
            backpack.item_id, "Noor", "Red keychain attached to front zipper"
        )
        self.assertEqual(claim.status, "PENDING")
        self.assertEqual(self.claims_service.get_queue_size(), 1)

        processed = self.claims_service.process_next_claim(True, "Staff B")
        self.assertEqual(processed.status, "APPROVED")
        self.assertEqual(self.found_service.search_item(backpack.item_id).status, "CLAIMED")

        self.found_service.update_status(
            backpack.item_id, "RETURNED", "Handed over after ID verification"
        )
        self.assertEqual(self.found_service.search_item(backpack.item_id).status, "RETURNED")

        # History is returned through custom LinkedList in chronological order
        history_list = self.history_service.get_item_history_list(backpack.item_id)
        self.assertIsInstance(history_list, LinkedList)
        actions = [event.action for event in history_list.get_all()]
        self.assertEqual(actions, ["ITEM_ADDED", "CLAIM_APPROVED", "STATUS_UPDATED"])

    def test_shared_bst_sync_and_fifo_queue_with_rejection(self):
        """New items are immediately visible to claims, matching, and reports."""
        item1 = self.found_service.add_item(
            "Phone", "Black smartphone", "Electronics", "2026-12-12", "Cafeteria"
        )
        item2 = self.found_service.add_item(
            "Wallet", "Brown leather wallet", "Personal", "2026-12-09", "Hall B"
        )

        self.claims_service.submit_claim(item1.item_id, "Ali", "Wrong case color")
        self.claims_service.submit_claim(item2.item_id, "Sara", "Has university ID inside")

        # Disposing item1 while it has a pending claim must be blocked
        with self.assertRaises(ValueError):
            self.found_service.update_status(item1.item_id, "DISPOSED")

        # FIFO: first claim (item1) rejected -> item1 stays STORED
        first = self.claims_service.process_next_claim(False, "Staff A")
        self.assertEqual(first.item_id, item1.item_id)
        self.assertEqual(first.status, "REJECTED")
        self.assertEqual(self.found_service.search_item(item1.item_id).status, "STORED")

        # Now item1 has no pending claim and can be disposed
        self.assertTrue(self.found_service.update_status(item1.item_id, "DISPOSED"))

        # Second claim (item2) approved -> item2 is CLAIMED
        second = self.claims_service.process_next_claim(True, "Staff A")
        self.assertEqual(second.item_id, item2.item_id)
        self.assertEqual(second.status, "APPROVED")
        self.assertEqual(self.found_service.search_item(item2.item_id).status, "CLAIMED")

        # Unclaimed report excludes CLAIMED items; unresolved includes both
        self.assertEqual(
            self.reports_service.get_unresolved_items("date_found", include_claimed=False),
            []
        )
        unresolved = self.reports_service.get_unresolved_items(
            "date_found", include_claimed=True
        )
        self.assertEqual([item.item_id for item in unresolved], [item2.item_id])

    def test_case_insensitive_sorting_and_unclaimed_report(self):
        """Reports sort unclaimed items case-insensitively with custom merge_sort."""
        self.found_service.add_item(
            "Book", "Data structures book", "books", "2026-12-14", "Library"
        )
        self.found_service.add_item(
            "Charger", "Laptop charger", "Accessories", "2026-12-08", "Lab 2"
        )
        self.found_service.add_item(
            "Bottle", "Metal bottle", "Personal", "2026-12-11", "Gym"
        )

        by_date = self.reports_service.get_unresolved_items(
            "date_found", include_claimed=False
        )
        self.assertEqual(
            [item.date_found for item in by_date],
            ["2026-12-08", "2026-12-11", "2026-12-14"]
        )

        by_category = self.reports_service.get_unresolved_items(
            "category", include_claimed=False
        )
        self.assertEqual(
            [item.category for item in by_category],
            ["Accessories", "books", "Personal"]
        )

    def test_input_validation(self):
        """Empty required fields and invalid dates are rejected in services."""
        with self.assertRaises(ValueError):
            self.found_service.add_item(
                "   ", "Desc", "Bags", "2026-12-10", "Library"
            )
        with self.assertRaises(ValueError):
            self.found_service.add_item(
                "Keys", "Desc", "Personal", "12-10-2026", "Library"
            )
        with self.assertRaises(ValueError):
            self.missing_service.add_report(
                "Omar", "Keys", "Silver keys", "Personal", "invalid-date", "Gate"
            )

        item = self.found_service.add_item(
            "Keys", "Three silver keys", "Personal", "2026-12-10", "Gate"
        )
        with self.assertRaises(ValueError):
            self.claims_service.submit_claim(item.item_id, "", "Has green tag")


if __name__ == "__main__":
    unittest.main(verbosity=2)
