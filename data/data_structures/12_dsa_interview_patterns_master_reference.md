# DSA Interview Patterns: Master Cheat-Sheet & 21 Worked Problems

## 1. Pattern Recognition Cheat-Sheet

| Pattern | Trigger Cues in Problem Statement | Time | Space |
| :--- | :--- | :--- | :--- |
| **Kahn's Topological Sort** | Dependencies, prerequisites, cycle detection in DAG, lexicographical order | $O(V + E)$ | $O(V + E)$ |
| **Shortest Path in DAG** | Weighted DAG, no cycles, negative weights allowed without Bellman-Ford | $O(V + E)$ | $O(V + E)$ |
| **0-1 BFS** | Grid/graph where edge weights are only `0` or `1` | $O(V + E)$ | $O(V)$ |
| **Topological DP** | Longest path in DAG, count paths, DP on dependency graph | $O(V + E)$ | $O(V + E)$ |
| **Sliding Window** | Contiguous subarray/substring, at most/exactly $K$ distinct, min window | $O(n)$ | $O(K)$ |
| **Prefix Sum + HashMap** | Subarray sum equals $K$, divisible by $K$, equal 0s and 1s, tree path sum | $O(n)$ | $O(n)$ |
| **Tree LCA (Binary Lifting)** | Multiple LCA queries, $k$-th ancestor, distance between tree nodes | $O(n \log n)$ build, $O(\log n)$ query | $O(n \log n)$ |

---

## 2. Graph Topological Sort (Kahn's Algorithm)

### Problem 1: Course Schedule II (Topological Ordering)
Given `numCourses` and `prerequisites` `[a, b]` ($b \to a$), return a valid course order or `[]` if a cycle exists.
- **Insight**: Track `indegree[v]`. Enqueue all nodes with `indegree == 0`. Pop, append to `order`, decrement neighbors' indegrees, and enqueue when `0`. If `len(order) < numCourses`, a cycle exists.
```python
from collections import deque

def find_order(n: int, prereqs: list[list[int]]) -> list[int]:
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in prereqs:
        adj[b].append(a)
        indeg[a] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []
```

### Problem 2: Alien Dictionary
Given a sorted list of words in an alien language, deduce a valid character ordering.
- **Insight**: Compare adjacent words `w1, w2`. At the first differing index `j`, add directed edge `w1[j] -> w2[j]`. Edge case: if `len(w1) > len(w2)` and `w1.startswith(w2)`, return `""` (invalid order). Run Kahn's algorithm over all seen characters.

### Problem 3: Parallel Courses (Minimum Semesters)
Given $n$ courses and prerequisite edges, you can take any number of courses per semester if prerequisites are met. Find minimum semesters.
- **Insight**: Level-by-level Kahn's BFS! Process `len(q)` nodes per semester and increment `semesters += 1`. Return `-1` if `visited < n`.

---

## 3. Shortest Path in a DAG

### Problem 4: Single-Source Shortest Path in Weighted DAG
Find shortest paths from `src` in a weighted DAG (weights may be negative).
- **Insight**: Compute topological order via Kahn's or DFS. Initialize `dist[src] = 0`, all others `inf`. Iterate `u` in topological order and relax all outgoing edges `(u, v, w)`. Complexity: **$O(V + E)$** (beats Dijkstra's $O(E \log V)$ and handles negative edges).
```python
def dag_shortest_path(n: int, adj: list[list[tuple[int, int]]], src: int) -> list[int]:
    indeg = [0] * n
    for u in range(n):
        for v, _ in adj[u]:
            indeg[v] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    topo = []
    while q:
        u = q.popleft()
        topo.append(u)
        for v, _ in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    dist = [float("inf")] * n
    dist[src] = 0
    for u in topo:
        if dist[u] != float("inf"):
            for v, w in adj[u]:
                dist[v] = min(dist[v], dist[u] + w)
    return dist
```

### Problem 5: Longest Path in a Weighted DAG
Find the longest path from `src` in a weighted DAG.
- **Insight**: Negate all edge weights (or use `max` instead of `min` with `-inf` initialization) and relax in topological order in $O(V + E)$.

### Problem 6: Network Delay / Cheapest Path on DAG of Flights
Given $n$ cities with flight edges strictly increasing in city ID (or acyclic), find minimum cost from `0` to `n-1`.
- **Insight**: Since edges form a DAG, one topological pass relaxes every edge in $O(V + E)$ without needing a priority queue.

---

## 4. 0-1 BFS (Deque Shortest Path)

### Problem 7: Minimum Obstacle Removal to Reach Corner
In an $m \times n$ grid of `0` (empty) and `1` (obstacle), find minimum obstacles removed to go from `(0, 0)` to `(m-1, n-1)`.
- **Insight**: Treat moving into `0` as weight `0` (push to **front** of deque) and moving into `1` as weight `1` (push to **back** of deque). Runs in **$O(mn)$** instead of $O(mn \log(mn))$ Dijkstra.
```python
from collections import deque

def min_obstacles(grid: list[list[int]]) -> int:
    m, n = len(grid), len(grid[0])
    dist = [[float("inf")] * n for _ in range(m)]
    dist[0][0] = 0
    dq = deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n:
                w = grid[nr][nc]
                if dist[r][c] + w < dist[nr][nc]:
                    dist[nr][nc] = dist[r][c] + w
                    if w == 0:
                        dq.appendleft((nr, nc))
                    else:
                        dq.append((nr, nc))
    return dist[m - 1][n - 1]
```

