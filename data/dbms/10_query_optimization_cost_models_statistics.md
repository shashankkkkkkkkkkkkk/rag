# DBMS: Query Optimization, Cost Models, and Statistics

## 1. Query Processing Pipeline & Equivalence Rules
When a SQL query arrives at the DBMS, it passes through:
1. **Parser & Translator**: Converts SQL into an internal Relational Algebra (RA) expression tree (logical plan).
2. **Logical Optimizer (Rewriter)**: Applies algebraic equivalence rules to produce cheaper logical plans without changing the result.
3. **Physical Optimizer (Cost-Based)**: Assigns physical operators (e.g., Hash Join vs. Index Nested Loop Join), consults catalog statistics, and picks the lowest-cost plan using dynamic programming.

### Core Relational Algebra Equivalence Rules
1. **Cascade of Selection**: $\sigma_{p_1 \land p_2}(R) \equiv \sigma_{p_1}(\sigma_{p_2}(R))$.
2. **Commutativity of Selection**: $\sigma_{p_1}(\sigma_{p_2}(R)) \equiv \sigma_{p_2}(\sigma_{p_1}(R))$.
3. **Cascade of Projection**: $\pi_{L_1}(\pi_{L_2}(R)) \equiv \pi_{L_1}(R)$ if $L_1 \subseteq L_2$.
4. **Pushing Selection Down (Selection Pushdown)**:
   - If predicate $p$ only references attributes of $R$: $\sigma_p(R \bowtie S) \equiv \sigma_p(R) \bowtie S$.
   - If $p = p_R \land p_S$ where $p_R$ uses only $R$ and $p_S$ uses only $S$: $\sigma_{p_R \land p_S}(R \bowtie S) \equiv \sigma_{p_R}(R) \bowtie \sigma_{p_S}(S)$.
   - **Why it matters**: Filtering rows *before* a join dramatically shrinks intermediate tuple counts and I/O.
5. **Pushing Projection Down**:
   - $\pi_L(R \bowtie_\theta S) \equiv \pi_L\big(\pi_{L_R \cup J_R}(R) \bowtie_\theta \pi_{L_S \cup J_S}(S)\big)$, where $J_R, J_S$ are attributes needed for join condition $\theta$.
   - **Why it matters**: Narrower tuples allow more rows to fit per disk page, reducing memory and spill I/O.
6. **Join Associativity & Commutativity**:
   - $R \bowtie S \equiv S \bowtie R$ (choose smaller relation as build/outer input).
   - $(R \bowtie S) \bowtie T \equiv R \bowtie (S \bowtie T)$ (avoid huge intermediate results).

```
Unoptimized Tree:                    Optimized Tree (Pushdown):
      π_{name, title}                      π_{name, title}
            |                                    |
     σ_{dept='CS' ∧ yr=2025}               ⋈_{eid=eid}
            |                              /         \
       ⋈_{eid=eid}                π_{eid,name}      π_{eid,title}
       /         \                     |                 |
   Employee    Project           σ_{dept='CS'}      σ_{yr=2025}
                                       |                 |
                                   Employee           Project
```

---

## 2. Join Ordering & System R (Selinger) Dynamic Programming
For $n$ relations, the number of join orders grows super-exponentially:
- **Left-deep trees** only: $n!$ orders (e.g., $((R_1 \bowtie R_2) \bowtie R_3) \bowtie R_4$).
- **Bushy trees** (all parenthesizations): $\frac{(2n-2)!}{(n-1)!}$ plans.

Most traditional optimizers (starting with **IBM System R**, 1979) restrict the search space to **left-deep join trees** because:
1. The right-hand (inner) input is always a base relation, allowing index nested loop joins on base-table indexes.
2. Intermediate results on the left can be **pipelined** directly into the next join without materializing them to disk.

### Selinger's Dynamic Programming Algorithm
- **Pass 1 ($k = 1$)**: For each single relation $R_i$, find the cheapest access path (sequential scan vs. index scan) for each **interesting order** (sort order useful for `ORDER BY`, `GROUP BY`, or a later Sort-Merge Join) plus the unordered minimum.
- **Pass $k$ ($k = 2 \dots n$)**: For every $k$-subset $S$ of relations, consider joining $(S - \{R_j\}) \bowtie R_j$ for each $R_j \in S$:
  - Prune suboptimal plans for the same subset $S$ **unless** a slightly costlier plan produces a useful **interesting order** that avoids a future `Sort` operator.
- **Complexity**: $O(n \cdot 2^n)$ subsets instead of $O(n!)$, making $n \le 12$–$15$ fast to optimize. Beyond ~15 tables, DBMSs fall back to greedy heuristics or genetic algorithms (e.g., PostgreSQL GEQO).

---

