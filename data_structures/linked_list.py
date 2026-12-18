
class LinkedListNode:
    """A single node in the Linked List."""

    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Custom Singly Linked List for item history."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, data):
        """Add a new event at the end of the list."""
        new_node = LinkedListNode(data)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1

    def search(self, target):
        """Search for an event in the list."""
        current = self.head

        while current is not None:
            if current.data == target:
                return current.data

            current = current.next

        return None

    def get_all(self):
        """Return all events in insertion order."""
        result = []
        current = self.head

        while current is not None:
            result.append(current.data)
            current = current.next

        return result

    def get_size(self):
        return self.size

    def is_empty(self):
        return self.head is None

    def clear(self):
        """Remove all nodes from the list."""
        self.head = None
        self.tail = None
        self.size = 0
