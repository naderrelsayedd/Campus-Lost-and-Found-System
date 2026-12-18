
def merge_sort(items, key):
    """
    Sort items in ascending order using the Merge Sort algorithm.

    items: list of objects
    key: attribute name used for sorting
    """

    if len(items) <= 1:
        return items.copy()

    middle = len(items) // 2

    left_half = merge_sort(items[:middle], key)
    right_half = merge_sort(items[middle:], key)

    return merge(left_half, right_half, key)


def merge(left, right, key):
    """Merge two sorted lists into one sorted list."""

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):

        left_value = getattr(left[i], key)
        right_value = getattr(right[j], key)

        # Make string comparisons case-insensitive (e.g. "books" vs "Bags").
        if isinstance(left_value, str):
            left_value = left_value.lower()
        if isinstance(right_value, str):
            right_value = right_value.lower()

        if left_value <= right_value:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    while i < len(left):
        result.append(left[i])
        i += 1

    while j < len(right):
        result.append(right[j])
        j += 1

    return result
