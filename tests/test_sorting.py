
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from algorithms.sorting import merge_sort


class TestItem:
    def __init__(self, item_id, date_found):
        self.item_id = item_id
        self.date_found = date_found


def run_tests():

    # Test 1: Sort numbers using a key attribute
    class Number:
        def __init__(self, value):
            self.value = value

    numbers = [Number(8), Number(3), Number(6), Number(1)]
    result = merge_sort(numbers, "value")
    assert [n.value for n in result] == [1, 3, 6, 8]

    # Test 2: Sort items by date
    items = [
        TestItem(101, "2026-12-10"),
        TestItem(102, "2026-12-01"),
        TestItem(103, "2026-12-05")
    ]

    sorted_items = merge_sort(items, "date_found")

    dates = [item.date_found for item in sorted_items]

    assert dates == [
        "2026-12-01",
        "2026-12-05",
        "2026-12-10"
    ]

    # Test 3: Empty list
    assert merge_sort([], "date_found") == []

    # Test 4: Single item
    assert len(merge_sort([items[0]], "date_found")) == 1

    # Test 5: Already sorted
    sorted_dates = [
        TestItem(1, "2026-12-01"),
        TestItem(2, "2026-12-02")
    ]

    result = merge_sort(sorted_dates, "date_found")
    assert [item.date_found for item in result] == [
        "2026-12-01",
        "2026-12-02"
    ]

    # Test 6: Reverse order
    reverse_dates = [
        TestItem(1, "2026-12-10"),
        TestItem(2, "2026-12-05"),
        TestItem(3, "2026-12-01")
    ]

    result = merge_sort(reverse_dates, "date_found")
    assert [item.date_found for item in result] == [
        "2026-12-01",
        "2026-12-05",
        "2026-12-10"
    ]

    print("All Sorting tests passed successfully!")


if __name__ == "__main__":
    run_tests()
