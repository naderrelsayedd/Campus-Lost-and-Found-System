# Campus Lost and Found System

**Alamein International University — Faculty of Computer Science & Engineering**  
**Course:** Data Structures (`CSE111`)  
**Project Option:** 2. Campus Lost and Found System

**Team Members:**

| # | Name | Student ID |
| --- | --- | --- |
| 1 | Nader Elsayed Elsadat | 24102666 |
| 2 | Mohammed Ashraf Ali | 25102362 |
| 3 | Ahmed Wael Abdelmuttalib | 24102110 |
| 4 | Abdalla Tarek Morsy Ebrahim | 24102104 |
| 5 | Mazen Essam Mohammed | 24100606 |

---

## 1. Overview

This system records items found around campus, collects missing-item reports from students, supports searching and staff-reviewed matching, processes ownership claims in **FIFO** order, tracks every claim and status event in a **custom Linked List**, and generates unresolved-item reports sorted with a **custom Merge Sort**.

It includes both required core functionality (in-memory custom data structures and algorithms) and both optional bonus features:
- **Console UI** (default)
- **Graphical User Interface (Tkinter)** (`+3` bonus marks)
- **Persistent SQLite Database** (`+2` bonus marks)

No built-in data-structure or sorting implementations are used for the required operations: BST lookup, FIFO claim queue, Linked List history, and Merge Sort are all implemented from scratch.

---

## 2. How to Run

Requires Python 3 (standard library only: `sqlite3`, `tkinter`, `datetime`, `pathlib`, `unittest`).

```bash
# Run Console Application
python main.py

# Run Tkinter GUI Application
python main.py --gui
# (or directly: python interfaces/gui/app.py)

# Run unittest suite (including end-to-end tests in tests/test_system.py)
python -m unittest discover -s tests -v

# Run standalone data-structure & model tests
python tests/test_bst.py
python tests/test_linked_list.py
python tests/test_queue.py
python tests/test_sorting.py
python tests/test_models.py
```

---

## 3. Requirements Mapping (CSE111 Specification — Page 2)

| Requirement | Implementation |
| --- | --- |
| **Item reports** (ID, description, category, date/location found, status: stored/claimed/returned/disposed) | `FoundItemsService` + `Item` model + `Found_Items` SQLite table |
| **Missing-item reports** (approximate date, location, identifying details) | `MissingItemsService` + `MissingReport` model + `Missing_Reports` SQLite table |
| **Search and matching** (search stored items by category, date, location, or description; staff reviews possible matches) | `FoundItemsService.search_stored_items(...)` (via BST traversal), `FoundItemsService.search_by_keyword(...)`, `MissingItemsService.find_possible_matches(...)` (simple shared-word matching + descending Selection Sort) |
| **Claim verification** (record claimant & verifier; mark returned only after verification) | `ClaimsService.process_next_claim(...)` approves (`STORED -> CLAIMED`) or rejects (`STORED` unchanged); `FoundItemsService.update_status(...)` blocks `STORED -> RETURNED` and allows `CLAIMED -> RETURNED` only after verification |
| **Pending claims queue** (FIFO queue; oldest claim processed first) | Custom singly linked `Queue` in `data_structures/queue.py` used by `ClaimsService.pending_queue` |
| **Unresolved-item report** (sorted by date found or category) | `ReportsService.get_unresolved_items(sort_by, include_claimed)` using custom `merge_sort` (`include_claimed=False` for unclaimed `STORED` items, `True` for `STORED` + `CLAIMED`) |
| **BST** for item lookup by ID | Custom `BinarySearchTree` in `data_structures/bst.py` shared across all services via a single `FoundItemsService` instance |
| **Queue** for pending claims | Custom `Queue` in `data_structures/queue.py` |
| **Linked List** for claim & status history | Custom `LinkedList` in `data_structures/linked_list.py` used by `HistoryService.events` and `get_item_history_list(item_id)` |
| **Sorting** for items by date found / category | Custom `merge_sort` in `algorithms/sorting.py` (used by `ReportsService`); simple descending selection sort in `MissingItemsService` for match scores |

---

## 4. Design Package

### 4.1 Module Architecture

