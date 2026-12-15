# Data Structures: Trees, Heaps, Hashing, and Graphs

## 1. Trees and Binary Search Trees (BST)
A **tree** is a connected, acyclic hierarchical graph with a root node.
- **Binary Tree**: Each node has at most two children (`left`, `right`).
- **Tree Traversals**:
  - **Preorder** (`Root -> Left -> Right`): Useful for copying/serializing trees.
  - **Inorder** (`Left -> Root -> Right`): Yields sorted order in a BST.
  - **Postorder** (`Left -> Right -> Root`): Useful for deleting trees or evaluating expression trees.
  - **Level-order (BFS)**: Uses a queue to visit nodes level by level.

### Binary Search Tree (BST)
For every node: all keys in the left subtree are smaller, and all keys in the right subtree are larger.
- **Average Search/Insert/Delete**: $O(\log n)$
- **Worst-case (skewed tree)**: $O(n)$

### Self-Balancing Trees
- **AVL Tree**: Strictly height-balanced; balance factor (`height(left) - height(right)`) $\in \{-1, 0, 1\}$, maintained via LL, RR, LR, RL rotations.
- **Red-Black Tree**: Loosely balanced via node coloring rules; guarantees $O(\log n)$ height with fewer rotations on insert/delete (used in C++ `std::map`, Java `TreeMap`, Linux CFS scheduler).
- **B-Tree / B+ Tree**: Multi-way balanced search trees optimized for disk/SSD block I/O in databases and file systems.

---

## 2. Heaps and Priority Queues
A **Binary Heap** is a complete binary tree stored compactly in an array:
- Parent of `i`: `(i - 1) // 2`
- Left child of `i`: `2*i + 1`; Right child: `2*i + 2`
- **Min-Heap**: Parent $\le$ children (minimum at root).
- **Max-Heap**: Parent $\ge$ children (maximum at root).
- **Complexities**: `peek` $O(1)$, `insert` $O(\log n)$, `extract_min/max` $O(\log n)$, `build_heap` (Floyd's algorithm) $O(n)$.
- **Heap Sort**: $O(n \log n)$ time, $O(1)$ auxiliary space.

---

## 3. Hashing and Hash Tables
A **hash table** maps keys to array indices using a **hash function** `h(key) % table_size`.
- **Average Time**: $O(1)$ for insert, search, delete.
- **Worst-case Time**: $O(n)$ if all keys collide.
- **Load Factor ($\alpha$)**: `num_elements / table_size`; when $\alpha$ exceeds a threshold, the table **rehashes** (resizes).

### Collision Resolution Strategies
1. **Separate Chaining**: Each bucket stores a linked list (or balanced tree) of colliding entries.
2. **Open Addressing**: All elements are stored in the array itself via probing:
   - **Linear Probing**: `(h(k) + i) % m` (suffers from primary clustering).
   - **Quadratic Probing**: `(h(k) + c1*i + c2*i^2) % m`.
   - **Double Hashing**: `(h1(k) + i * h2(k)) % m`.

---

## 4. Graphs
A graph $G = (V, E)$ consists of vertices $V$ and edges $E$ (directed/undirected, weighted/unweighted).

### Representations
- **Adjacency Matrix**: $V \times V$ matrix; $O(1)$ edge check, $O(V^2)$ space (best for dense graphs).
- **Adjacency List**: Array/map of neighbor lists; $O(V + E)$ space (best for sparse graphs).

### Core Graph Algorithms
| Algorithm | Purpose | Time Complexity |
| :--- | :--- | :--- |
| **BFS** (Queue) | Shortest path in unweighted graph, level traversal | $O(V + E)$ |
| **DFS** (Stack/Recursion) | Cycle detection, connected components, topological sort | $O(V + E)$ |
| **Dijkstra's** | Single-source shortest path (non-negative weights) | $O((V + E) \log V)$ |
| **Bellman-Ford** | Single-source shortest path (handles negative weights) | $O(VE)$ |
| **Kruskal's / Prim's** | Minimum Spanning Tree (MST) | $O(E \log E)$ / $O((V+E)\log V)$ |
| **Topological Sort** | Linear ordering of a DAG (Kahn's BFS or DFS) | $O(V + E)$ |

---

## 5. Study Questions
1. **Why is a B+ Tree preferred over a standard BST for database indexing?**
   B+ Trees have a high branching factor, reducing tree height and disk I/O operations, and link leaf nodes sequentially for fast range queries.
2. **When does Dijkstra's algorithm fail?**
   When the graph contains **negative-weight edges**, because greedy relaxation assumes path distances only grow as edges are added.
