
class MissingReport:
    """Represents a student's missing item report."""

    def __init__(
        self,
        report_id,
        student_name,
        item_name,
        description,
        category,
        date_lost,
        location_lost,
        report_date
    ):
        self.report_id = report_id
        self.student_name = student_name
        self.item_name = item_name
        self.description = description
        self.category = category
        self.date_lost = date_lost
        self.location_lost = location_lost
        self.report_date = report_date

    def __str__(self):
        return (
            f"Report ID: {self.report_id} | "
            f"Student: {self.student_name} | "
            f"Item: {self.item_name} | "
            f"Category: {self.category}"
        )