```mermaid
flowchart TD
    UI1["Console UI (interfaces/console.py)"]
    UI2["Tkinter GUI (interfaces/gui/app.py)"]
    Main["main.py (--gui optional)"]

    Main --> UI1
    Main --> UI2

    UI1 --> FIS["FoundItemsService"]
    UI1 --> MIS["MissingItemsService"]
    UI1 --> CS["ClaimsService"]
    UI1 --> HS["HistoryService"]
    UI1 --> RS["ReportsService"]

    UI2 --> FIS
    UI2 --> MIS
    UI2 --> CS
    UI2 --> HS
    UI2 --> RS

    MIS --> FIS
    CS --> FIS
    RS --> FIS
    FIS --> HS
    CS --> HS

    FIS --> BST["BinarySearchTree (bst.py)"]
    CS --> Q["FIFO Queue (queue.py)"]
    HS --> LL["LinkedList (linked_list.py)"]
    RS --> MS["merge_sort (sorting.py)"]

    FIS --> DB["SQLite (database/campus.db)"]
    MIS --> DB
    CS --> DB
    HS --> DB
```

### 4.2 Data Structure Choices & Complexity

| Data Structure / Algorithm | File | Used For | Key Operations & Complexity |
| --- | --- | --- | --- |
| `BinarySearchTree` | `data_structures/bst.py` | Storing & looking up found items by `item_id` | `insert`, `search`, `delete`: `O(log n)` avg, `O(n)` worst (unbalanced); `inorder_traversal`: `O(n)` |
| `Queue` (FIFO) | `data_structures/queue.py` | Pending claims awaiting staff review | `enqueue`: `O(1)`, `dequeue`: `O(1)`, `peek`: `O(1)`, `display`: `O(n)` |
| `LinkedList` (Singly) | `data_structures/linked_list.py` | Chronological claim & status history | `append`: `O(1)` (tail pointer), `search`: `O(n)`, `get_all`: `O(n)`, `clear`: `O(1)` |
| `merge_sort` | `algorithms/sorting.py` | Sorting unresolved items by `date_found` or `category` | Time: `O(n log n)` worst/avg/best; Space: `O(n)`; case-insensitive string comparison; stable |

### 4.3 Design Assumptions
1. **Two-step return workflow:** When staff verify and approve a claim, the item moves from `STORED` to `CLAIMED` (and the claim is marked `APPROVED`). When the student physically picks up the item, staff mark it `RETURNED`. A `STORED` item can never jump directly to `RETURNED`.
2. **One pending claim per item:** Prevents conflicting concurrent claims for the same item; if rejected, the item remains `STORED` and can be claimed again.
3. **No disposal while claim is pending:** Disposing a `STORED` item with a `PENDING` claim is blocked so queued claims cannot become orphaned.
4. **Shared in-memory services:** `Console` and `GUI` inject a single shared `FoundItemsService` and `HistoryService` into all other services so BST and Linked List state stays consistent during a session.
5. **Dates use `YYYY-MM-DD`:** Enforced by service validation so lexicographical string comparison matches chronological order.
6. **Manual staff match review:** `find_possible_matches` provides scored suggestions (category `+3`, name `+3`/`+2`, location `+2`/`+1`, description `+2` via substring or token overlap) for staff review, with no AI required.
7. **Unresolved report scope:** Both strictly unclaimed (`STORED`) items and all unresolved (`STORED` + `CLAIMED`) items are supported via `include_claimed`.

---

## 5. Test Evidence

All **45 `unittest` tests** (including 4 end-to-end tests in [tests/test_system.py](tests/test_system.py)) and all **5 standalone scripts** pass.

| # | Test Case | Expected Result | Actual Result | Status |
| --- | --- | --- | --- | --- |
| 1 | PDF Blue Backpack workflow (`test_pdf_blue_backpack_workflow`) | Item found via multi-field search & match score `>= 7`; direct `STORED -> RETURNED` rejected; claim approved (`CLAIMED`), then `RETURNED`; `LinkedList` history equals `["ITEM_ADDED", "CLAIM_APPROVED", "STATUS_UPDATED"]` | Exact match | PASS |
| 2 | Shared BST sync + FIFO rejection (`test_shared_bst_sync_and_fifo_queue_with_rejection`) | Newly added items visible to claims/reports; disposing item with pending claim blocked; rejecting 1st claim keeps item `STORED` and allows disposal; approving 2nd claim sets it `CLAIMED` | Exact match | PASS |
| 3 | Case-insensitive Merge Sort report (`test_case_insensitive_sorting_and_unclaimed_report`) | Unclaimed items sort by `date_found` (`2026-12-08`, `2026-12-11`, `2026-12-14`) and `category` (`Accessories`, `books`, `Personal`) | Exact match | PASS |
| 4 | Service-layer input validation (`test_input_validation`) | Empty required fields and malformed dates (`12-10-2026`, `invalid-date`) raise `ValueError` | Raises `ValueError` | PASS |
| 5 | BST insert/search/duplicate/delete (`tests/test_bst.py`) | Duplicate ID returns `False`; inorder traversal returns `[50, 100, 150]`; deleted ID returns `None` on search | Exact match | PASS |
| 6 | FIFO Queue order & empty handling (`tests/test_queue.py`) | Dequeues `Claim 101`, `102`, `103` in insertion order; empty dequeue returns `None`; enqueue after empty works | Exact match | PASS |
| 7 | Linked List append/search/clear (`tests/test_linked_list.py`) | Preserves insertion order; `search` finds existing event and returns `None` for missing; `clear` resets size to `0` | Exact match | PASS |

