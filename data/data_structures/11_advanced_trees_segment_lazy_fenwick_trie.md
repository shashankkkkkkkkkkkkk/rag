# Advanced Trees & Range Query Structures: Segment Trees, Fenwick Trees, Tries, Treaps & Sparse Tables

## 1. Range Query Data Structures Comparison

| Structure | Build Time | Point Update | Range Update | Range Query | Space | Best Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Prefix Sum** | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ | $O(n)$ | Static array, invertible ops (sum, XOR) |
| **Sparse Table** | $O(n \log n)$ | N/A (static) | N/A | $O(1)$ | $O(n \log n)$ | Static RMQ / GCD (idempotent ops) |
| **Fenwick Tree (BIT)** | $O(n)$ | $O(\log n)$ | $O(\log n)$ (2 BITs) | $O(\log n)$ | $O(n)$ | Dynamic prefix/range sums, inversions |
| **Segment Tree (Lazy)** | $O(n)$ | $O(\log n)$ | $O(\log n)$ | $O(\log n)$ | $O(4n)$ | Arbitrary range updates + queries |
| **Treap (Implicit)** | $O(n)$ | $O(\log n)$ exp. | $O(\log n)$ exp. | $O(\log n)$ exp. | $O(n)$ | Dynamic array splits, merges, reversals |

---

## 2. Segment Tree with Lazy Propagation

A standard Segment Tree supports point updates in $O(\log n)$, but updating a range $[L, R]$ would touch $O(n)$ nodes. **Lazy Propagation** defers updates by storing a pending `lazy[node]` tag at internal nodes that are completely covered by $[L, R]$, pushing the tag down to children **only when needed** (during a subsequent partial overlap query or update).

### Core Invariants
1. `tree[node]` **always** holds the up-to-date aggregate for its range `[l, r]` (including any pending `lazy[node]` tag).
2. `lazy[node]` holds an unpropagated update that has **already been applied to `tree[node]`**, but **not yet applied to its children**.
3. **Push-down (`_push`)**: Before descending into `2*node` and `2*node+1`, apply `lazy[node]` to both children's `tree` and `lazy` values, then reset `lazy[node] = 0`.
4. **Tag composition**: For range-add, `lazy[child] += val`. For range-assign (`set`), a new assignment overwrites any previous pending `add` or `assign` tag.

```python
class LazySegmentTree:
    """Range Sum Query + Range Add Update in O(log n)."""
    def __init__(self, nums: list[int]) -> None:
        self.n = len(nums)
        self.tree = [0] * (4 * self.n)
        self.lazy = [0] * (4 * self.n)
        if self.n > 0:
            self._build(nums, 1, 0, self.n - 1)

    def _build(self, nums: list[int], node: int, l: int, r: int) -> None:
        if l == r:
            self.tree[node] = nums[l]
            return
        mid = (l + r) // 2
        self._build(nums, 2 * node, l, mid)
        self._build(nums, 2 * node + 1, mid + 1, r)
        self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def _push(self, node: int, l: int, r: int) -> None:
        if self.lazy[node] != 0:
            mid = (l + r) // 2
            val = self.lazy[node]
            left, right = 2 * node, 2 * node + 1
            self.tree[left] += val * (mid - l + 1)
            self.lazy[left] += val
            self.tree[right] += val * (r - mid)
            self.lazy[right] += val
            self.lazy[node] = 0

    def update_range(self, ql: int, qr: int, val: int) -> None:
        self._update(1, 0, self.n - 1, ql, qr, val)

    def _update(self, node: int, l: int, r: int, ql: int, qr: int, val: int) -> None:
        if qr < l or r < ql:
            return
        if ql <= l and r <= qr:
            self.tree[node] += val * (r - l + 1)
            self.lazy[node] += val
            return
        self._push(node, l, r)
        mid = (l + r) // 2
        self._update(2 * node, l, mid, ql, qr, val)
        self._update(2 * node + 1, mid + 1, r, ql, qr, val)
        self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def query_range(self, ql: int, qr: int) -> int:
        return self._query(1, 0, self.n - 1, ql, qr)

    def _query(self, node: int, l: int, r: int, ql: int, qr: int) -> int:
        if qr < l or r < ql:
            return 0
        if ql <= l and r <= qr:
            return self.tree[node]
        self._push(node, l, r)
        mid = (l + r) // 2
        return (self._query(2 * node, l, mid, ql, qr) +
                self._query(2 * node + 1, mid + 1, r, ql, qr))
```

### Dry-Run Walkthrough
For `nums = [1, 3, 5, 7]`:
- Root `node=1` covers `[0, 3]` with `tree[1] = 16`.
- `update_range(0, 1, +10)`: Covers `node=2` (`[0, 1]`) completely. `tree[2]` becomes `4 + 10*2 = 24`, `lazy[2] = 10`. Children `[0,0]` and `[1,1]` are **not touched**. Root updates to `24 + 12 = 36`.
- `query_range(1, 2)`: Partial overlap at `node=1` and `node=2`. `_push(2, 0, 1)` pushes `+10` to `[0,0]` and `[1,1]`, resetting `lazy[2] = 0`. Returns `13 + 5 = 18`.

