
class Claim:
    """Represents an item ownership claim."""

    def __init__(
        self,
        claim_id,
        item_id,
        student_name,
        identifying_details,
        claim_date,
        status="PENDING",
        verified_by=None
    ):
        self.claim_id = claim_id
        self.item_id = item_id
        self.student_name = student_name
        self.identifying_details = identifying_details
        self.claim_date = claim_date
        self.status = status
        self.verified_by = verified_by

    def __str__(self):
        return (
            f"Claim ID: {self.claim_id} | "
            f"Item ID: {self.item_id} | "
            f"Student: {self.student_name} | "
            f"Status: {self.status}"
        )