---

## 6. Representative Data Structure & Algorithm Traces

### 6.1 BST Insert & Search (`data_structures/bst.py`)
Input IDs: `100, 50, 150`, then `search(50)`:
1. `insert(100)` → tree empty → `root = 100`.
2. `insert(50)` → `50 < 100` → `100.left = 50`.
3. `insert(150)` → `150 > 100` → `100.right = 150`.
4. `inorder_traversal()` → visits `left (50)`, `root (100)`, `right (150)` → `[50, 100, 150]`.
5. `search(50)` → `50 < 100` (go left) → `50 == 50` (found, 2 comparisons).

### 6.2 FIFO Claims Queue (`data_structures/queue.py`)
1. `enqueue(Claim 101)` → `front = 101, rear = 101, size = 1`.
2. `enqueue(Claim 102)` → `101.next = 102, rear = 102, size = 2`.
3. `peek()` → returns `Claim 101` (`size` stays `2`).
4. `dequeue()` → removes `101`, `front = 102, size = 1` (oldest claim processed first).
5. `dequeue()` → removes `102`, `front = None, rear = None, size = 0`.

### 6.3 History Linked List (`data_structures/linked_list.py`)
For Item `#1` (Blue Backpack):
1. `append(ITEM_ADDED, None -> STORED)` → `head = E1, tail = E1, size = 1`.
2. `append(CLAIM_APPROVED, STORED -> CLAIMED)` → `E1.next = E2, tail = E2, size = 2`.
3. `append(STATUS_UPDATED, CLAIMED -> RETURNED)` → `E2.next = E3, tail = E3, size = 3`.
4. `get_all()` → traverses `head -> E1 -> E2 -> E3 -> None` → chronological audit log.

### 6.4 Merge Sort by `date_found` (`algorithms/sorting.py`)
Input: `["2026-12-10", "2026-12-01", "2026-12-05"]`
1. Split at `mid = 1` → left `["2026-12-10"]`, right `["2026-12-01", "2026-12-05"]`.
2. Split right at `mid = 1` → `["2026-12-01"]` and `["2026-12-05"]`.
3. Merge right → `"2026-12-01" <= "2026-12-05"` → `["2026-12-01", "2026-12-05"]`.
4. Merge left & right → compare `"2026-12-10"` vs `"2026-12-01"` (take `12-01`), vs `"2026-12-05"` (take `12-05`), append remainder `12-10`.
5. Result: `["2026-12-01", "2026-12-05", "2026-12-10"]`.

---

## 7. Limitations

- The BST is **unbalanced**. Because SQLite generates ascending `AUTOINCREMENT` IDs (`1, 2, 3, ...`), loading all rows from SQLite in order produces a right-skewed tree with `O(n)` worst-case lookup and a recursion risk around ~1,000 items during `inorder_traversal`. A self-balancing tree (AVL/Red-Black) or iterative traversal would resolve this.
- Matching uses lightweight substring and word-overlap scoring rather than fuzzy/semantic search.
- `campus.db` is single-user local storage without user authentication or role-based permissions.
- `all.zip` in the project root is an archive snapshot and is not needed at runtime.

---

## 8. References

- Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. *Introduction to Algorithms* (BST, Queue, Linked List, Merge Sort).
- Python Software Foundation. *Python 3 Standard Library Documentation* (`sqlite3`, `tkinter`, `unittest`, `datetime`).
- Alamein International University — CSE111 Data Structures Project Descriptions (Campus Lost and Found System).
