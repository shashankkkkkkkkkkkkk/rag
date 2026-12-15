# Data Structures & Algorithms: Sorting, Binary Search, Backtracking, and Dynamic Programming

## 1. Sorting Algorithms Comparison
- **Stability**: A stable sort preserves the relative order of equal keys.
- **In-Place**: Uses $O(1)$ or $O(\log n)$ auxiliary stack space.

| Algorithm | Best | Average | Worst | Space | Stable? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Insertion Sort** | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | Yes |
| **Merge Sort** | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | Yes |
| **Quick Sort** | $O(n \log n)$ | $O(n \log n)$ | $O(n^2)$ | $O(\log n)$ | No |
| **Heap Sort** | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(1)$ | No |
| **Counting Sort** | $O(n + k)$ | $O(n + k)$ | $O(n + k)$ | $O(n + k)$ | Yes |
| **Timsort** (Python/Java) | $O(n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | Yes |

- **Lower Bound**: Any comparison-based sort requires $\Omega(n \log n)$ comparisons in the worst case.
- **Quick Sort Partitioning**: Randomized pivot or median-of-three avoids $O(n^2)$ on already-sorted inputs.

---

## 2. Binary Search Patterns
Beyond finding an exact element in a sorted array ($O(\log n)$):
1. **Lower Bound / Upper Bound**: First index where `arr[i] >= target` or `arr[i] > target`.
2. **Rotated Sorted Array**: One half `[low..mid]` or `[mid..high]` is always sorted; check which half is sorted to decide where to search.
3. **Binary Search on Answer**: When the feasibility predicate `can_do(x)` is **monotonic** (e.g., `False, False, True, True`), binary search over the answer space `[min_ans, max_ans]`.

---

## 3. Recursion, Backtracking, and Greedy
- **Backtracking**: Explores decision trees via DFS, pruning invalid branches early (`choose -> explore -> unchoose`). Used for N-Queens, Sudoku, permutations, subsets.
- **Greedy**: Makes the locally optimal choice at each step. Works only when the problem has **Optimal Substructure** and the **Greedy Choice Property** (e.g., Activity Selection, Huffman Coding, Fractional Knapsack, Dijkstra).

---

## 4. Dynamic Programming (DP)
DP applies when a problem has **Optimal Substructure** and **Overlapping Subproblems**.
- **Top-Down (Memoization)**: Recursive solution caching results in a hash map/array.
- **Bottom-Up (Tabulation)**: Iterative table-filling from base cases; often allows **space optimization** (reducing 2D table to 1D row).

### Classic DP Patterns
1. **0/1 Knapsack**: `dp[i][w] = max(dp[i-1][w], val[i] + dp[i-1][w - wt[i]])`.
2. **Longest Common Subsequence (LCS)**: $O(mn)$ time; if `s1[i] == s2[j]`, `1 + dp[i-1][j-1]`, else `max(dp[i-1][j], dp[i][j-1])`.
3. **Longest Increasing Subsequence (LIS)**: $O(n^2)$ DP, or $O(n \log n)$ with patience sorting + binary search.
4. **Coin Change / Unbounded Knapsack**: Iterate capacities forward to allow reusing items; 0/1 Knapsack iterates capacity backward in 1D space.

---

## 5. Study Questions
1. **Why is Merge Sort preferred for sorting linked lists, while Quick Sort is preferred for arrays?**
   Merge Sort needs no random access and can merge linked lists in $O(1)$ extra pointer space; Quick Sort has superior cache locality on contiguous arrays.
2. **How do you distinguish Greedy from Dynamic Programming?**
   Greedy commits to a single locally optimal choice without reconsidering it; DP evaluates all choices and combines optimal subproblem solutions when local choices can be suboptimal globally (e.g., 0/1 Knapsack).
