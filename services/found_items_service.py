
import sqlite3
from datetime import datetime
from pathlib import Path

from models.item import Item
from data_structures.bst import BinarySearchTree


def validate_date(date_text, field_name="date"):
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValueError(
            f"{field_name} must be in YYYY-MM-DD format."
        )


def validate_required_text(value, field_name):
    if value is None or not str(value).strip():
        raise ValueError(f"{field_name} is required.")
    return str(value).strip()


class FoundItemsService:
    """Manage found items using SQLite and a custom BST."""

    VALID_STATUSES = {
        "STORED",
        "CLAIMED",
        "RETURNED",
        "DISPOSED"
    }

    ALLOWED_TRANSITIONS = {
        "STORED": {"DISPOSED"},
        "CLAIMED": {"RETURNED"},
        "RETURNED": set(),
        "DISPOSED": set()
    }

    def __init__(self, db_path=None, history_service=None):
        if db_path is None:
            db_path = (
                Path(__file__).resolve().parents[1]
                / "database"
                / "campus.db"
            )

        self.db_path = str(db_path)
        self.history_service = history_service
        self.tree = BinarySearchTree()

        self.load_items()

    def _get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def get_allowed_transitions(self, status):
        """Return valid next statuses reachable via update_status."""
        return sorted(self.ALLOWED_TRANSITIONS.get(status, set()))

    def load_items(self):
        """Load saved items from SQLite into the BST."""

        self.tree = BinarySearchTree()
        connection = self._get_connection()

        try:
            rows = connection.execute(
                "SELECT * FROM Found_Items"
            ).fetchall()

            for row in rows:
                item = Item(
                    item_id=row["item_id"],
                    name=row["name"],
                    description=row["description"],
                    category=row["category"],
                    date_found=row["date_found"],
                    location_found=row["location_found"],
                    status=row["status"],
                    stored_by=row["stored_by"]
                )

                self.tree.insert(item)

        finally:
            connection.close()

    def add_item(
        self,
        name,
        description,
        category,
        date_found,
        location_found,
        stored_by=None
    ):
        """Save a new found item in SQLite and the BST."""

        name = validate_required_text(name, "Item name")
        description = validate_required_text(description, "Description")
        category = validate_required_text(category, "Category")
        date_found = validate_required_text(date_found, "Date found")
        location_found = validate_required_text(
            location_found, "Location found"
        )
        validate_date(date_found, "Date found")
        if stored_by is not None:
            stored_by = str(stored_by).strip() or None

        connection = self._get_connection()

        try:
            cursor = connection.execute("""
                INSERT INTO Found_Items (
                    name,
                    description,
                    category,
                    date_found,
                    location_found,
                    status,
                    stored_by
                )
                VALUES (?, ?, ?, ?, ?, 'STORED', ?)
            """, (
                name,
                description,
                category,
                date_found,
                location_found,
                stored_by
            ))

            item_id = cursor.lastrowid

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
                item_id,
                "ITEM_ADDED",
                None,
                "STORED",
                event_date,
                "New found item registered"
            ))

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        item = Item(
            item_id,
            name,
            description,
            category,
            date_found,
            location_found,
            "STORED",
            stored_by
        )

        self.tree.insert(item)
        if self.history_service is not None:
            self.history_service.load_history()

        return item

    def search_item(self, item_id):
        """Find an item using its ID through the BST."""

        return self.tree.search(item_id)

    def search_stored_items(
        self,
        category=None,
        date_found=None,
        location=None,
        description=None,
        status="STORED"
    ):
        """Search items from the BST by category, date, location, or description."""

        category = (category or "").strip().lower()
        date_found = (date_found or "").strip().lower()
        location = (location or "").strip().lower()
        description = (description or "").strip().lower()

        results = []
        for item in self.tree.inorder_traversal():
            if status is not None and item.status != status:
                continue
            if category and category not in item.category.lower():
                continue
            if date_found and date_found not in item.date_found.lower():
                continue
            if location and location not in item.location_found.lower():
                continue
            if description and (
                description not in item.description.lower()
                and description not in item.name.lower()
            ):
                continue
            results.append(item)

        return results

    def search_by_keyword(self, keyword, status=None):
        """Search items by ID or keyword across name, category, date, location, and description."""

        keyword = (keyword or "").strip().lower()
        if not keyword:
            items = self.tree.inorder_traversal()
            if status is None:
                return items
            return [item for item in items if item.status == status]

        if keyword.isdigit():
            item = self.search_item(int(keyword))
            if item is not None and (status is None or item.status == status):
                return [item]
            return []

        results = []
        for item in self.tree.inorder_traversal():
            if status is not None and item.status != status:
                continue
            searchable = (
                f"{item.name} {item.description} {item.category} "
                f"{item.date_found} {item.location_found}"
            ).lower()
            if keyword in searchable:
                results.append(item)

        return results

    def get_all_items(self):
        """Return all items sorted by their IDs."""

        return self.tree.inorder_traversal()

    def update_status(self, item_id, new_status, details=None):
        """Update an item's status with transition and pending-claim validation."""

        if new_status not in self.VALID_STATUSES:
            raise ValueError("Invalid item status.")

        item = self.search_item(item_id)

        if item is None:
            return False

        if new_status not in self.ALLOWED_TRANSITIONS[item.status]:
            raise ValueError(
                f"Cannot change status from "
                f"{item.status} to {new_status} "
                f"through this service. "
                f"Claims must be verified before an item is marked RETURNED."
            )

        old_status = item.status

        event_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        connection = self._get_connection()

        try:
            if new_status == "DISPOSED":
                pending_claim = connection.execute("""
                    SELECT claim_id FROM Claims
                    WHERE item_id = ? AND status = 'PENDING'
                """, (item_id,)).fetchone()
                if pending_claim is not None:
                    raise ValueError(
                        "Cannot dispose an item with a pending claim. "
                        "Process (reject) the pending claim first."
                    )

            connection.execute("""
                UPDATE Found_Items
                SET status = ?
                WHERE item_id = ?
            """, (new_status, item_id))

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
                item_id,
                "STATUS_UPDATED",
                old_status,
                new_status,
                event_date,
                details
            ))

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        item.status = new_status
        if self.history_service is not None:
            self.history_service.load_history()

        return True
