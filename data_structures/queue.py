
class QueueNode:
    """A node in the Queue."""

    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    """Custom FIFO Queue implementation."""

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, data):
        """Add an element to the rear of the queue."""
        new_node = QueueNode(data)

        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node

        self.size += 1

    def dequeue(self):
        """Remove and return the front element."""
        if self.is_empty():
            return None

        removed_data = self.front.data
        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self.size -= 1
        return removed_data

    def peek(self):
        """Return the front element without removing it."""
        if self.is_empty():
            return None

        return self.front.data

    def is_empty(self):
        return self.front is None

    def get_size(self):
        return self.size

    def display(self):
        """Return all queue elements in FIFO order."""
        result = []
        current = self.front

        while current is not None:
            result.append(current.data)
            current = current.next

        return result
