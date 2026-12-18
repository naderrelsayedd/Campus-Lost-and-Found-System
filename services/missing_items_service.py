
import sqlite3
from datetime import datetime
from pathlib import Path

from models.missing_report import MissingReport
from services.found_items_service import FoundItemsService


def count_shared_words(text1, text2):
    """Count how many simple words (length > 2) appear in both texts."""
    words1 = text1.lower().split()
    words2 = text2.lower().split()
    shared = 0
    counted = []

    for word in words1:
        if len(word) > 2 and word in words2 and word not in counted:
            shared += 1
            counted.append(word)

    return shared


def sort_matches_descending(matches):
    """Sort (item, score) tuples from highest score to lowest."""
    result = matches.copy()
    for i in range(len(result)):
        best = i
        for j in range(i + 1, len(result)):
            if result[j][1] > result[best][1]:
                best = j
        result[i], result[best] = result[best], result[i]
    return result


class MissingItemsService:
    """Manage missing item reports and find possible matches."""

    def __init__(self, db_path=None, found_service=None):
        if db_path is None:
            db_path = (
                Path(__file__).resolve().parents[1]
                / "database"
                / "campus.db"
            )

        self.db_path = str(db_path)
        self.found_service = (
            found_service
            if found_service is not None
            else FoundItemsService(self.db_path)
        )

    def _get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def add_report(
        self,
        student_name,
        item_name,
        description,
        category,
        date_lost,
        location_lost
    ):
        """Add a new missing item report."""

        if not student_name or not student_name.strip():
            raise ValueError("Student name is required.")
        if not item_name or not item_name.strip():
            raise ValueError("Item name is required.")
        if not description or not description.strip():
            raise ValueError("Description is required.")
        if not category or not category.strip():
            raise ValueError("Category is required.")
        if not date_lost or not date_lost.strip():
            raise ValueError("Date lost is required.")
        if not location_lost or not location_lost.strip():
            raise ValueError("Location lost is required.")

        try:
            datetime.strptime(date_lost.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date lost must be in YYYY-MM-DD format.")

        student_name = student_name.strip()
        item_name = item_name.strip()
        description = description.strip()
        category = category.strip()
        date_lost = date_lost.strip()
        location_lost = location_lost.strip()

        report_date = datetime.now().strftime("%Y-%m-%d")

        connection = self._get_connection()

        try:
            cursor = connection.execute("""
                INSERT INTO Missing_Reports (
                    student_name,
                    item_name,
                    description,
                    category,
                    date_lost,
                    location_lost,
                    report_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                student_name,
                item_name,
                description,
                category,
                date_lost,
                location_lost,
                report_date
            ))

            report_id = cursor.lastrowid
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        return MissingReport(
            report_id=report_id,
            student_name=student_name,
            item_name=item_name,
            description=description,
            category=category,
            date_lost=date_lost,
            location_lost=location_lost,
            report_date=report_date
        )

    def get_all_reports(self):
        """Return all missing reports."""

        connection = self._get_connection()

        try:
            rows = connection.execute("""
                SELECT * FROM Missing_Reports
                ORDER BY report_id
            """).fetchall()

            reports = []

            for row in rows:
                reports.append(
                    MissingReport(
                        report_id=row["report_id"],
                        student_name=row["student_name"],
                        item_name=row["item_name"],
                        description=row["description"],
                        category=row["category"],
                        date_lost=row["date_lost"],
                        location_lost=row["location_lost"],
                        report_date=row["report_date"]
                    )
                )

            return reports

        finally:
            connection.close()

    def search_reports(self, keyword):
        """Search missing reports by name, category or description."""

        keyword = keyword.strip().lower()

        if not keyword:
            return []

        reports = self.get_all_reports()

        results = []

        for report in reports:
            searchable_text = (
                f"{report.item_name} "
                f"{report.description} "
                f"{report.category} "
                f"{report.location_lost}"
            ).lower()

            if keyword in searchable_text:
                results.append(report)

        return results

    def find_possible_matches(self, report_id):
        """Find found items that may match a missing report."""

        connection = self._get_connection()

        try:
            row = connection.execute("""
                SELECT * FROM Missing_Reports
                WHERE report_id = ?
            """, (report_id,)).fetchone()

        finally:
            connection.close()

        if row is None:
            return []

        report = MissingReport(
            report_id=row["report_id"],
            student_name=row["student_name"],
            item_name=row["item_name"],
            description=row["description"],
            category=row["category"],
            date_lost=row["date_lost"],
            location_lost=row["location_lost"],
            report_date=row["report_date"]
        )

        found_items = self.found_service.get_all_items()

        matches = []

        for item in found_items:
            if item.status != "STORED":
                continue

            score = 0

            if item.category.lower() == report.category.lower():
                score += 3

            if (
                report.item_name.lower() in item.name.lower()
                or item.name.lower() in report.item_name.lower()
            ):
                score += 3
            elif count_shared_words(report.item_name, item.name) > 0:
                score += 2

            if (
                report.location_lost.lower() in item.location_found.lower()
                or item.location_found.lower() in report.location_lost.lower()
            ):
                score += 2

            if (
                report.description.lower() in item.description.lower()
                or item.description.lower() in report.description.lower()
            ):
                score += 2
            else:
                shared_words = count_shared_words(
                    report.description, item.description
                )
                if shared_words >= 2:
                    score += 2
                elif shared_words == 1:
                    score += 1

            if score >= 3:
                matches.append((item, score))

        return sort_matches_descending(matches)