## 3. Statistics, Histograms, and Selectivity Estimation
Cost-based optimizers estimate the **selectivity** $sel(p) \in [0, 1]$ (fraction of rows satisfying predicate $p$) and **cardinality** $|R| \times sel(p)$ using catalog metadata:
- $N_R$: Number of tuples in $R$.
- $B_R$: Number of disk pages (blocks) occupied by $R$.
- $V(A, R)$: Number of distinct values (`NDV`) of attribute $A$ in $R$.
- $\min(A), \max(A)$: Domain bounds of $A$.

### Standard Selectivity Formulas (Uniformity & Independence Assumptions)
1. **Equality ($A = c$)**: $sel = \frac{1}{V(A, R)}$ (expected rows: $\frac{N_R}{V(A, R)}$).
2. **Range ($A > c$)**: $sel = \frac{\max(A) - c}{\max(A) - \min(A)}$.
3. **Conjunction ($p_1 \land p_2$)**: $sel = sel(p_1) \times sel(p_2)$ (assumes **attribute independence**, which often underestimates correlated columns like `make='Honda' AND model='Civic'`).
4. **Disjunction ($p_1 \lor p_2$)**: $sel = sel(p_1) + sel(p_2) - sel(p_1) \cdot sel(p_2) = 1 - (1 - sel(p_1))(1 - sel(p_2))$.
5. **Join ($R \bowtie_{R.A = S.B} S$)**:
   $$\text{Expected Size} = \frac{N_R \times N_S}{\max\big(V(A, R),\, V(B, S)\big)}$$

### Histograms for Skewed Data
Real-world data is rarely uniform. DBMSs store **histograms** in system catalogs (`pg_statistic` in PostgreSQL, `mysql.column_stats` in MySQL):
- **Equi-Width Histogram**: Divides the value range $[\min, \max]$ into $k$ buckets of equal width; stores row count per bucket. Poor when values cluster heavily in one narrow range.
- **Equi-Depth (Equi-Height) Histogram**: Adjusts bucket boundaries so each bucket contains roughly $\frac{N_R}{k}$ rows. Captures skew accurately and is the standard default in modern DBMSs.
- **Most Common Values (MCV) Lists**: Stores exact frequencies for the top-$m$ skewed values (e.g., `status = 'COMPLETED'` accounting for 92% of rows) separately from the equi-depth histogram of remaining values.

---

## 4. Physical Join Algorithms & I/O Cost Formulas
Let $R$ be the outer relation ($B_R$ pages, $N_R$ tuples) and $S$ be the inner relation ($B_S$ pages, $N_S$ tuples). Let $M$ be the number of available buffer pool pages in RAM. Costs below count **disk page I/Os** (ignoring output write cost, which is identical across all join algorithms).

### 1. Simple (Tuple) Nested Loop Join (NLJ)
For every tuple in $R$, scan all pages of $S$:
$$\text{Cost} = B_R + N_R \cdot B_S$$
- Extremely slow unless $R$ has very few tuples.

### 2. Block Nested Loop Join (BNLJ)
Read $R$ in chunks of $M - 2$ pages (leaving 1 page for scanning $S$ and 1 page for output):
$$\text{Cost} = B_R + \left\lceil \frac{B_R}{M - 2} \right\rceil \cdot B_S$$
- **Rule of thumb**: Always place the **smaller** relation ($B_R < B_S$) as the outer relation $R$ to minimize $\lceil B_R / (M-2) \rceil$.
- If $B_R \le M - 2$, the entire outer table fits in RAM and cost drops to $B_R + B_S$.

### 3. Index Nested Loop Join (INLJ)
Requires an index on $S$'s join key. For each tuple in $R$, probe $S$'s index (cost $C_{\text{probe}}$):
$$\text{Cost} = B_R + N_R \cdot C_{\text{probe}}$$
- For a B+ tree of height $h$: $C_{\text{probe}} \approx h + 1$ (if unclustered) or $\approx h + \text{matching pages}$ (if clustered).
- For a Hash Index: $C_{\text{probe}} \approx 1.2$ I/Os.
- **Best when**: $R$ is small (e.g., after a selective `WHERE` filter) and $S$ is large with an index on the join column.

### 4. Sort-Merge Join (SMJ)
1. Sort $R$ and $S$ on the join key using external merge sort: $\text{Sort}(R) + \text{Sort}(S) \approx 2 B_R (1 + \lceil \log_{M-1}(B_R / M) \rceil) + 2 B_S (1 + \lceil \log_{M-1}(B_S / M) \rceil)$ (often just $4(B_R + B_S)$ for 2-pass sort when $M > \sqrt{\max(B_R, B_S)}$).
2. Merge sorted streams in 1 pass: $B_R + B_S$ (assuming no huge key-duplicate skew).
- **Total Cost (already sorted)**: $B_R + B_S$.
- **Total Cost (unsorted, 2-pass)**: $3(B_R + B_S)$ if the final merge of sorting is combined with the join!
- **Best when**: Inputs are already sorted (e.g., from B+ tree scans), or output is needed in sorted order (`ORDER BY`).