### Problem 8: Minimum Cost to Make at Least One Valid Path in a Grid
Each cell has a sign (`1`: right, `2`: left, `3`: down, `4`: up). Changing a sign costs `1`. Find min cost from `(0, 0)` to `(m-1, n-1)`.
- **Insight**: Moving in the cell's arrow direction has cost `0` (`appendleft`); moving in any of the other 3 directions has cost `1` (`append`).

### Problem 9: Shortest Bridge / Minimum Flips in 0-1 Graph
Given an unweighted graph where special edges cost `0` and normal edges cost `1`, find shortest path from `s` to `t`.
- **Insight**: Standard 0-1 BFS with a `deque` guarantees vertices are popped in non-decreasing distance order.

---

## 5. Topological DP (DP on DAGs)

### Problem 10: Longest Increasing Path in a Matrix
Find the length of the longest strictly increasing path in an $m \times n$ matrix.
- **Insight**: Directed edges `u -> v` exist only when `matrix[v] > matrix[u]`, forming a DAG. Compute `dp[u] = 1 + max(dp[v])` using Kahn's topological order or memoized DFS in $O(mn)$.

### Problem 11: Largest Color Value in a Directed Graph
Each node has a color `c` (`a`–`z`). Find the maximum frequency of any single color along any valid path, or `-1` if a cycle exists.
- **Insight**: Maintain `dp[u][26]` = max count of each color ending at `u`. In Kahn's topological loop, for each edge `u -> v`, update `dp[v][c] = max(dp[v][c], dp[u][c] + (1 if color[v] == c else 0))`. Time: $O(26(V + E))$.
```python
def largest_path_value(colors: str, edges: list[list[int]]) -> int:
    n = len(colors)
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    dp = [[0] * 26 for _ in range(n)]
    q = deque()
    for i in range(n):
        if indeg[i] == 0:
            q.append(i)
            dp[i][ord(colors[i]) - 97] = 1
    seen, ans = 0, 0
    while q:
        u = q.popleft()
        seen += 1
        ans = max(ans, max(dp[u]))
        for v in adj[u]:
            cv = ord(colors[v]) - 97
            for c in range(26):
                dp[v][c] = max(dp[v][c], dp[u][c] + (1 if c == cv else 0))
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return ans if seen == n else -1
```

### Problem 12: Number of Ways to Arrive at Destination
Count shortest paths from `0` to `n-1` in an undirected weighted graph.
- **Insight**: Run Dijkstra. Whenever `dist[u] + w < dist[v]`, set `ways[v] = ways[u]`; when equal, `ways[v] = (ways[v] + ways[u]) % MOD`. Because all edge weights are positive, Dijkstra visits nodes in topological order of the shortest-path DAG!

---

## 6. Sliding Window

### Problem 13: Minimum Window Substring
Find the smallest substring of `s` containing all characters of `t` (with multiplicities).
- **Insight**: Expand `right`, decrement `need[c]`, and increment `have` when `need[c] >= 0` (or track `formed == required`). Once valid, shrink `left` while maintaining validity to record the minimum length.

### Problem 14: Longest Repeating Character Replacement
Replace at most `k` characters in `s` to maximize the length of a uniform substring.
- **Insight**: A window `[l, r]` is valid if `(r - l + 1) - max_freq <= k`. Notice `max_freq` does not even need to be decremented when shrinking `l`, because we only care about finding a *larger* valid window. Time: $O(n)$.

### Problem 15: Subarrays with K Different Integers
Count subarrays with **exactly** $K$ distinct integers.
- **Insight**: Exact $K$ is hard to shrink monotonically, but **At Most $K$** is monotonic! Compute `at_most(K) - at_most(K - 1)`.
```python
from collections import defaultdict

def subarrays_with_k_distinct(nums: list[int], k: int) -> int:
    def at_most(limit: int) -> int:
        count = defaultdict(int)
        l = ans = 0
        for r, x in enumerate(nums):
            if count[x] == 0:
                limit -= 1
            count[x] += 1
            while limit < 0:
                count[nums[l]] -= 1
                if count[nums[l]] == 0:
                    limit += 1
                l += 1
            ans += r - l + 1
        return ans
    return at_most(k) - at_most(k - 1)
```

---

## 7. Prefix Sum + HashMap

### Problem 16: Subarray Sum Equals K
Count contiguous subarrays summing to `k` (array may contain negatives).
- **Insight**: Store `counts[prefix_sum]` (initialized with `{0: 1}`). At each element, `ans += counts[curr_sum - k]`, then `counts[curr_sum] += 1`. Time: $O(n)$.

