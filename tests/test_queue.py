
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data_structures.queue import Queue


def run_tests():
    queue = Queue()

    # Test 1: Empty queue
    assert queue.is_empty() is True

    # Test 2: Enqueue elements
    queue.enqueue("Claim 101")
    queue.enqueue("Claim 102")
    queue.enqueue("Claim 103")

    assert queue.get_size() == 3

    # Test 3: FIFO order
    assert queue.dequeue() == "Claim 101"
    assert queue.dequeue() == "Claim 102"

    # Test 4: Peek
    assert queue.peek() == "Claim 103"

    # Test 5: Display
    assert queue.display() == ["Claim 103"]

    # Test 6: Dequeue last element
    assert queue.dequeue() == "Claim 103"
    assert queue.is_empty() is True

    # Test 7: Dequeue empty queue
    assert queue.dequeue() is None

    # Test 8: Enqueue after becoming empty
    queue.enqueue("Claim 104")
    assert queue.peek() == "Claim 104"

    print("All Queue tests passed successfully!")


if __name__ == "__main__":
    run_tests()
