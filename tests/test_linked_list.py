
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data_structures.linked_list import LinkedList


def run_tests():
    history = LinkedList()

    # Test 1: Empty list
    assert history.is_empty() is True

    # Test 2: Append events
    history.append("Item Found")
    history.append("Item Stored")
    history.append("Claim Submitted")

    assert history.get_size() == 3

    # Test 3: Insertion order
    assert history.get_all() == [
        "Item Found",
        "Item Stored",
        "Claim Submitted"
    ]

    # Test 4: Search existing event
    assert history.search("Item Stored") == "Item Stored"

    # Test 5: Search missing event
    assert history.search("Item Returned") is None

    # Test 6: Clear list
    history.clear()
    assert history.is_empty() is True
    assert history.get_size() == 0

    # Test 7: Append after clear
    history.append("New Event")
    assert history.get_all() == ["New Event"]

    print("All Linked List tests passed successfully!")


if __name__ == "__main__":
    run_tests()
