# Data Structures & Algorithms: Divide & Conquer, Greedy Proofs & Backtracking

## 1. Paradigm Comparison

| Paradigm | Subproblems | Choice Strategy | Guarantees Global Optimum? | Typical Complexity |
| :--- | :--- | :--- | :--- | :--- |
| **Divide & Conquer** | Independent, disjoint | Solve all, then combine | Yes (exact) | $O(n \log n)$ or $O(n^c)$ |
| **Greedy** | Single subproblem | Irrevocable local best choice | Only if Greedy Choice + Optimal Substructure hold | $O(n \log n)$ |
| **Dynamic Programming** | Overlapping | Explore all choices + memoize | Yes (when optimal substructure holds) | Polynomial ($O(n^2), O(nW)$) |
| **Backtracking** | State-space tree | Explore + prune invalid branches | Yes (exhaustive with pruning) | Exponential ($O(k^n), O(n!)$) |

---

## 2. Divide & Conquer

### 2.1 Strassen's Matrix Multiplication
Standard matrix multiplication of two $n \times n$ matrices computes 8 recursive $(n/2) \times (n/2)$ products:
$$T(n) = 8T(n/2) + \Theta(n^2) = \Theta(n^3).$$

**Strassen's insight** reduces the 8 multiplications to **7** using clever linear combinations ($M_1 \dots M_7$) of quadrants $A_{11}, A_{12}, A_{21}, A_{22}$ and $B_{11}, B_{12}, B_{21}, B_{22}$:
- $M_1 = (A_{11} + A_{22})(B_{11} + B_{22})$
- $M_2 = (A_{21} + A_{22})B_{11}$
- $M_3 = A_{11}(B_{12} - B_{22})$
- $M_4 = A_{22}(B_{21} - B_{11})$
- $M_5 = (A_{11} + A_{12})B_{22}$
- $M_6 = (A_{21} - A_{11})(B_{11} + B_{12})$
- $M_7 = (A_{12} - A_{22})(B_{21} + B_{22})$

Then:
- $C_{11} = M_1 + M_4 - M_5 + M_7$
- $C_{12} = M_3 + M_5$
- $C_{21} = M_2 + M_4$
- $C_{22} = M_1 - M_2 + M_3 + M_6$

The recurrence becomes $T(n) = 7T(n/2) + \Theta(n^2) = \Theta(n^{\log_2 7}) \approx \Theta(n^{2.8074})$. In practice, implementations switch to standard $O(n^3)$ multiplication below a threshold (e.g., $n \le 64$) for cache locality.

### 2.2 Closest Pair of Points in 2D ($O(n \log n)$)
Given $n$ points in the 2D plane, find the minimum Euclidean distance between any two points.
1. Sort points by $x$-coordinate ($P_x$) and $y$-coordinate ($P_y$) once up front.
2. Divide $P_x$ at the midpoint $x_{\text{mid}}$ into left ($L$) and right ($R$) halves, recursively finding $\delta = \min(\delta_L, \delta_R)$.
3. **Combine (Strip Check)**: Collect points in $P_y$ within horizontal distance $\delta$ of $x_{\text{mid}}$. For each point in the strip, only check subsequent points whose $y$-coordinate differs by $< \delta$.
   - **Why $O(n)$ strip check?** Any $\delta \times 2\delta$ rectangle can be partitioned into eight $(\delta/2) \times (\delta/2)$ squares. Each square contains at most 1 point (otherwise two points in the same half would be $< \delta$ apart). Thus, at most **7 subsequent points** in $P_y$ need to be checked per point!
4. Recurrence: $T(n) = 2T(n/2) + O(n) = O(n \log n)$.

```python
import math

def closest_pair(points: list[tuple[float, float]]) -> float:
    px = sorted(points, key=lambda p: p[0])
    py = sorted(points, key=lambda p: p[1])

    def dist(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    def solve(px_sub, py_sub):
        n = len(px_sub)
        if n <= 3:
            return min(dist(px_sub[i], px_sub[j])
                       for i in range(n) for j in range(i + 1, n))
        mid = n // 2
        mid_x = px_sub[mid][0]
        left_set = set(px_sub[:mid])
        py_left = [p for p in py_sub if p in left_set]
        py_right = [p for p in py_sub if p not in left_set]

        d = min(solve(px_sub[:mid], py_left), solve(px_sub[mid:], py_right))
        strip = [p for p in py_sub if abs(p[0] - mid_x) < d]
        for i in range(len(strip)):
            for j in range(i + 1, min(i + 8, len(strip))):
                if strip[j][1] - strip[i][1] >= d:
                    break
                d = min(d, dist(strip[i], strip[j]))
        return d

    return solve(px, py)
```

