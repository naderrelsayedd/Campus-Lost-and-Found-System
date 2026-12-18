
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models.item import Item
from models.missing_report import MissingReport
from models.claim import Claim
from models.history_event import HistoryEvent


def run_tests():

    item = Item(
        1, "Wallet", "Black wallet",
        "Personal Items", "2026-12-17", "Library"
    )
    assert item.item_id == 1
    assert item.status == "STORED"

    report = MissingReport(
        1, "Ahmed", "Phone", "Black phone",
        "Electronics", "2026-12-16", "Cafeteria",
        "2026-12-17"
    )
    assert report.student_name == "Ahmed"

    claim = Claim(
        1, 1, "Ahmed", "Blue phone case",
        "2026-12-17"
    )
    assert claim.status == "PENDING"

    event = HistoryEvent(
        1, 1, "Item Found", None, "STORED",
        "2026-12-17"
    )
    assert event.new_status == "STORED"

    print("All Models tests passed successfully!")


if __name__ == "__main__":
    run_tests()
