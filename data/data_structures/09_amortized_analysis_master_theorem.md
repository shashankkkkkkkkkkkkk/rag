# Data Structures & Algorithms: Recurrence Relations, Master Theorem & Amortized Analysis

## 1. Recurrence Relations in Algorithm Analysis

A **recurrence relation** expresses the running time $T(n)$ of a recursive algorithm on an input of size $n$ in terms of its running time on smaller inputs. Every well-formed recurrence requires:
1. **Base case**: $T(n) = \Theta(1)$ for $n \le n_0$ (often omitted in asymptotic notation, where $T(1) = c$ is assumed).
2. **Recursive step**: Expresses $T(n)$ using subproblems of size $n/b$ or $n - k$, plus the non-recursive **combine/divide work** $f(n)$.

Common recurrences in Data Structures and Algorithms:

| Recurrence | Example Algorithm | Closed-Form Complexity |
| :--- | :--- | :--- |
| $T(n) = T(n - 1) + \Theta(1)$ | Linear recursion, factorial | $\Theta(n)$ |
| $T(n) = T(n - 1) + \Theta(n)$ | Selection sort, worst-case Quicksort | $\Theta(n^2)$ |
| $T(n) = T(n / 2) + \Theta(1)$ | Binary search | $\Theta(\log n)$ |
| $T(n) = 2T(n / 2) + \Theta(1)$ | Binary tree traversal | $\Theta(n)$ |
| $T(n) = 2T(n / 2) + \Theta(n)$ | Merge sort, Quicksort (average) | $\Theta(n \log n)$ |
| $T(n) = 7T(n / 2) + \Theta(n^2)$ | Strassen's matrix multiplication | $\Theta(n^{\log_2 7}) \approx \Theta(n^{2.807})$ |
| $T(n) = 2T(n - 1) + \Theta(1)$ | Naive Tower of Hanoi | $\Theta(2^n)$ |

---

## 2. The Master Theorem

The **Master Theorem** provides a direct asymptotic bound for divide-and-conquer recurrences of the form:
$$T(n) = a \, T\!\left(\frac{n}{b}\right) + f(n)$$
where $a \ge 1$ is the number of recursive subproblems, $b > 1$ is the factor by which input size shrinks, and $f(n)$ is an asymptotically positive function representing the cost of dividing and combining.

Let the **critical exponent** be $c_{\text{crit}} = \log_b a$. The theorem compares the leaf work $n^{\log_b a}$ against the root/combine work $f(n)$.

### Case 1: Leaf-Heavy (Subproblem Cost Dominates)
If $f(n) = O\!\left(n^{\log_b a - \epsilon}\right)$ for some constant $\epsilon > 0$ (meaning $f(n)$ grows **polynomially slower** than $n^{\log_b a}$), then:
$$T(n) = \Theta\!\left(n^{\log_b a}\right)$$

- **Example**: $T(n) = 9T(n/3) + n$.
  Here $a = 9, b = 3$, so $n^{\log_3 9} = n^2$. Since $f(n) = n = O(n^{2 - 1})$ with $\epsilon = 1$, Case 1 applies: $T(n) = \Theta(n^2)$.