---

## 3. Fenwick Tree (Binary Indexed Tree): Range Updates & 2D BIT

A **Fenwick Tree (BIT)** uses the lowest set bit `i & -i` (1-indexed) to jump across power-of-2 responsibility intervals in $O(\log n)$ time with half the memory and much smaller constant factors than a Segment Tree.

### 3.1 Range Update & Range Query (Two BITs)
To support **both** range-add `[l, r] += val` and range-sum `[l, r]` in $O(\log n)$:
Maintain a difference array $d[i]$ where $a[i] = \sum_{j=1}^i d[j]$. The prefix sum up to $x$ is:
$$\sum_{i=1}^x a[i] = \sum_{i=1}^x \sum_{j=1}^i d[j] = \sum_{j=1}^x d[j] \cdot (x - j + 1) = (x + 1)\sum_{j=1}^x d[j] - \sum_{j=1}^x j \cdot d[j].$$

Using two BITs—`B1` storing $d[j]$ and `B2` storing $j \cdot d[j]$:
- **Range Add `[l, r] += v`**:
  - `B1.add(l, v)`, `B1.add(r + 1, -v)`
  - `B2.add(l, v * l)`, `B2.add(r + 1, -v * (r + 1))`
- **Prefix Sum `[1..x]`**: `(x + 1) * B1.sum(x) - B2.sum(x)`.

```python
class RangeFenwick:
    def __init__(self, n: int) -> None:
        self.n = n
        self.b1 = [0] * (n + 2)
        self.b2 = [0] * (n + 2)

    def _add(self, bit: list[int], idx: int, val: int) -> None:
        while idx <= self.n:
            bit[idx] += val
            idx += idx & -idx

    def _sum(self, bit: list[int], idx: int) -> int:
        s = 0
        while idx > 0:
            s += bit[idx]
            idx -= idx & -idx
        return s

    def range_add(self, l: int, r: int, val: int) -> None:
        """1-indexed inclusive range [l, r]."""
        self._add(self.b1, l, val)
        self._add(self.b1, r + 1, -val)
        self._add(self.b2, l, val * l)
        self._add(self.b2, r + 1, -val * (r + 1))

    def prefix_sum(self, x: int) -> int:
        return (x + 1) * self._sum(self.b1, x) - self._sum(self.b2, x)

    def range_sum(self, l: int, r: int) -> int:
        return self.prefix_sum(r) - self.prefix_sum(l - 1)
```

### 3.2 2D Fenwick Tree ($O(\log n \cdot \log m)$)
A 2D BIT nests the BIT loop over rows and columns. Using 2D inclusion-exclusion, the sum over rectangle `(r1, c1)` to `(r2, c2)` is:
$$\text{query}(r_2, c_2) - \text{query}(r_1 - 1, c_2) - \text{query}(r_2, c_1 - 1) + \text{query}(r_1 - 1, c_1 - 1).$$

```python
class Fenwick2D:
    def __init__(self, rows: int, cols: int) -> None:
        self.rows, self.cols = rows, cols
        self.bit = [[0] * (cols + 1) for _ in range(rows + 1)]

    def add(self, r: int, c: int, val: int) -> None:
        i = r
        while i <= self.rows:
            j = c
            while j <= self.cols:
                self.bit[i][j] += val
                j += j & -j
            i += i & -i

    def prefix_sum(self, r: int, c: int) -> int:
        s, i = 0, r
        while i > 0:
            j = c
            while j > 0:
                s += self.bit[i][j]
                j -= j & -j
            i -= i & -i
        return s
```

---

## 4. Compressed Trie & Bitwise XOR Trie

### 4.1 Compressed Trie (Radix Tree / Patricia Trie)
In a standard Trie, chains of single-child nodes waste memory and pointer hops. A **Compressed Trie (Radix Tree)** merges any node with only one child into its parent, labeling edges with **substrings** instead of single characters.
- **Space**: $O(N)$ nodes total for $N$ stored strings (at most $2N$ nodes), regardless of string length!
- **Applications**: IP routing tables (Longest Prefix Match), HTTP routers, memory-efficient autocomplete.

### 4.2 Bitwise XOR Trie ($O(32 \cdot n)$)
To maximize `x ^ y` over a set of integers, insert every number's 31-bit (or 32-bit) binary representation **from MSB (bit 30) to LSB (bit 0)** into a binary trie.
- **Greedy Query for `x`**: At bit `b`, check if the **opposite bit** `(bit ^ 1)` exists. If so, follow it (contributing $2^b$ to the XOR); otherwise, follow `bit`.

```python
class XORTrie:
    def __init__(self, max_bits: int = 30) -> None:
        self.root: dict = {}
        self.max_bits = max_bits

    def insert(self, num: int) -> None:
        node = self.root
        for b in range(self.max_bits, -1, -1):
            bit = (num >> b) & 1
            if bit not in node:
                node[bit] = {}
            node = node[bit]

    def max_xor(self, num: int) -> int:
        node = self.root
        ans = 0
        for b in range(self.max_bits, -1, -1):
            bit = (num >> b) & 1
            want = bit ^ 1
            if want in node:
                ans |= (1 << b)
                node = node[want]
            else:
                node = node[bit]
        return ans
```

