
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data_structures.bst import BinarySearchTree


class TestItem:
    def __init__(self, item_id):
        self.item_id = item_id


def run_tests():
    tree = BinarySearchTree()

    # Test 1: Empty tree
    assert tree.is_empty() is True

    # Test 2: Insert items
    assert tree.insert(TestItem(100)) is True
    assert tree.insert(TestItem(50)) is True
    assert tree.insert(TestItem(150)) is True

    # Test 3: Duplicate ID
    assert tree.insert(TestItem(100)) is False

    # Test 4: Search existing item
    result = tree.search(50)
    assert result is not None
    assert result.item_id == 50

    # Test 5: Search missing item
    assert tree.search(999) is None

    # Test 6: Inorder traversal
    ids = [item.item_id for item in tree.inorder_traversal()]
    assert ids == [50, 100, 150]

    # Test 7: Delete item
    assert tree.delete(50) is True
    assert tree.search(50) is None

    # Test 8: Delete missing item
    assert tree.delete(999) is False

    print("All BST tests passed successfully!")


if __name__ == "__main__":
    run_tests()