- **Example (Strassen's)**: $T(n) = 7T(n/2) + \Theta(n^2)$.
  $n^{\log_2 7} \approx n^{2.807}$. Since $n^2 = O(n^{2.807 - 0.8})$, $T(n) = \Theta(n^{\log_2 7})$.

### Case 2: Balanced (All Levels Contribute Equally)
If $f(n) = \Theta\!\left(n^{\log_b a} \log^k n\right)$ for some constant $k \ge 0$, then:
$$T(n) = \Theta\!\left(n^{\log_b a} \log^{k+1} n\right)$$
*(In the standard $k=0$ formulation, $f(n) = \Theta(n^{\log_b a}) \implies T(n) = \Theta(n^{\log_b a} \log n)$.)*

- **Example ($k=0$)**: Merge Sort, $T(n) = 2T(n/2) + \Theta(n)$.
  $n^{\log_2 2} = n^1$. Since $f(n) = \Theta(n \log^0 n)$, $T(n) = \Theta(n \log n)$.
- **Example ($k=1$)**: $T(n) = 2T(n/2) + n \log n$.
  $n^{\log_2 2} = n$. Here $f(n) = \Theta(n \log^1 n)$, so $k = 1$, yielding $T(n) = \Theta(n \log^2 n)$.

### Case 3: Root-Heavy (Combine Cost Dominates)
If $f(n) = \Omega\!\left(n^{\log_b a + \epsilon}\right)$ for some constant $\epsilon > 0$ (meaning $f(n)$ grows **polynomially faster** than $n^{\log_b a}$), **and** the **regularity condition** holds:
$$a \, f\!\left(\frac{n}{b}\right) \le c \, f(n) \quad \text{for some constant } c < 1 \text{ and sufficiently large } n,$$
then:
$$T(n) = \Theta(f(n))$$

- **Example**: $T(n) = 3T(n/4) + n \log n$.
  $n^{\log_4 3} \approx n^{0.793}$. Here $f(n) = n \log n = \Omega(n^{0.793 + 0.2})$. Check regularity: $3(n/4)\log(n/4) \le \frac{3}{4} n \log n$ for $c = 3/4 < 1$. Thus $T(n) = \Theta(n \log n)$.

### When the Master Theorem Does NOT Apply
1. **Non-constant $a$ or $b \le 1$**: e.g., $T(n) = 2^n T(n/2) + n^n$.
2. **Non-polynomial gap between $f(n)$ and $n^{\log_b a}$**: e.g., $T(n) = 2T(n/2) + \frac{n}{\log n}$. Here $f(n)$ is smaller than $n$, but not by a polynomial factor $n^\epsilon$ (since $\log n$ grows slower than any $n^\epsilon$). Recursion tree analysis gives $\Theta(n \log \log n)$.
3. **Unequal subproblem sizes**: e.g., $T(n) = T(n/3) + T(2n/3) + n$ (requires the Recursion Tree or Akra–Bazzi theorem).
4. **Regularity condition violated**: e.g., $f(n)$ oscillates wildly.

---

## 3. The Recursion Tree Method

When the Master Theorem does not apply or when you want intuition for *why* a bound holds, draw the **recursion tree**:
1. Represent $T(n)$ as a root node with cost $f(n)$ and children corresponding to recursive calls.
2. Compute the **cost per level** $L_i$ and the **depth** of the tree (shortest vs longest path to base case).
3. Sum the level costs across all levels.

### Worked Example: Unequal Split $T(n) = T(n/3) + T(2n/3) + cn$
- **Level 0**: Cost $= cn$.
- **Level 1**: Subproblems $n/3$ and $2n/3$. Total work $= c(n/3 + 2n/3) = cn$.
- **Level 2**: Subproblems $n/9, 2n/9, 2n/9, 4n/9$. Total work $= cn$.
- **Tree Height**:
  - Shortest path to leaf ($1$): $(1/3)^d n = 1 \implies d_{\min} = \log_3 n$.
  - Longest path to leaf ($1$): $(2/3)^D n = 1 \implies D_{\max} = \log_{3/2} n$.
- **Bounds**:
  - Every full level up to $\log_3 n$ contributes $cn$, so $T(n) = \Omega(n \log_3 n) = \Omega(n \log n)$.
  - Every level up to $\log_{3/2} n$ contributes at most $cn$, so $T(n) = O(n \log_{3/2} n) = O(n \log n)$.
  - Combining both: $T(n) = \Theta(n \log n)$.

### Worked Example: Non-Polynomial Gap $T(n) = 2T(n/2) + \frac{n}{\log n}$
- At level $i$ ($0 \le i < \log_2 n$), there are $2^i$ nodes, each of size $n / 2^i$, doing work $\frac{n / 2^i}{\log_2(n/2^i)}$.
- Total work at level $i$: $\frac{n}{\log_2 n - i}$.
- Summing $i = 0$ to $\log_2 n - 1$ gives $n \sum_{j=1}^{\log_2 n} \frac{1}{j} = n \cdot H_{\log_2 n} = \Theta(n \log \log n)$.

---

## 4. The Substitution Method (Guess and Verify)

The **substitution method** proves a bound rigorously via mathematical induction:
1. **Guess** the form of the solution (using a recursion tree or intuition).
2. **Assume** the bound holds for all smaller $m < n$ (inductive hypothesis).
3. **Prove** it holds for $n$ by substituting into the recurrence and solving for constants.

### Pitfall: Subtracting a Lower-Order Term
Suppose we want to prove $T(n) = O(n)$ for $T(n) = 2T(\lfloor n/2 \rfloor) + 1$.
- **Naive guess**: $T(m) \le c m$.
  $$T(n) \le 2(c \lfloor n/2 \rfloor) + 1 \le cn + 1$$
  This fails because $cn + 1 \not\le cn$!
- **Strengthened inductive hypothesis**: $T(m) \le c m - d$ for constants $c, d > 0$.
  $$T(n) \le 2(c \lfloor n/2 \rfloor - d) + 1 \le cn - 2d + 1$$
  We need $cn - 2d + 1 \le cn - d$, which holds whenever $d \ge 1$. Choosing $c$ large enough for the base case completes the proof.

### Variable Substitution
For $T(n) = 2T(\sqrt{n}) + \log_2 n$:
- Let $m = \log_2 n$ (so $n = 2^m$ and $\sqrt{n} = 2^{m/2}$).
- Define $S(m) = T(2^m)$. Then $S(m) = 2S(m/2) + m$.
- By Master Theorem Case 2, $S(m) = \Theta(m \log m)$.
- Substituting back: $T(n) = \Theta(\log n \cdot \log \log n)$.

---

## 5. Amortized Analysis

**Amortized analysis** guarantees the **worst-case average cost per operation** over *any* sequence of $n$ operations—with no probabilistic assumptions (unlike average-case analysis).

| Method | Core Idea | Key Formula |
| :--- | :--- | :--- |
| **Aggregate** | Bound total cost $T(n)$ of $n$ operations, then divide by $n$. | $\text{Amortized cost} = \frac{T(n)}{n}$ |
| **Accounting (Banker's)** | Assign an amortized cost $\hat{c}_i$ to each operation. Surplus $\hat{c}_i - c_i$ is stored as **credit** on data structure elements to pay for future expensive operations. Credit must never go negative. | $\sum_{i=1}^n \hat{c}_i \ge \sum_{i=1}^n c_i$ |
| **Potential (Physicist's)** | Define a potential function $\Phi(D_i) \ge 0$ mapping data structure state $D_i$ to stored energy, with $\Phi(D_0) = 0$. | $\hat{c}_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$ |

Summing the potential equation telescopes:
$$\sum_{i=1}^n \hat{c}_i = \sum_{i=1}^n c_i + \Phi(D_n) - \Phi(D_0) \ge \sum_{i=1}^n c_i \quad (\text{since } \Phi(D_n) \ge \Phi(D_0) = 0).$$

---

## 6. Classic Amortized Analysis Applications

### 6.1 Dynamic Arrays (Table Doubling & Shrinking)
Consider a dynamic array starting at capacity $1$ that doubles capacity when full.
- **Aggregate Method**: In $n$ `append` operations, resizing occurs at sizes $1, 2, 4, \dots, 2^k < n$. Total copy cost is $\sum_{j=0}^{\lfloor \log_2 n \rfloor} 2^j < 2n$. Adding $n$ for the insertions themselves gives $T(n) < 3n$, so each `append` is $O(1)$ amortized.
- **Potential Method**: Let $s$ be current size and $cap$ be capacity. Define:
  $$\Phi(D) = 2s - cap \quad (\text{valid when } s \ge cap/2).$$
  - **Normal append** (no resize): $c_i = 1$, $\Delta \Phi = 2(s+1) - cap - (2s - cap) = 2$. Thus $\hat{c}_i = 1 + 2 = 3$.
  - **Resize append** ($s = cap$ before insert, new capacity $2s$): $c_i = s + 1$ ($s$ copies + $1$ write). $\Phi_{\text{before}} = 2s - s = s$. $\Phi_{\text{after}} = 2(s+1) - 2s = 2$. Thus $\hat{c}_i = (s + 1) + (2 - s) = 3$.

> [!WARNING]
> **Why not shrink at $50\%$ capacity?** If you double at $s = cap$ and halve at $s = cap/2$, alternating `append` and `pop` right at the boundary causes $O(n)$ work on *every* operation (thrashing). Instead, **shrink to $cap/2$ only when $s \le cap/4$**, using $\Phi(D) = |2s - cap|$ to preserve $O(1)$ amortized cost for both `append` and `pop`.

```python
class DynamicArray:
    def __init__(self) -> None:
        self.size = 0
        self.capacity = 1
        self.data = [None] * self.capacity

    def _resize(self, new_cap: int) -> None:
        new_data = [None] * new_cap
        for i in range(self.size):
            new_data[i] = self.data[i]
        self.data = new_data
        self.capacity = new_cap

    def append(self, val) -> None:
        if self.size == self.capacity:
            self._resize(self.capacity * 2)
        self.data[self.size] = val
        self.size += 1

    def pop(self):
        if self.size == 0:
            raise IndexError("pop from empty array")
        val = self.data[self.size - 1]
        self.data[self.size - 1] = None
        self.size -= 1
        if self.size > 0 and self.size <= self.capacity // 4:
            self._resize(self.capacity // 2)
        return val
```

### 6.2 Binary Counter Increment
Incrementing a $k$-bit binary counter from $0$ to $n$:
- **Actual worst-case**: Flipping $k$ bits (e.g., `01111` $\to$ `10000`) costs $\Theta(k)$ in a single step.
- **Aggregate Method**: Bit $0$ flips $n$ times, bit $1$ flips $\lfloor n/2 \rfloor$ times, bit $j$ flips $\lfloor n/2^j \rfloor$ times. Total flips:
  $$\sum_{j=0}^{k-1} \left\lfloor \frac{n}{2^j} \right\rfloor < 2n \implies O(1) \text{ amortized per increment.}$$
- **Accounting Method**: Charge $2$ credits per increment: $1$ credit pays to flip a `0` to `1`, and the remaining $1$ credit is stored on that `1`-bit. Whenever a `1` flips back to `0` during a carry cascade, it pays for itself using its stored credit.
- **Potential Method**: Let $\Phi(D_i) = b_i$, the number of `1`-bits after the $i$-th increment. If $t_i$ bits are reset from `1` to `0` and at most one bit is set from `0` to `1`:
  $$c_i = t_i + 1, \quad \Delta \Phi \le 1 - t_i \implies \hat{c}_i = (t_i + 1) + (1 - t_i) = 2.$$

### 6.3 Splay Trees & Union-Find
- **Splay Trees**: Self-adjusting BSTs with no balance metadata. Every access/insert/delete splays the target node to the root using **Zig** (single rotation), **Zig-Zig** (two same-direction rotations), and **Zig-Zag** (two opposite-direction rotations). Using the potential $\Phi(T) = \sum_{x \in T} \lfloor \log_2 \text{size}(x) \rfloor$, Sleator and Tarjan's **Access Lemma** proves every operation takes $O(\log n)$ amortized time, even though a single operation can take $\Theta(n)$ worst-case time.
- **Union-Find (Disjoint Set Union)**: Combining **Union by Rank/Size** with **Path Compression** yields an amortized time of $O(\alpha(n))$ per `find` or `union`, where $\alpha(n)$ is the inverse Ackermann function ($\alpha(n) \le 4$ for all practical $n \le 10^{80}$).

```python
class DisjointSet:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # Path compression
        return self.parent[x]

    def union(self, x: int, y: int) -> bool:
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        return True
```

---

## 7. Study Questions

1. **Solve $T(n) = 4T(n/2) + n^2 \log n$ using the Master Theorem.**
   Here $a = 4, b = 2$, so $n^{\log_2 4} = n^2$. Since $f(n) = n^2 \log^1 n = \Theta(n^{\log_2 4} \log^1 n)$, **Case 2** applies with $k = 1$, giving $T(n) = \Theta(n^2 \log^2 n)$.

2. **Why does the Master Theorem fail for $T(n) = 2T(n/2) + n \log n$? Wait—does it?**
   It does *not* fail if you use the generalized Case 2 ($k \ge 0$): $f(n) = \Theta(n \log^1 n) \implies \Theta(n \log^2 n)$. However, it *does* fail for $T(n) = 2T(n/2) + n / \log n$ because $k = -1 < 0$ and the gap between $n/\log n$ and $n$ is not polynomial.

3. **In the substitution method for $T(n) = 2T(n/2) + n$, why does guessing $T(n) \le cn$ work directly without subtracting a lower-order term?**
   $T(n) \le 2(c \cdot n/2) + n = (c + 1)n$, which actually *fails* for $O(n)$! That's because $T(n) = \Theta(n \log n)$, not $O(n)$. You cannot prove a false $O(n)$ bound even by subtracting a constant.

4. **What is the difference between Average-Case Analysis and Amortized Analysis?**
   Average-case analysis assumes a **probability distribution** over inputs (e.g., random pivot in Quicksort), so an adversary could trigger worst-case behavior repeatedly with bad inputs. Amortized analysis makes **no probabilistic assumptions** and guarantees that *any* worst-case sequence of $n$ operations takes at most $n \cdot \hat{c}$ total time.

5. **Why must a dynamic array shrink at $25\%$ capacity rather than $50\%$ capacity to maintain $O(1)$ amortized `append` and `pop`?**
   Shrinking at $50\%$ leaves the array full after halving, so a single `append` immediately triggers a resize back up, and a `pop` triggers a resize back down—causing $\Theta(n)$ work per operation. Shrinking at $25\%$ leaves the array half-full ($s = cap/2$) after resizing, requiring at least $cap/4$ operations before another resize can occur.

6. **How does the Potential Method ensure the amortized total never underestimates the actual total?**
   Because $\sum_{i=1}^n \hat{c}_i = \sum_{i=1}^n c_i + \Phi(D_n) - \Phi(D_0)$. As long as $\Phi(D_n) \ge \Phi(D_0)$ for all $n$ (typically $\Phi(D_0) = 0$ and $\Phi(D_i) \ge 0$), the sum of amortized costs is always an upper bound on the actual total cost.