### 2.3 Quickselect ($O(n)$ Average)
Find the $k$-th smallest element in an unsorted array without full sorting:
- Partition around a random pivot into `< pivot`, `== pivot`, `> pivot`.
- Recurse into **only one side** based on $k$.
- **Average recurrence**: $T(n) = T(n/2) + \Theta(n) \implies \Theta(n)$ (geometric series $n + n/2 + n/4 + \dots = 2n$).
- **Worst-case**: $\Theta(n^2)$ with bad pivots; **Median-of-Medians** (groups of 5) guarantees $T(n) \le T(n/5) + T(7n/10) + \Theta(n) = \Theta(n)$ worst-case.

---

## 3. Greedy Algorithms & Exchange Argument Proofs

A greedy algorithm works when two properties hold:
1. **Optimal Substructure**: An optimal solution contains optimal solutions to subproblems.
2. **Greedy Choice Property**: A locally optimal choice can be extended to a globally optimal solution.

### The Exchange Argument (Proof Template)
1. Let $G$ be the greedy solution and $O$ be an arbitrary optimal solution.
2. Suppose $G \ne O$, and find the **first point of divergence** between $G$ and $O$.
3. **Modify (exchange)** an element in $O$ with the greedy choice from $G$ to create $O'$.
4. Show $O'$ is still **feasible** and **no worse** than $O$ ($\text{cost}(O') \le \text{cost}(O)$ or $\text{value}(O') \ge \text{value}(O)$).
5. Repeating this exchange transforms $O$ into $G$ without losing optimality.

### 3.1 Activity Selection
Given intervals $[s_i, f_i)$, select the maximum number of non-overlapping intervals.
- **Greedy Rule**: Sort by **earliest finish time** $f_i$ and greedily pick the next compatible activity.
- **Exchange Proof**: Let $a_1$ be the activity with the earliest finish time, and let $b_1$ be the first activity in an optimal solution $O$. Since $f_{a_1} \le f_{b_1}$, replacing $b_1$ with $a_1$ in $O$ leaves $O' = (O \setminus \{b_1\}) \cup \{a_1\}$ valid (because $a_1$ finishes no later than $b_1$, so it cannot conflict with $b_2$) and $|O'| = |O|$.

### 3.2 Huffman Coding
Build an optimal prefix-free binary code minimizing $\sum_{c} \text{freq}(c) \cdot \text{depth}(c)$.
- **Greedy Rule**: Repeatedly extract the two nodes with the lowest frequencies from a min-heap and merge them into a parent node with frequency $f_x + f_y$.
- **Exchange Proof**: The two lowest-frequency characters $x, y$ can always be placed as siblings at the **maximum depth** of an optimal tree. If some other leaves $a, b$ occupy the deepest sibling pair, swapping $x$ with $a$ and $y$ with $b$ changes the cost by $(f_a - f_x)(d_{\max} - d_x) + (f_b - f_y)(d_{\max} - d_y) \ge 0$, so the swapped tree is at least as good.

```python
import heapq

def huffman_codes(freqs: dict[str, int]) -> dict[str, str]:
    heap = [[w, [ch, ""]] for ch, w in freqs.items()]
    heapq.heapify(heap)
    if len(heap) == 1:
        ch = heap[0][1][0]
        return {ch: "0"}
    while len(heap) > 1:
        lo = heapq.heappop(heap)
        hi = heapq.heappop(heap)
        for pair in lo[1:]:
            pair[1] = "0" + pair[1]
        for pair in hi[1:]:
            pair[1] = "1" + pair[1]
        heapq.heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])
    return {ch: code for ch, code in heap[0][1:]}
```

### 3.3 Job Sequencing with Deadlines & Profits
Each job $i$ takes 1 unit of time, has deadline $d_i$, and profit $p_i$. Maximize total profit.
- **Greedy Rule**: Sort jobs by **descending profit**. Schedule each job in the **latest available slot** $\le d_i$ (leaving earlier slots free for tighter deadlines).
- **Complexity**: $O(n \log n + n \cdot D)$ naively, or **$O(n \log n)$** using **Union-Find** where `parent[t]` points to the latest free slot $\le t$.

### 3.4 Fractional Knapsack vs 0/1 Knapsack
- **Fractional Knapsack**: Items can be broken. Sort by **value-to-weight ratio** $v_i / w_i$ descending and take as much as fits ($O(n \log n)$). Exchange argument holds because replacing a lower-ratio unit with a higher-ratio unit strictly increases value.
- **0/1 Knapsack**: Items cannot be split, so greedy **fails**. Counterexample: Capacity $W = 50$, items $(w=10, v=60, \text{ratio}=6)$, $(w=20, v=100, \text{ratio}=5)$, $(w=30, v=120, \text{ratio}=4)$. Greedy picks $10 + 20 = 30$ (value $160$), whereas optimal picks $20 + 30 = 50$ (value $220$). Requires DP ($O(nW)$).

---

## 4. Backtracking & Pruning

Backtracking explores a decision tree via DFS and **prunes** branches as soon as a partial candidate cannot lead to a valid or better solution.

### 4.1 N-Queens ($O(n!)$ with Pruning)
Place $n$ queens on an $n \times n$ board with no two attacking each other.
- **Pruning**: Place one queen per row. Track occupied `cols`, `diag1` ($r - c$), and `diag2` ($r + c$) using sets or bitmasks for $O(1)$ conflict checks.

```python
def solve_n_queens(n: int) -> list[list[str]]:
    res, board = [], [["."] * n for _ in range(n)]
    cols, diag1, diag2 = set(), set(), set()

    def backtrack(r: int) -> None:
        if r == n:
            res.append(["".join(row) for row in board])
            return
        for c in range(n):
            if c in cols or (r - c) in diag1 or (r + c) in diag2:
                continue  # Prune conflicting placement
            cols.add(c); diag1.add(r - c); diag2.add(r + c)
            board[r][c] = "Q"
            backtrack(r + 1)
            board[r][c] = "."
            cols.remove(c); diag1.remove(r - c); diag2.remove(r + c)

    backtrack(0)
    return res
```

### 4.2 Sudoku Solver (Bitmask + MRV Pruning)
- Maintain 9-bit masks for each row, column, and $3 \times 3$ box: `avail = ~(row[r] | col[c] | box[b]) & 0x1FF`.
- **MRV (Minimum Remaining Values) Heuristic**: Always branch on the empty cell with the **fewest legal candidates** (`avail.bit_count()`). This drastically reduces the branching factor near the root.

### 4.3 Word Search in Grid
Search for a string `word` in an $m \times n$ grid:
- **Pruning**:
  1. Frequency pre-check: If the grid lacks the character counts of `word`, return `False` immediately.
  2. Reverse `word` if the last character is rarer than the first character in the grid.
  3. Mark visited cells in-place (`board[r][c] = '#'`) and restore on backtrack to avoid $O(mn)$ visited-set overhead.

### 4.4 Combination Sum (Sorting + Early Exit)
Given distinct candidates and a target, find all unique combinations summing to `target` (elements reusable).
- **Pruning**: Sort `candidates` ascending. If `candidates[i] > remaining`, **`break`** out of the loop immediately—all subsequent candidates are also too large.
- For **Combination Sum II** (each element used once, duplicates in input), skip `if i > start and candidates[i] == candidates[i - 1]: continue` to prune duplicate subtrees.

```python
def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    candidates.sort()
    res, path = [], []

    def dfs(start: int, rem: int) -> None:
        if rem == 0:
            res.append(path.copy())
            return
        for i in range(start, len(candidates)):
            if candidates[i] > rem:
                break  # Pruning: sorted array guarantees larger elements fail
            path.append(candidates[i])
            dfs(i, rem - candidates[i])
            path.pop()

    dfs(0, target)
    return res
```

---

## 5. Study Questions

1. **In the Closest Pair of Points algorithm, why do we only check at most 7 points ahead in the $y$-sorted strip?**
   Any point in the $\delta$-strip lies in a $\delta \times 2\delta$ rectangle on the opposite/same side of the midline. Dividing this rectangle into eight $(\delta/2) \times (\delta/2)$ squares, each square can hold at most 1 point (since two points in the same half are at least $\delta$ apart). Excluding the current point, at most 7 other points can lie within vertical distance $\delta$.

2. **Why does sorting by earliest *start* time or *shortest duration* fail for Activity Selection?**
   - Earliest start time fails if a very long interval starts first and blocks many short ones: e.g., `[0, 100]` vs `[1, 2], [3, 4], [5, 6]`.
   - Shortest duration fails if a short interval bridges two longer compatible ones: e.g., `[1, 5], [4, 6], [5, 10]` where `[4, 6]` blocks both `[1, 5]` and `[5, 10]`.

3. **How do you prove a greedy algorithm is optimal using an exchange argument?**
   Take an arbitrary optimal solution $O$ that differs from the greedy solution $G$. Identify the first step where they differ, swap $O$'s choice with $G$'s greedy choice to form $O'$, and prove $O'$ remains feasible and has objective value at least as good as $O$.

4. **Why does Quickselect run in $O(n)$ average time instead of $O(n \log n)$?**
   Unlike Quicksort, Quickselect recurses into only **one** partition. On average, the problem size halves each step: $n + n/2 + n/4 + \dots = 2n = O(n)$.

5. **In Combination Sum II, why does `if i > start and nums[i] == nums[i - 1]: continue` eliminate duplicate combinations without losing valid ones?**
   At the same recursion depth (`start`), choosing the second copy of a duplicate value explores a strict subset of the combinations already explored by choosing the first copy. However, `i == start` is allowed so duplicate values *can* be picked at deeper recursion levels (within the same combination).

6. **What is the MRV heuristic in backtracking, and why does it speed up Sudoku?**
   Minimum Remaining Values (MRV) selects the unassigned variable with the fewest legal values next. If a cell has 0 legal values, it fails immediately (fail-first); if it has 1 legal value, it forces a deterministic step without branching.