### 5. Grace Hash Join (GHJ)
Used for **equi-joins** when neither input fits in memory:
1. **Partition Phase**: Hash $R$ and $S$ using hash function $h_1$ into $k \le M - 1$ disk partitions ($B_R + B_S$ reads + $B_R + B_S$ writes = $2(B_R + B_S)$).
2. **Build & Probe Phase**: For each partition $i$, load $R_i$ into an in-memory hash table using $h_2$ (requires $|R_i| \le M - 2$) and stream $S_i$ to probe ($B_R + B_S$ reads).
- **Total Cost**: $3(B_R + B_S)$ (provided $M > \sqrt{f \cdot \min(B_R, B_S)}$, where $f \approx 1.2$ is hash-table overhead).
- **Recursive Partitioning**: Needed if a partition $R_i$ exceeds $M - 2$ pages due to data skew.

| Algorithm | I/O Cost (Typical) | Memory Requirement | Join Predicates Supported | Produces Sorted Output? |
| :--- | :--- | :--- | :--- | :--- |
| **Block NLJ** | $B_R + \lceil \frac{B_R}{M-2} \rceil B_S$ | $O(1)$ min (3 pages) | Any ($\theta$-join, $=$, $<$, `LIKE`) | No |
| **Index NLJ** | $B_R + N_R \cdot C_{\text{probe}}$ | $O(1)$ | Equi-join / Range (B+ tree) | Order of $R$ |
| **Sort-Merge** | $3(B_R + B_S)$ (2-pass) | $M > \sqrt{\max(B_R, B_S)}$ | Equi-join | **Yes** |
| **Grace Hash** | $3(B_R + B_S)$ | $M > \sqrt{f \cdot \min(B_R, B_S)}$ | Equi-join only | No |

---

## 5. Worked Cost Calculation Example
Suppose $B_R = 1,000$ pages ($N_R = 10,000$ tuples), $B_S = 500$ pages ($N_S = 5,000$ tuples), and buffer pool $M = 102$ pages:
1. **BNLJ ($R$ outer)**: $1000 + \lceil 1000 / 100 \rceil \cdot 500 = 1000 + 10 \cdot 500 = \mathbf{6,000\text{ I/Os}}$.
2. **BNLJ ($S$ outer — better!)**: $500 + \lceil 500 / 100 \rceil \cdot 1000 = 500 + 5 \cdot 1000 = \mathbf{5,500\text{ I/Os}}$.
3. **Grace Hash Join**: Since $\sqrt{1.2 \cdot 500} \approx 24.5 < 102$, 2-pass GHJ succeeds in $3(1000 + 500) = \mathbf{4,500\text{ I/Os}}$.
4. **Index NLJ ($R$ outer, B+ tree on $S$ with $h=2$, unclustered $C_{\text{probe}}=3$)**: $1000 + 10000 \cdot 3 = 31,000$ I/Os — terrible without a selective filter on $R$!

---

## 6. Study Questions
1. **Why do query optimizers push selection ($\sigma$) and projection ($\pi$) operators down below joins?**
   Pushing selections reduces the number of rows entering the join, and pushing projections reduces the width (bytes per tuple) so more tuples fit per page. Both shrink intermediate I/O and memory usage.
2. **What is an "interesting order" in Selinger's dynamic programming optimizer?**
   A sort order produced by a subplan (e.g., via an index scan or Sort-Merge Join) that matches a downstream `ORDER BY`, `GROUP BY`, or merge join key. The optimizer retains the cheapest plan for each interesting order so it does not prematurely prune a plan that avoids a costly sort later.
3. **Why does the independence assumption $sel(p_1 \land p_2) = sel(p_1) \times sel(p_2)$ fail on correlated columns?**
   If two columns are strongly correlated (e.g., `city = 'Seattle'` and `state = 'WA'`), multiplying their individual selectivities drastically underestimates the true row count, which can trick the optimizer into choosing an Index Nested Loop Join when a Hash Join is far faster.
4. **How does an equi-depth histogram improve over an equi-width histogram?**
   An equi-depth histogram varies bucket widths so each bucket holds an equal number of rows, giving finer resolution where data is densely skewed and avoiding empty or overloaded buckets.
5. **When does Grace Hash Join outperform Sort-Merge Join, and vice versa?**
   Grace Hash Join only needs memory proportional to the *smaller* relation ($\sqrt{f \cdot B_{\text{small}}}$) and avoids sorting, making it faster for large unsorted equi-joins. Sort-Merge Join is preferred when inputs are already sorted, when the join condition is a range or inequality, or when the query requires sorted output.