### Problem 17: Continuous Subarray Sum (Multiple of K)
Check if `nums` has a subarray of length $\ge 2$ whose sum is a multiple of `k`.
- **Insight**: If `prefix[j] % k == prefix[i] % k`, then `(prefix[j] - prefix[i]) % k == 0`. Store the **earliest** index of each remainder (`{0: -1}` initially) and check `j - first_idx[rem] >= 2`.

### Problem 18: Contiguous Array (Equal 0s and 1s)
Find the maximum length of a contiguous subarray with equal `0`s and `1`s.
- **Insight**: Map `0 -> -1` and `1 -> +1`. The problem reduces to **longest subarray summing to `0`** via Prefix Sum + HashMap storing earliest index.

### Problem 19: Path Sum III (Binary Tree)
Count downward paths in a binary tree summing to `targetSum`.
- **Insight**: Run DFS passing `curr_sum` and a `prefix_counts` HashMap. Add `prefix_counts[curr_sum - targetSum]`, increment `prefix_counts[curr_sum]`, recurse left/right, and **decrement on backtrack** so sibling branches don't see each other's prefixes.

---

## 8. Tree LCA (Binary Lifting)

### Problem 20: Lowest Common Ancestor via Binary Lifting
Answer $Q$ LCA queries on an $n$-node tree in $O(\log n)$ each after $O(n \log n)$ preprocessing.
- **Insight**: Precompute `up[u][j]` = the $2^j$-th ancestor of `u`:
  `up[u][j] = up[up[u][j - 1]][j - 1]`.
  To find `lca(u, v)`:
  1. Lift the deeper node up by `depth[u] - depth[v]` using binary decomposition.
  2. If `u == v`, return `u`.
  3. Otherwise, for `j` from `LOG-1` down to `0`, if `up[u][j] != up[v][j]`, jump both `u = up[u][j]`, `v = up[v][j]`.
  4. Return `up[u][0]`.

```python
class BinaryLiftingLCA:
    def __init__(self, n: int, adj: list[list[int]], root: int = 0) -> None:
        self.LOG = n.bit_length()
        self.up = [[-1] * self.LOG for _ in range(n)]
        self.depth = [0] * n
        stack = [(root, -1)]
        while stack:
            u, p = stack.pop()
            self.up[u][0] = p
            for j in range(1, self.LOG):
                if self.up[u][j - 1] != -1:
                    self.up[u][j] = self.up[self.up[u][j - 1]][j - 1]
            for v in adj[u]:
                if v != p:
                    self.depth[v] = self.depth[u] + 1
                    stack.append((v, u))

    def kth_ancestor(self, u: int, k: int) -> int:
        for j in range(self.LOG):
            if (k >> j) & 1:
                u = self.up[u][j]
                if u == -1:
                    return -1
        return u

    def lca(self, u: int, v: int) -> int:
        if self.depth[u] < self.depth[v]:
            u, v = v, u
        u = self.kth_ancestor(u, self.depth[u] - self.depth[v])
        if u == v:
            return u
        for j in range(self.LOG - 1, -1, -1):
            if self.up[u][j] != self.up[v][j]:
                u = self.up[u][j]
                v = self.up[v][j]
        return self.up[u][0]
```

### Problem 21: Distance Between Two Nodes in a Tree
Given $Q$ queries `(u, v)`, return the number of edges on the path between `u` and `v`.
- **Insight**: Using Binary Lifting LCA, $\text{dist}(u, v) = \text{depth}[u] + \text{depth}[v] - 2 \cdot \text{depth}[\text{LCA}(u, v)]$ in $O(\log n)$ per query.

---

## 9. Study Questions

1. **When should you use 0-1 BFS instead of Dijkstra's algorithm?**
   Whenever all edge weights are strictly `0` or `1`. 0-1 BFS uses a `deque` (`appendleft` for `0`, `append` for `1`) and runs in $O(V + E)$ linear time, avoiding Dijkstra's $O(E \log V)$ heap overhead.

2. **Why does Sliding Window fail on Subarray Sum Equals K when the array has negative numbers?**
   Negative numbers break monotonicity: expanding the window can *decrease* the sum and shrinking it can *increase* the sum, so you cannot safely advance `left`. Prefix Sum + HashMap handles negative numbers in $O(n)$.

3. **How does the `atMost(K) - atMost(K - 1)` trick solve "exactly K distinct elements"?**
   "At most $K$ distinct" is monotonic (expanding never shrinks distinct count, shrinking never increases it), allowing a clean $O(n)$ sliding window. Subtracting `atMost(K - 1)` isolates subarrays with *exactly* $K$ distinct elements.

4. **In Binary Lifting LCA, why do we loop `j` from `LOG - 1` down to `0` when lifting both `u` and `v` together?**
   Because any distance $d$ to the LCA minus 1 has a unique binary representation. Greedily taking the largest power-of-2 jump $2^j$ where `up[u][j] != up[v][j]` lands both `u` and `v` directly at the children of the LCA, so `up[u][0]` is the LCA.

5. **Why is Shortest Path in a DAG $O(V + E)$ even when negative edge weights exist?**
   Because a DAG has no cycles (and therefore no negative-weight cycles). Processing vertices in topological order guarantees every incoming edge to `u` has already been relaxed before `u`'s outgoing edges are relaxed.
