
class Node:
    """A single node in the Binary Search Tree."""

    def __init__(self, item):
        self.item = item
        self.left = None
        self.right = None


class BinarySearchTree:
    """Binary Search Tree for storing and searching items by ID."""

    def __init__(self):
        self.root = None

    def insert(self, item):
        """Insert a new item into the BST."""
        new_node = Node(item)

        if self.root is None:
            self.root = new_node
            return True

        current = self.root

        while True:
            if item.item_id < current.item.item_id:
                if current.left is None:
                    current.left = new_node
                    return True
                current = current.left

            elif item.item_id > current.item.item_id:
                if current.right is None:
                    current.right = new_node
                    return True
                current = current.right

            else:
                return False

    def search(self, item_id):
        """Search for an item using its ID."""
        current = self.root

        while current is not None:
            if item_id == current.item.item_id:
                return current.item

            elif item_id < current.item.item_id:
                current = current.left

            else:
                current = current.right

        return None

    def inorder_traversal(self):
        """Return all items sorted by their IDs."""
        result = []

        def traverse(node):
            if node is not None:
                traverse(node.left)
                result.append(node.item)
                traverse(node.right)

        traverse(self.root)
        return result

    def is_empty(self):
        """Check whether the tree is empty."""
        return self.root is None

    def delete(self, item_id):
        """Delete an item from the BST."""
        self.root, deleted = self._delete_node(self.root, item_id)
        return deleted

    def _delete_node(self, node, item_id):
        if node is None:
            return None, False

        if item_id < node.item.item_id:
            node.left, deleted = self._delete_node(
                node.left, item_id
            )

        elif item_id > node.item.item_id:
            node.right, deleted = self._delete_node(
                node.right, item_id
            )

        else:
            deleted = True

            # Case 1: No left child
            if node.left is None:
                return node.right, deleted

            # Case 2: No right child
            if node.right is None:
                return node.left, deleted

            # Case 3: Two children
            successor = self._find_min(node.right)
            node.item = successor.item
            node.right, _ = self._delete_node(
                node.right, successor.item.item_id
            )

        return node, deleted

    def _find_min(self, node):
        """Find the node with the smallest ID."""
        current = node

        while current.left is not None:
            current = current.left

        return current
