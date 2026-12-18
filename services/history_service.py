
import sqlite3
from datetime import datetime
from pathlib import Path

from data_structures.linked_list import LinkedList
from models.history_event import HistoryEvent


class HistoryService:
    """Manage item claim and status history using SQLite and a custom Linked List."""

    def __init__(self, db_path=None):
        if db_path is None:
            db_path = (
                Path(__file__).resolve().parents[1]
                / "database"
                / "campus.db"
            )

        self.db_path = str(db_path)
        self.events = LinkedList()
        self.load_history()

    def _get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _row_to_event(self, row):
        return HistoryEvent(
            event_id=row["event_id"],
            item_id=row["item_id"],
            action=row["action"],
            old_status=row["old_status"],
            new_status=row["new_status"],
            event_date=row["event_date"],
            details=row["details"]
        )

    def load_history(self):
        """Load all history events from SQLite into the custom Linked List."""

        self.events.clear()
        connection = self._get_connection()

        try:
            rows = connection.execute("""
                SELECT * FROM History
                ORDER BY event_id ASC
            """).fetchall()

            for row in rows:
                self.events.append(self._row_to_event(row))

        finally:
            connection.close()

    def add_event(
        self,
        item_id,
        action,
        old_status=None,
        new_status=None,
        details=None
    ):
        """Record a new event in SQLite and append it to the Linked List."""

        if not action or not str(action).strip():
            raise ValueError("Action is required.")

        event_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        connection = self._get_connection()

        try:
            cursor = connection.execute("""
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
                item_id,
                action.strip(),
                old_status,
                new_status,
                event_date,
                details
            ))

            event_id = cursor.lastrowid
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        event = HistoryEvent(
            event_id=event_id,
            item_id=item_id,
            action=action.strip(),
            old_status=old_status,
            new_status=new_status,
            event_date=event_date,
            details=details
        )
        self.events.append(event)

        return event

    def get_item_history_list(self, item_id):
        """Return a custom LinkedList containing all events for a specific item."""

        item_history = LinkedList()
        current = self.events.head

        while current is not None:
            if current.data.item_id == item_id:
                item_history.append(current.data)
            current = current.next

        return item_history

    def get_item_history(self, item_id):
        """Return all history events for a specific item in chronological order."""

        self.load_history()
        return self.get_item_history_list(item_id).get_all()

    def get_all_history(self):
        """Return all history events in chronological order from the Linked List."""

        self.load_history()
        return self.events.get_all()

    def get_history_count(self, item_id):
        """Return the number of history events for an item."""

        self.load_history()
        return self.get_item_history_list(item_id).get_size()
