# Data Structures: Balanced Trees (AVL, Red-Black, B+ Tree) & Coding Patterns

## 1. AVL Tree Rotations (LL, RR, LR, RL)
An **AVL Tree** maintains `|height(left) - height(right)| <= 1` at every node. After an insertion or deletion, walk back up to the root and rebalance the first unbalanced node `z`:
1. **LL Case** (inserted into left child's left subtree): **Single Right Rotation** on `z`.
2. **RR Case** (inserted into right child's right subtree): **Single Left Rotation** on `z`.
3. **LR Case** (inserted into left child's right subtree): **Left Rotation** on `z.left`, then **Right Rotation** on `z`.
4. **RL Case** (inserted into right child's left subtree): **Right Rotation** on `z.right`, then **Left Rotation** on `z`.
- **AVL vs Red-Black**: AVL is more rigidly balanced (faster lookups: $1.44 \log_2 n$ max height vs $2 \log_2 n$ for Red-Black), while Red-Black requires at most 2 rotations on insert and 3 on delete (faster frequent writes).

---

## 2. B-Tree vs B+ Tree Internals
- **B-Tree**: Keys *and* data pointers (records) are stored in both internal and leaf nodes.
- **B+ Tree**:
  - **Internal nodes** store *only* routing keys and child page pointers (maximizing **fanout / branching factor**, keeping tree height tiny—typically 3–4 levels for hundreds of millions of rows).
  - **Leaf nodes** store all actual keys/data pointers and are linked in a **doubly linked list** for fast sequential range scans (`WHERE id BETWEEN 100 AND 500`).

---

## 3. Monotonic Stack & Monotonic Queue Patterns
### Monotonic Stack ($O(n)$)
Maintains elements in strictly increasing or decreasing order; each element is pushed and popped **at most once**.
- **Next Greater Element**: Pop smaller elements from a decreasing stack when a larger element arrives.
- **Largest Rectangle in Histogram**: Maintain an increasing stack of bar indices; when a shorter bar arrives, pop and compute area with the popped bar as the limiting height.

### Monotonic Deque ($O(n)$)
- **Sliding Window Maximum**: Maintain a decreasing `deque` of indices.
  1. Remove indices from the front that fall outside `[i - k + 1, i]`.
  2. Pop smaller values from the back (`nums[dq[-1]] <= nums[i]`).
  3. Append `i`; `nums[dq[0]]` is the current window maximum!

---

## 4. Two Pointers, Sliding Window, and Fast/Slow Pointers
- **Opposite-End Two Pointers**: Sorted Two-Sum, Container With Most Water, Trapping Rain Water ($O(n)$ time, $O(1)$ space).
- **Variable-Size Sliding Window**: Expand `right` until condition breaks (or is satisfied), then shrink `left` (`Longest Substring Without Repeating Characters`, `Minimum Window Substring`).
- **Fast & Slow Pointers**: Cycle detection, finding middle of linked list, Happy Number, Find Duplicate Number ($O(n)$ time, $O(1)$ space).

---

## 5. Study Questions
1. **Why do databases prefer B+ Trees over B-Trees?**
   B+ Trees store only routing keys in internal nodes (higher fanout, shallower height) and link all leaf nodes sequentially for fast range queries.
2. **Why is the Monotonic Stack $O(n)$ overall even though there is a `while` loop inside the `for` loop?**
   Each element is pushed onto the stack once and popped at most once, giving at most $2n$ total stack operations ($O(n)$ amortized).
3. **Which rotation fixes an LR (Left-Right) imbalance in an AVL tree?**
   A Left Rotation on the left child followed by a Right Rotation on the unbalanced ancestor node.
