# Data Structures: Dynamic Programming Patterns Deep Dive

## 1. When Does Dynamic Programming (DP) Apply?
Two required properties:
1. **Optimal Substructure**: An optimal solution to a problem can be constructed from optimal solutions to its subproblems.
2. **Overlapping Subproblems**: The same subproblems are solved repeatedly (unlike Divide & Conquer like Merge Sort, where subproblems are disjoint).

---

## 2. The 6 Core DP Patterns
### Pattern 1: 1D Linear / Fibonacci-Style DP
- Examples: Climbing Stairs, House Robber, Decode Ways, Jump Game.
- State: `dp[i]` = best answer for prefix `0..i`.
- Often space-optimizes from $O(n)$ array to $O(1)$ using two variables (`prev2, prev1`).

### Pattern 2: Grid / Matrix DP
- Examples: Unique Paths, Minimum Path Sum, Maximal Square, Dungeon Game.
- State: `dp[r][c]` depends on `dp[r-1][c]` and `dp[r][c-1]` (or diagonal `dp[r-1][c-1]`).
- Space-optimizes from $O(R \cdot C)$ to $O(C)$ rolling 1D array.

### Pattern 3: 0/1 Knapsack & Subset Sum
- Each item can be used **at most once**.
- 1D space-optimized loop **must iterate capacity backward** (`for w in range(W, wt[i] - 1, -1)`) so item `i` isn't reused in the same step:
  ```python
  def can_partition(nums: list[int]) -> bool:
      total = sum(nums)
      if total % 2 != 0:
          return False
      target = total // 2
      dp = [False] * (target + 1)
      dp[0] = True
      for x in nums:
          for s in range(target, x - 1, -1):
              dp[s] = dp[s] or dp[s - x]
      return dp[target]
  ```

### Pattern 4: Unbounded Knapsack (Coin Change / Rod Cutting)
- Each item can be used **unlimited times**.
- 1D loop iterates capacity **forward** (`for s in range(coin, amount + 1)`):
  - **Min coins**: `dp[s] = min(dp[s], 1 + dp[s - coin])`.
  - **Number of combinations** (order doesn't matter): outer loop over `coins`, inner loop over `amount`.
  - **Number of permutations** (order matters): outer loop over `amount`, inner loop over `coins`.

### Pattern 5: Two-Sequence DP (LCS, Edit Distance, Regex Matching)
- State: `dp[i][j]` for prefixes `s1[0..i-1]` and `s2[0..j-1]`.
- **Edit Distance (Levenshtein)**:
  - If `s1[i-1] == s2[j-1]`: `dp[i][j] = dp[i-1][j-1]`
  - Else: `1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])` (delete, insert, replace).

### Pattern 6: Interval DP & Tree DP
- **Interval DP** (Matrix Chain Multiplication, Burst Balloons, Palindrome Partitioning): State `dp[l][r]` iterates by **subarray length** `L = 2..n` and splits at `k` in `[l, r]`.
- **Tree DP** (House Robber III, Tree Diameter, Binary Tree Cameras): Post-order DFS returning a tuple of states per node (e.g., `(rob_this, skip_this)`).

---

## 3. Bitmask DP (Traveling Salesperson Problem)
When $N \le 20$, represent a subset of visited nodes as an integer bitmask `mask` ($0$ to $2^N - 1$):
- `dp[mask][u]` = min cost to visit all nodes in `mask` ending at `u`.
- Time: $O(N^2 2^N)$, Space: $O(N 2^N)$.

---

## 4. Study Questions
1. **In 1D 0/1 Knapsack, why must capacity iterate backward while Unbounded Knapsack iterates forward?**
   Iterating backward ensures `dp[w - wt[i]]` still holds the value from the *previous* item row (at most 1 use of item `i`); iterating forward uses the *current* row, allowing multiple uses of item `i`.
2. **In Coin Change (number of ways), what changes if you swap the `coins` loop and `amount` loop?**
   `coins` outer / `amount` inner counts **combinations** (`1+2` and `2+1` counted once); `amount` outer / `coins` inner counts **permutations** (ordered sequences).
3. **Why does Interval DP iterate by increasing interval length `r - l`?**
   Because `dp[l][r]` depends on shorter sub-intervals `dp[l][k]` and `dp[k+1][r]`, which must already be computed.
