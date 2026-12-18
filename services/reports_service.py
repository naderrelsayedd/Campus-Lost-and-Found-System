
from services.found_items_service import FoundItemsService
from algorithms.sorting import merge_sort


class ReportsService:
    """Generate reports for campus lost and found items."""

    def __init__(self, db_path=None, found_service=None):
        self.found_service = (
            found_service
            if found_service is not None
            else FoundItemsService(db_path)
        )

    def get_unresolved_items(self, sort_by="date_found", include_claimed=True):
        """
        Return unresolved items sorted by date or category using Merge Sort.

        When include_claimed is True, unresolved items are those with
        STORED or CLAIMED status (items not yet returned or disposed).
        When include_claimed is False, only unclaimed (STORED) items
        are returned.
        """
        if sort_by not in ("date_found", "category"):
            raise ValueError(
                "sort_by must be 'date_found' or 'category'"
            )

        items = self.found_service.get_all_items()
        allowed_statuses = (
            ("STORED", "CLAIMED") if include_claimed else ("STORED",)
        )

        unresolved_items = [
            item for item in items
            if item.status in allowed_statuses
        ]

        return merge_sort(unresolved_items, sort_by)

    def get_items_by_status(self, status):
        """Return all found items matching a specific status."""
        valid_statuses = (
            "STORED",
            "CLAIMED",
            "RETURNED",
            "DISPOSED"
        )

        if status not in valid_statuses:
            raise ValueError("Invalid item status")

        items = self.found_service.get_all_items()

        return [
            item for item in items
            if item.status == status
        ]

    def get_status_summary(self):
        """Return the number of items in each status."""
        items = self.found_service.get_all_items()

        summary = {
            "STORED": 0,
            "CLAIMED": 0,
            "RETURNED": 0,
            "DISPOSED": 0
        }

        for item in items:
            if item.status in summary:
                summary[item.status] += 1

        summary["TOTAL"] = len(items)
        summary["UNRESOLVED"] = (
            summary["STORED"] + summary["CLAIMED"]
        )

        return summary
