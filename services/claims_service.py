
import sqlite3
from datetime import datetime
from pathlib import Path

from models.claim import Claim
from data_structures.queue import Queue
from services.found_items_service import FoundItemsService


class ClaimsService:
    """Manage item claims using SQLite and a custom FIFO Queue."""

    def __init__(self, db_path=None, found_service=None, history_service=None):
        if db_path is None:
            db_path = (
                Path(__file__).resolve().parents[1]
                / "database"
                / "campus.db"
            )

        self.db_path = str(db_path)

        self.pending_queue = Queue()
        self.found_service = (
            found_service
            if found_service is not None
            else FoundItemsService(self.db_path, history_service=history_service)
        )
        self.history_service = history_service

        self.load_pending_claims()

    def _get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def load_pending_claims(self):
        """Load pending claims into the custom FIFO Queue."""

        self.pending_queue = Queue()
        connection = self._get_connection()

        try:
            rows = connection.execute("""
                SELECT * FROM Claims
                WHERE status = 'PENDING'
                ORDER BY claim_id ASC
            """).fetchall()

            for row in rows:
                claim = Claim(
                    claim_id=row["claim_id"],
                    item_id=row["item_id"],
                    student_name=row["student_name"],
                    identifying_details=row["identifying_details"],
                    claim_date=row["claim_date"],
                    status=row["status"],
                    verified_by=row["verified_by"]
                )

                self.pending_queue.enqueue(claim)

        finally:
            connection.close()

    def submit_claim(
        self,
        item_id,
        student_name,
        identifying_details
    ):
        """Register a new claim and add it to the FIFO Queue."""

        if not student_name or not str(student_name).strip():
            raise ValueError("Student name is required.")
        if not identifying_details or not str(identifying_details).strip():
            raise ValueError("Identifying details are required.")

        student_name = str(student_name).strip()
        identifying_details = str(identifying_details).strip()

        item = self.found_service.search_item(item_id)

        if item is None:
            raise ValueError("Item does not exist.")

        if item.status != "STORED":
            raise ValueError("This item is not available for claiming.")

        connection = self._get_connection()

        try:
            # Prevent multiple pending claims for the same item.
            existing_claim = connection.execute("""
                SELECT claim_id FROM Claims
                WHERE item_id = ? AND status = 'PENDING'
            """, (item_id,)).fetchone()

            if existing_claim is not None:
                raise ValueError(
                    "This item already has a pending claim."
                )

            claim_date = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            cursor = connection.execute("""
                INSERT INTO Claims (
                    item_id,
                    student_name,
                    identifying_details,
                    claim_date,
                    status
                )
                VALUES (?, ?, ?, ?, 'PENDING')
            """, (
                item_id,
                student_name,
                identifying_details,
                claim_date
            ))

            claim_id = cursor.lastrowid
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        claim = Claim(
            claim_id=claim_id,
            item_id=item_id,
            student_name=student_name,
            identifying_details=identifying_details,
            claim_date=claim_date,
            status="PENDING"
        )

        self.pending_queue.enqueue(claim)

        return claim

    def get_pending_claims(self):
        """Return pending claims in FIFO order."""

        return self.pending_queue.display()

    def get_next_claim(self):
        """View the next claim without removing it."""

        return self.pending_queue.peek()

    def get_queue_size(self):
        """Return the number of pending claims."""

        return self.pending_queue.get_size()

    def process_next_claim(self, verified, verified_by):
        """
        Process the oldest pending claim.

        If verified is True, approve the claim and mark the item
        as CLAIMED.

        If verified is False, reject the claim without changing
        the item's status.
        """

        if not isinstance(verified, bool):
            raise ValueError("Verification must be True or False.")

        if not verified_by or not verified_by.strip():
            raise ValueError("The verifier name is required.")

        claim = self.pending_queue.peek()

        if claim is None:
            return None

        connection = self._get_connection()

        try:
            if verified:
                item = self.found_service.search_item(claim.item_id)

                if item is None or item.status != "STORED":
                    raise ValueError(
                        "The item is no longer available."
                    )

                new_status = "APPROVED"
                action = "CLAIM_APPROVED"

                connection.execute("""
                    UPDATE Found_Items
                    SET status = 'CLAIMED'
                    WHERE item_id = ? AND status = 'STORED'
                """, (claim.item_id,))

                if connection.execute(
                    "SELECT changes()"
                ).fetchone()[0] != 1:
                    raise ValueError(
                        "The item status could not be updated."
                    )

                old_item_status = "STORED"
                new_item_status = "CLAIMED"

            else:
                new_status = "REJECTED"
                action = "CLAIM_REJECTED"

                current_row = connection.execute(
                    "SELECT status FROM Found_Items WHERE item_id = ?",
                    (claim.item_id,)
                ).fetchone()
                current_status = (
                    current_row["status"] if current_row else "STORED"
                )
                old_item_status = current_status
                new_item_status = current_status

            connection.execute("""
                UPDATE Claims
                SET status = ?, verified_by = ?
                WHERE claim_id = ? AND status = 'PENDING'
            """, (
                new_status,
                verified_by.strip(),
                claim.claim_id
            ))

            if connection.execute(
                "SELECT changes()"
            ).fetchone()[0] != 1:
                raise ValueError(
                    "Claim is no longer pending."
                )

            event_date = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            connection.execute("""
                INSERT INTO History (
                    item_id,
                    action,
                    old_status,
                    new_status,
                    event_date,
                    details
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                claim.item_id,
                action,
                old_item_status,
                new_item_status,
                event_date,
                f"Claim {claim.claim_id} processed by "
                f"{verified_by.strip()}"
            ))

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        # Remove the claim only after the database transaction succeeds.
        processed_claim = self.pending_queue.dequeue()

        processed_claim.status = new_status
        processed_claim.verified_by = verified_by.strip()

        # Keep the in-memory BST and History LinkedList synchronized with SQLite.
        if verified:
            item = self.found_service.search_item(claim.item_id)
            if item is not None:
                item.status = "CLAIMED"

        if self.history_service is not None:
            self.history_service.load_history()

        return processed_claim

    def get_claim_by_id(self, claim_id):
        """Find a claim by its ID in the database."""

        connection = self._get_connection()

        try:
            row = connection.execute("""
                SELECT * FROM Claims
                WHERE claim_id = ?
            """, (claim_id,)).fetchone()

            if row is None:
                return None

            return Claim(
                claim_id=row["claim_id"],
                item_id=row["item_id"],
                student_name=row["student_name"],
                identifying_details=row["identifying_details"],
                claim_date=row["claim_date"],
                status=row["status"],
                verified_by=row["verified_by"]
            )

        finally:
            connection.close()
