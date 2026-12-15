# Data Structures: Advanced Graph Algorithms (Floyd-Warshall, Tarjan, Bridges, Flow)

## 1. All-Pairs Shortest Paths: Floyd-Warshall
Computes shortest paths between **every pair** of vertices in a weighted graph (positive or negative edge weights, no negative cycles) in $O(V^3)$ time and $O(V^2)$ space:
```python
for k in range(V):
    for i in range(V):
        for j in range(V):
            if dist[i][k] + dist[k][j] < dist[i][j]:
                dist[i][j] = dist[i][k] + dist[k][j]
```
- **Negative Cycle Detection**: After the loops finish, if `dist[i][i] < 0` for any vertex `i`, a negative-weight cycle exists.
- **When to use**: Dense graphs or small $V$ ($\le 400$), or when you need transitive closure. For sparse graphs with non-negative weights, running Dijkstra from each vertex ($O(V(V+E)\log V)$) is faster.

---

## 2. Strongly Connected Components (SCC): Kosaraju & Tarjan
In a **directed graph**, a **Strongly Connected Component (SCC)** is a maximal subgraph where every vertex is reachable from every other vertex.
- **Condensation Graph**: Collapsing each SCC into a single super-node always yields a **DAG (Directed Acyclic Graph)**.

### Kosaraju's Algorithm ($O(V + E)$, Two DFS Passes)
1. Run DFS on $G$ and push vertices onto a stack in **post-order** (finishing time order).
2. Reverse all edges to form the transpose graph $G^T$.
3. Pop vertices from the stack and run DFS on $G^T$; each DFS tree is one SCC.

### Tarjan's Algorithm ($O(V + E)$, Single DFS Pass)
Tracks `disc[u]` (discovery time) and `low[u]` (lowest discovery time reachable via subtree + at most one back-edge to a node currently on the recursion stack). When `low[u] == disc[u]`, `u` is the root of an SCC—pop stack up to `u`.

---

## 3. Bridges and Articulation Points (Undirected Graphs)
- **Bridge**: An edge whose removal increases the number of connected components.
- **Articulation Point (Cut Vertex)**: A vertex whose removal (along with its incident edges) increases the number of connected components.
- **Tarjan's Bridge Condition**: For tree edge $(u, v)$, $(u, v)$ is a bridge if and only if **`low[v] > disc[u]`** (no back-edge from $v$'s subtree reaches $u$ or an ancestor of $u$).
- **Articulation Point Condition**:
  - Root of DFS tree with $\ge 2$ DFS children, OR
  - Non-root `u` having a child `v` with **`low[v] >= disc[u]`**.

---

## 4. Network Flow: Ford-Fulkerson & Edmonds-Karp
Given a directed flow network with source $S$, sink $T$, and edge capacities:
- **Max-Flow Min-Cut Theorem**: The maximum flow from $S$ to $T$ equals the minimum total capacity of edges whose removal disconnects $S$ from $T$.
- **Residual Graph**: Tracks remaining forward capacity (`cap - flow`) and backward capacity (`flow`) to allow canceling/rerouting flow.
- **Ford-Fulkerson**: Finds any augmenting path in the residual graph ($O(E \cdot \text{max\_flow})$).
- **Edmonds-Karp**: Uses **BFS** to always pick the shortest augmenting path, guaranteeing $O(V E^2)$ polynomial time regardless of capacities.
- **Bipartite Matching**: Reduce maximum bipartite matching to Max-Flow by adding super-source $S$ and super-sink $T$ with unit-capacity edges!

---

## 5. Eulerian Path/Circuit vs Hamiltonian Path/Cycle
- **Eulerian Path/Circuit**: Visits every **edge** exactly once.
  - Undirected graph has an Eulerian Circuit iff all non-zero-degree vertices are connected and **every vertex has even degree** (Eulerian Path iff 0 or 2 odd-degree vertices).
  - Hierholzer's algorithm finds it in $O(V + E)$ time.
- **Hamiltonian Path/Cycle**: Visits every **vertex** exactly once (**NP-Complete**; solved via backtracking or bitmask DP $O(N^2 2^N)$ for small $N \le 20$).

---

## 6. Study Questions
1. **How does Floyd-Warshall detect a negative-weight cycle?**
   If `dist[i][i] < 0` for any vertex `i` after running the $k, i, j$ relaxation loops, vertex `i` can reach itself with negative total weight.
2. **What is the difference between a bridge condition (`low[v] > disc[u]`) and an articulation point condition (`low[v] >= disc[u]`)?**
   For a bridge, `v`'s subtree cannot even reach `u` via a back-edge (`>`); for an articulation point, even if `v`'s subtree reaches `u` (`==`), removing `u` still disconnects `v`.
3. **Why is Edmonds-Karp $O(V E^2)$ while basic Ford-Fulkerson can be exponential?**
   Edmonds-Karp uses BFS to choose shortest augmenting paths, guaranteeing at most $O(VE)$ augmentations before saturating the network.
