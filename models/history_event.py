
class HistoryEvent:
    """Represents an event in an item's history."""

    def __init__(
        self,
        event_id,
        item_id,
        action,
        old_status,
        new_status,
        event_date,
        details=None
    ):
        self.event_id = event_id
        self.item_id = item_id
        self.action = action
        self.old_status = old_status
        self.new_status = new_status
        self.event_date = event_date
        self.details = details

    def __str__(self):
        return (
            f"Event ID: {self.event_id} | "
            f"Item ID: {self.item_id} | "
            f"Action: {self.action} | "
            f"Date: {self.event_date}"
        )
