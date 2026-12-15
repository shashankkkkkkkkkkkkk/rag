# Data Structures: Tries, Disjoint Set Union, Segment Trees, and LRU Cache

## 1. Trie (Prefix Tree)
A **Trie** is a tree-like data structure for storing strings where each node represents a character prefix.
- **Insert / Search / StartsWith**: $O(L)$ where $L$ is word length (independent of dictionary size $N$).
- **Space**: $O(\text{total characters} \times |\Sigma|)$ where $|\Sigma|$ is alphabet size (can be reduced with a hash map per node or Radix/Compressed Trie).
- **Use Cases**: Autocomplete, spell checking, IP routing tables (longest prefix match).

---

## 2. Disjoint Set Union (DSU / Union-Find)
Maintains a partition of elements into disjoint sets, supporting two near-constant operations:
- **`find(x)`**: Returns the representative (root) of `x`'s set.
- **`union(x, y)`**: Merges the sets containing `x` and `y`.

### Optimizations
1. **Path Compression**: During `find(x)`, point every visited node directly to the root.
2. **Union by Rank / Size**: Always attach the shorter/smaller tree under the taller/larger tree's root.
- **Time Complexity**: $O(\alpha(N))$ amortized per operation, where $\alpha$ is the **inverse Ackermann function** ($\le 4$ for all practical $N$).
- **Use Cases**: Kruskal's MST, cycle detection in undirected graphs, connected components, dynamic connectivity.

---

## 3. Range Query Structures: Segment Tree & Fenwick Tree (BIT)
When you need both **point/range updates** and **range queries** (sum, min, max) on an array of size $N$:

| Structure | Build | Point Update | Range Query | Space | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Prefix Sum Array | $O(N)$ | $O(N)$ | $O(1)$ | $O(N)$ | Static arrays only |
| **Fenwick Tree (BIT)** | $O(N \log N)$ | $O(\log N)$ | $O(\log N)$ | $O(N)$ | Simple bit-trick `i & -i`; best for invertible ops (sum, XOR) |
| **Segment Tree** | $O(N)$ | $O(\log N)$ | $O(\log N)$ | $O(4N)$ | Supports non-invertible ops (min, max, GCD) + **Lazy Propagation** for $O(\log N)$ range updates |

---

## 4. LRU Cache Design
An **LRU (Least Recently Used) Cache** evicts the least recently accessed item when at capacity, supporting `get(key)` and `put(key, value)` in **$O(1)$ time**:
- **Hash Map**: Maps `key -> Node` for $O(1)$ lookup.
- **Doubly Linked List**: Maintains recency order (head = most recent, tail = least recent) for $O(1)$ node removal and move-to-front.
- In Python, `collections.OrderedDict` provides `move_to_end()` and `popitem(last=False)` out of the box.

---

## 5. Probabilistic & Specialized Structures
- **Bloom Filter**: Space-efficient bit array using $k$ hash functions to test set membership. **Zero false negatives**, small tunable **false positive** rate; does not support standard deletion (Counting Bloom Filter does).
- **Skip List**: Layered probabilistic linked list achieving $O(\log N)$ expected search, insert, and delete without tree rotations (used in Redis Sorted Sets and LevelDB).

---

## 6. Study Questions
1. **What are the two optimizations that make Union-Find run in $O(\alpha(N))$ amortized time?**
   Path compression (in `find`) and union by rank or size (in `union`).
2. **Why can't a Fenwick Tree easily answer range-minimum queries (RMQ) like a Segment Tree?**
   A Fenwick Tree relies on subtracting prefix aggregates (`query(r) - query(l-1)`), which requires an invertible operation like `+` or `^`; `min` has no inverse.