---

## 5. Treap & Sparse Table ($O(1)$ RMQ)

### 5.1 Treap (Tree + Heap)
A **Treap** is a randomized BST where each node stores `(key, priority)`:
- **BST property** on `key`: `left.key < node.key < right.key`.
- **Max-Heap property** on random `priority`: `node.priority > child.priority`.
Because random priorities produce a random-order BST, expected height is $O(\log n)$.

The two fundamental operations are **`split(root, key)`** (splits into `< key` and `>= key`) and **`merge(left, right)`** (assumes all keys in `left` $<$ all keys in `right`):

```python
import random

class TreapNode:
    def __init__(self, key: int) -> None:
        self.key = key
        self.prio = random.random()
        self.left: TreapNode | None = None
        self.right: TreapNode | None = None

def split(root: TreapNode | None, key: int):
    if not root:
        return None, None
    if root.key < key:
        l, r = split(root.right, key)
        root.right = l
        return root, r
    else:
        l, r = split(root.left, key)
        root.left = r
        return l, root

def merge(left: TreapNode | None, right: TreapNode | None) -> TreapNode | None:
    if not left or not right:
        return left or right
    if left.prio > right.prio:
        left.right = merge(left.right, right)
        return left
    else:
        right.left = merge(left, right.left)
        return right
```

> [!TIP]
> **Implicit Treap**: Replace `key` with subtree `size`! Splitting by position `k` lets you cut, paste, and reverse arbitrary array subsegments in $O(\log n)$ expected time.

### 5.2 Sparse Table ($O(1)$ Static RMQ)
For **static** arrays and **idempotent** operations (`op(x, x) == x`, such as `min`, `max`, `gcd`, bitwise `AND`/`OR`), a **Sparse Table** precomputes `st[k][i] = op(A[i .. i + 2^k - 1])` in $O(n \log n)$ time:
$$\text{st}[k][i] = \text{op}\!\left(\text{st}[k-1][i], \; \text{st}[k-1][i + 2^{k-1}]\right).$$
To answer `[L, R]` in **$O(1)$**, let $k = \lfloor \log_2(R - L + 1) \rfloor$. Two overlapping intervals of length $2^k$ cover `[L, R]` completely:
$$\text{query}(L, R) = \text{op}\!\left(\text{st}[k][L], \; \text{st}[k][R - 2^k + 1]\right).$$

```python
class SparseTable:
    def __init__(self, nums: list[int]) -> None:
        n = len(nums)
        self.log = [0] * (n + 1)
        for i in range(2, n + 1):
            self.log[i] = self.log[i // 2] + 1
        k_max = self.log[n] + 1
        self.st = [nums[:]] + [[0] * n for _ in range(k_max - 1)]
        for k in range(1, k_max):
            span = 1 << (k - 1)
            for i in range(n - (1 << k) + 1):
                self.st[k][i] = min(self.st[k - 1][i], self.st[k - 1][i + span])

    def query_min(self, l: int, r: int) -> int:
        k = self.log[r - l + 1]
        return min(self.st[k][l], self.st[k][r - (1 << k) + 1])
```

---

## 6. Study Questions

1. **Why can a Sparse Table answer Range Minimum Queries in $O(1)$, but NOT Range Sum Queries in $O(1)$ with the same overlap formula?**
   `min` is **idempotent** ($\min(x, x) = x$), so overlapping the two blocks `[L, L + 2^k - 1]` and `[R - 2^k + 1, R]` does not double-count elements. Addition is not idempotent, so overlapping elements would be counted twice (sum queries require $O(\log n)$ decomposition or a Disjoint Sparse Table).

2. **In a Lazy Segment Tree, what happens if you forget to call `_push(node, l, r)` before recursing into children?**
   Child nodes will hold stale values that do not reflect pending updates stored in `lazy[node]`, leading to incorrect partial-range queries and corrupted parent aggregates on the way back up.

3. **How do two Fenwick Trees achieve $O(\log n)$ range updates and range sum queries?**
   By expressing $\sum_{i=1}^x a[i]$ in terms of the difference array $d[j]$ as $(x+1)\sum_{j=1}^x d[j] - \sum_{j=1}^x j \cdot d[j]$. One BIT maintains $d[j]$ and the second maintains $j \cdot d[j]$.

4. **Why does a Bitwise XOR Trie insert bits from MSB to LSB rather than LSB to MSB?**
   A `1` at bit $b$ contributes $2^b$, which is strictly greater than the sum of all lower bits $\sum_{i=0}^{b-1} 2^i = 2^b - 1$. Greedy maximization must therefore prioritize matching the opposite bit at the highest possible bit position first.

5. **How does a Treap maintain balance without explicit rotations like AVL or Red-Black trees?**
   Every node is assigned a random priority. Enforcing the heap property on random priorities yields the exact same tree structure as inserting keys in a random permutation, giving $O(\log n)$ expected height.
