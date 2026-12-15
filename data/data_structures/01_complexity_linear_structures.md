# Data Structures: Complexity Analysis, Arrays, Linked Lists, Stacks, and Queues

## 1. Asymptotic Complexity Analysis
Algorithm efficiency is measured using **Big-O** (upper bound / worst case), **Big-Omega ($\Omega$)** (lower bound), and **Big-Theta ($\Theta$)** (tight bound).

| Complexity | Name | Example |
| :--- | :--- | :--- |
| $O(1)$ | Constant | Array index lookup, hash table average lookup |
| $O(\log n)$ | Logarithmic | Binary search on sorted array, balanced BST search |
| $O(n)$ | Linear | Linear search, single array traversal |
| $O(n \log n)$ | Linearithmic | Merge sort, heap sort, average quicksort |
| $O(n^2)$ | Quadratic | Bubble sort, insertion sort, nested loops |
| $O(2^n)$ | Exponential | Naive recursive Fibonacci, subset generation |

---

## 2. Arrays and Dynamic Arrays
An **array** stores elements in **contiguous memory locations**, enabling $O(1)$ random access via index arithmetic (`base_addr + i * element_size`).
- **Static Array**: Fixed size at allocation.
- **Dynamic Array** (e.g., Python `list`, C++ `std::vector`): Automatically resizes (typically doubling capacity) when full.
  - Access: $O(1)$
  - Append: $O(1)$ **amortized** ($O(n)$ on resize)
  - Insert/Delete at arbitrary index: $O(n)$ due to shifting elements.

---

## 3. Linked Lists
A **linked list** consists of nodes where each node stores data and pointer(s) to adjacent node(s). Memory is non-contiguous.

### Variants
1. **Singly Linked List**: Each node has `data` and `next`.
2. **Doubly Linked List**: Each node has `prev`, `data`, and `next` (allows $O(1)$ deletion given a node reference and bidirectional traversal).
3. **Circular Linked List**: The last node's `next` points back to the head.

### Operations Complexity (Singly Linked List)
- Insert/Delete at head: $O(1)$
- Insert/Delete at tail: $O(1)$ with tail pointer, $O(n)$ without
- Search / Access by index: $O(n)$

### Classic Algorithms
- **Floyd's Cycle Detection (Tortoise and Hare)**: Two pointers moving at speeds 1 and 2 detect cycles in $O(n)$ time and $O(1)$ space.
- **Reversing a Linked List**: Iterative three-pointer (`prev`, `curr`, `next`) reversal in $O(n)$ time and $O(1)$ space.

---

## 4. Stacks (LIFO)
A **stack** follows **Last-In, First-Out (LIFO)**.
- **Core Operations**: `push(x)` $O(1)$, `pop()` $O(1)$, `peek()/top()` $O(1)$, `isEmpty()` $O(1)$.
- **Implementations**: Array-based or Linked-list-based.
- **Applications**:
  - Function call stack (activation records)
  - Expression evaluation (Infix to Postfix conversion, postfix evaluation)
  - Balanced parentheses checking
  - Undo/Redo mechanisms and DFS traversal.

---

## 5. Queues (FIFO) and Deques
A **queue** follows **First-In, First-Out (FIFO)**.
- **Core Operations**: `enqueue(x)` $O(1)$, `dequeue()` $O(1)$, `front()` $O(1)$.
- **Circular Queue**: Reuses freed array slots via modulo arithmetic `(rear + 1) % capacity`.
- **Deque (Double-Ended Queue)**: Allows insertion and deletion at both front and rear in $O(1)$ (used in sliding window maximum).
- **Priority Queue**: Serves elements by priority rather than arrival order (typically implemented with a **Binary Heap**).

---

## 6. Study Questions
1. **Compare arrays and linked lists.**
   Arrays offer $O(1)$ random access and better cache locality, while linked lists offer $O(1)$ insertion/deletion at known positions without resizing/shifting, at the cost of extra pointer memory and $O(n)$ indexing.
2. **Why is appending to a dynamic array $O(1)$ amortized?**
   Although resizing takes $O(n)$ time, doubling capacity means resizes happen infrequently (at powers of 2), so the total work over $n$ appends is $O(n)$, averaging $O(1)$ per append.
