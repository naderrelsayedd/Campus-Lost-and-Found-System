
class Item:
    """Represents a found item in the university."""

    def __init__(
        self,
        item_id,
        name,
        description,
        category,
        date_found,
        location_found,
        status="STORED",
        stored_by=None
    ):
        self.item_id = item_id
        self.name = name
        self.description = description
        self.category = category
        self.date_found = date_found
        self.location_found = location_found
        self.status = status
        self.stored_by = stored_by

    def __str__(self):
        return (
            f"Item ID: {self.item_id} | "
            f"Name: {self.name} | "
            f"Category: {self.category} | "
            f"Status: {self.status}"
        )
