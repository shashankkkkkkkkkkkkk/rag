# DBMS: Exam & Interview Master Reference (20+ Worked Problems)

This reference compiles 22 classic university exam and senior backend/database engineering interview problems with full step-by-step solutions across SQL, normalization, transactions, indexing, and query optimization.

---

## 1. Advanced SQL Query Problems

### Problem 1: Second Highest Salary per Department (Handling Ties & Empty Cases)
**Schema**: `Employee(emp_id, name, dept_id, salary)`
**Task**: Return each `dept_id` and its second-highest *distinct* salary (`NULL` if the department has fewer than 2 distinct salaries).

**Solution**:
```sql
WITH Ranked AS (
    SELECT
        dept_id,
        salary,
        DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
    FROM Employee
)
SELECT
    d.dept_id,
    MAX(CASE WHEN r.rnk = 2 THEN r.salary END) AS second_highest_salary
FROM (SELECT DISTINCT dept_id FROM Employee) d
LEFT JOIN Ranked r ON d.dept_id = r.dept_id
GROUP BY d.dept_id;
```
*Key Insight*: `DENSE_RANK()` handles ties correctly (two employees earning 100k are both rank 1; the next is rank 2), and `LEFT JOIN` ensures departments with only one distinct salary still appear with `NULL`.

### Problem 2: Find Consecutive Login Streaks (Gaps and Islands)
**Schema**: `Logins(user_id, login_date)` (assume at most one row per user per day).
**Task**: Find all `user_id`s who logged in for at least 3 consecutive days.

**Solution**:
```sql
WITH Islands AS (
    SELECT
        user_id,
        login_date,
        DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (
            PARTITION BY user_id ORDER BY login_date
        ) DAY) AS grp
    FROM Logins
)
SELECT DISTINCT user_id
FROM Islands
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;
```
*Key Insight*: Subtracting a sequential integer (`ROW_NUMBER`) from consecutive dates yields a constant anchor date (`grp`) for every unbroken streak.

### Problem 3: Relational Division in SQL (All Required Skills)
**Schema**: `CandidateSkill(cid, skill)`, `RequiredSkill(skill)`
**Task**: Find candidates (`cid`) who possess **every** skill in `RequiredSkill`.

**Solution**:
```sql
SELECT cs.cid
FROM CandidateSkill cs
JOIN RequiredSkill rs ON cs.skill = rs.skill
GROUP BY cs.cid
HAVING COUNT(DISTINCT cs.skill) = (SELECT COUNT(*) FROM RequiredSkill);
```
*Alternative (`NOT EXISTS`)*: Works even when `RequiredSkill` is empty (returns all candidates) if you also select from a `Candidate` table.

### Problem 4: Running Total & 7-Day Moving Average
**Schema**: `DailySales(sale_date, amount)`
**Task**: Compute cumulative revenue and the 7-day trailing moving average per date.

**Solution**:
```sql
SELECT
    sale_date,
    amount,
    SUM(amount) OVER (ORDER BY sale_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
    AVG(amount) OVER (ORDER BY sale_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS moving_avg_7d
FROM DailySales;
```

### Problem 5: Detecting Overlapping Intervals
**Schema**: `Bookings(room_id, start_dt, end_dt)`
**Task**: Find all pairs of overlapping bookings for the same room (`start_dt < other.end_dt AND end_dt > other.start_dt`).

**Solution**:
```sql
SELECT b1.room_id, b1.start_dt, b1.end_dt, b2.start_dt, b2.end_dt
FROM Bookings b1
JOIN Bookings b2
  ON b1.room_id = b2.room_id
 AND b1.start_dt < b2.end_dt
 AND b1.end_dt > b2.start_dt
 AND (b1.start_dt, b1.end_dt) < (b2.start_dt, b2.end_dt); -- avoids self & duplicate pairs
```

---

## 2. Normalization & Functional Dependency Proofs

### Problem 6: Candidate Keys & Highest Normal Form
**Given**: $R(A, B, C, D, E)$ with FDs $F = \{A \to B,\; BC \to D,\; D \to E,\; E \to A\}$.
1. **Find all candidate keys**:
   - $C$ never appears on the RHS $\implies$ $C$ must be in every candidate key.
   - $(AC)^+ = \{A, B, C, D, E\} = R \implies AC$ is a candidate key.
   - Since $E \to A$, $(EC)^+ = \{E, A, B, C, D\} = R \implies EC$ is a candidate key.
   - Since $D \to E$, $(DC)^+ = \{D, E, A, B, C\} = R \implies DC$ is a candidate key.
   - Since $BC \to D$, $(BC)^+ = \{B, C, D, E, A\} = R \implies BC$ is a candidate key.
   - **Candidate Keys**: $AC, BC, DC, EC$.
   - **Prime Attributes**: $\{A, B, C, D, E\}$ (all attributes are prime!).
2. **Highest Normal Form**:
   - **3NF?** Yes! Because every attribute in $R$ is prime, the RHS of every FD is a prime attribute, so 3NF is automatically satisfied.
   - **BCNF?** No! $A \to B$, $D \to E$, $E \to A$ all have LHS that are not superkeys. Thus, highest normal form is **3NF**.

### Problem 7: Canonical (Minimal) Cover
**Given**: $F = \{A \to BC,\; B \to C,\; A \to B,\; AB \to C\}$.
1. **Singleton RHS**: $\{A \to B, A \to C, B \to C, AB \to C\}$.
2. **Remove extraneous LHS attributes**: In $AB \to C$, check $A^+ = \{A, B, C\}$ without $AB \to C$? Wait: $A \to B$ and $B \to C$ already give $C \in A^+$, so $B$ is extraneous in $AB \to C$ (leaving $A \to C$).
3. **Remove redundant FDs**:
   - Duplicate $A \to C$ removed.
   - Is $A \to C$ redundant given $\{A \to B, B \to C\}$? $(A)^+_{\text{without } A \to C} = \{A, B, C\}$, so **yes**, drop $A \to C$!
   - **Canonical Cover**: $F_c = \{A \to B,\; B \to C\}$.

### Problem 8: Lossless-Join & Dependency Preservation Check
**Given**: $R(A, B, C, D)$ with $F = \{A \to B,\; B \to C,\; C \to D,\; D \to A\}$ decomposed into $R_1(A, B), R_2(B, C), R_3(C, D)$.
- **Lossless?**
  - $R_1 \cap R_2 = B$, and $B \to C$ (superkey of $R_2$) $\implies R_1 \bowtie R_2 = R_{12}(A, B, C)$ is lossless.
  - $R_{12} \cap R_3 = C$, and $C \to D$ (superkey of $R_3$) $\implies$ overall decomposition is **lossless**.
- **Dependency-Preserving?**
  - $A \to B$ is in $R_1$, $B \to C$ is in $R_2$, $C \to D$ is in $R_3$.
  - What about $D \to A$? Using $F' = \{A \to B, B \to C, C \to D\}$, $(D)^+_{F'} = \{D\}$ — $A$ is **not** implied! Therefore, $D \to A$ is **lost** (not dependency-preserving).

### Problem 9: BCNF Decomposition Algorithm
**Given**: $R(A, B, C, D)$ with $F = \{AB \to C,\; C \to D,\; D \to A\}$.
1. Candidate keys: $AB, BC, BD$.
2. $C \to D$ violates BCNF ($C$ is not a superkey). Decompose into:
   - $R_1(C, D)$ with $C \to D$ (key $C$, in **BCNF**).
   - $R_2(A, B, C)$ with $AB \to C$ and $C \to A$ (projected from $C \to D \to A$).
3. In $R_2(A, B, C)$, $C \to A$ violates BCNF. Decompose $R_2$ into:
   - $R_{2a}(C, A)$ with $C \to A$ (**BCNF**).
   - $R_{2b}(C, B)$ (all-key $CB$, **BCNF**).
4. **Final BCNF Schema**: $R_1(C, D), R_{2a}(C, A), R_{2b}(C, B)$.

---

## 3. Transactions, Serializability & Isolation Anomalies

### Problem 10: Conflict Serializability Precedence Graph
**Schedule $S$**: $r_1(X);\; r_2(Z);\; r_1(Z);\; r_3(X);\; r_3(Y);\; w_1(X);\; w_3(Y);\; r_2(Y);\; w_2(Z);\; w_2(Y)$
**Find conflicts** (different transactions, same item, at least one write):
- On $X$: $r_1(X) \to w_1(X)$ (same tx); $r_3(X) \to w_1(X) \implies T_3 \to T_1$.
- On $Z$: $r_2(Z) \to w_2(Z)$ (same tx); $r_1(Z) \to w_2(Z) \implies T_1 \to T_2$.
- On $Y$: $r_3(Y) \to w_2(Y) \implies T_3 \to T_2$; $w_3(Y) \to r_2(Y) \implies T_3 \to T_2$; $w_3(Y) \to w_2(Y) \implies T_3 \to T_2$.
**Precedence Graph Edges**: $T_3 \to T_1$, $T_1 \to T_2$, $T_3 \to T_2$.
- **Cycle?** No! It is a DAG.
- **Equivalent Serial Order**: $T_3 \to T_1 \to T_2$.

### Problem 11: Non-Conflict-Serializable Cycle
**Schedule $S'$**: $r_1(X);\; w_2(X);\; w_1(X)$
- $r_1(X) \to w_2(X) \implies T_1 \to T_2$.
- $w_2(X) \to w_1(X) \implies T_2 \to T_1$.
- Cycle $T_1 \leftrightarrow T_2 \implies$ **Not conflict serializable**. (Also has a lost update / dirty overwrite).

### Problem 12: Write Skew Under Snapshot Isolation
**Scenario**: Doctors on-call table `OnCall(doc_id, on_call)`. Invariant: at least 1 doctor must be on call. Currently Alice and Bob are both `on_call = true`.
- $T_1$ (Alice) begins Snapshot Isolation, reads `COUNT(*) WHERE on_call = true` (= 2), updates Alice to `false`.
- $T_2$ (Bob) begins Snapshot Isolation, reads `COUNT(*) WHERE on_call = true` (= 2), updates Bob to `false`.
- Both $T_1$ and $T_2$ commit! **Write sets are disjoint** (Alice's row vs. Bob's row), so Snapshot Isolation's First-Committer-Wins rule does not abort either, leaving **0 doctors on call**.
- **Fixes**: Use `SERIALIZABLE` isolation (SSI in PostgreSQL detects the rw-antidependency cycle), or lock a shared parent row with `SELECT ... FOR UPDATE`.

### Problem 13: Recoverability & Cascadeless Schedules
**Schedule**: $w_1(X);\; r_2(X);\; w_2(X);\; c_2;\; a_1$
- $T_2$ reads $X$ written by uncommitted $T_1$ and commits ($c_2$) **before** $T_1$ aborts ($a_1$).
- **Recoverable?** **No!** Because $T_2$ already committed, we cannot undo its effects when $T_1$ aborts.
- **Cascadeless Rule**: A transaction may only read data written by **already-committed** transactions (automatically guarantees recoverability and prevents cascading aborts).

### Problem 14: Strict 2PL vs. Deadlock
**Why does Strict 2PL prevent cascading aborts, and can it still deadlock?**
- Strict 2PL holds all **exclusive (X) locks** until commit/abort, so no other transaction can read uncommitted writes (preventing dirty reads and cascading aborts).
- **Deadlock**: Yes, e.g., $T_1$ holds `S(A)` and requests `X(A)` while $T_2$ holds `S(A)` and requests `X(A)` (lock upgrade deadlock), or $T_1$ holds `X(A)`→wants `X(B)` while $T_2$ holds `X(B)`→wants `X(A)`. Resolved via wait-for graph cycle detection or lock timeouts.

---

## 4. Storage, Indexing & B+ Tree Math

### Problem 15: B+ Tree Order Calculation
**Given**: Page size = 4,096 bytes, search key = 12 bytes, page pointer = 8 bytes, record pointer (RID) = 10 bytes.
1. **Internal Node Order ($p$, max children)**:
   - Each key + child pointer = $12 + 8 = 20$ bytes, plus 1 extra child pointer (8 bytes):
   - $(p - 1) \cdot 12 + p \cdot 8 \le 4096 \implies 20p \le 4108 \implies p = \mathbf{205}$ children (max 204 keys).
2. **Leaf Node Capacity ($n$, max entries)**:
   - Each entry = key + RID = $12 + 10 = 22$ bytes, plus 1 sibling pointer (8 bytes):
   - $22n + 8 \le 4096 \implies 22n \le 4088 \implies n = \mathbf{185}$ entries.

### Problem 16: Maximum Tuples in a Height-3 B+ Tree
Using Problem 15 ($p = 205$, leaf $n = 185$), a 3-level B+ tree (root at level 1, internal at level 2, leaves at level 3):
- Max leaves = $205 \times 205 = 42,025$ leaf pages.
- Max records = $42,025 \times 185 = \mathbf{7,774,625}$ records (all reachable in **3 page reads**!).

### Problem 17: Clustered vs. Unclustered Index Range Scan Cost
**Given**: 1,000,000 rows, 100 rows/page (10,000 pages). Query returns 5,000 rows (0.5% selectivity).
- **Clustered B+ Tree**: 5,000 rows occupy $5,000 / 100 = 50$ contiguous leaf pages. Cost $\approx 3\text{ (tree)} + 50 = \mathbf{53\text{ I/Os}}$.
- **Unclustered B+ Tree**: 5,000 rows are scattered across ~5,000 random heap pages! Cost $\approx 3 + 50\text{ (leaf)} + 5,000 = \mathbf{5,053\text{ I/Os}}$ (nearly half the table's sequential scan cost, which is why optimizers often switch to sequential scan above ~5–15% selectivity for unclustered indexes).

### Problem 18: Composite Index Leftmost Prefix Rule
**Given**: `CREATE INDEX idx ON Orders(customer_id, status, order_date);`
- `WHERE customer_id = 42 AND status = 'PAID'` → **Uses index** (leading prefix).
- `WHERE customer_id = 42 AND order_date > '2025-01-01'` → **Uses index** only on `customer_id` (range/gap stops `order_date` from being used as a seek, though it can filter in-index).
- `WHERE status = 'PAID'` → **Cannot seek** (skips `customer_id`, unless DBMS uses an index skip scan).

---

## 5. Query Optimization & Distributed Systems Problems

### Problem 19: Join Size Estimation
**Given**: $R(A, B)$ with $N_R = 10,000$, $V(B, R) = 500$; $S(B, C)$ with $N_S = 20,000$, $V(B, S) = 1,000$.
**Estimated $|R \bowtie_B S|$**:
$$\frac{N_R \times N_S}{\max(V(B, R), V(B, S))} = \frac{10,000 \times 20,000}{\max(500, 1,000)} = \frac{200,000,000}{1,000} = \mathbf{200,000\text{ rows}}.$$

### Problem 20: Block Nested Loop Join Buffer Sizing
**Given**: $B_R = 800$ pages, $B_S = 2,000$ pages, buffer pool $M = 102$ pages.
- Choose smaller relation ($R$) as outer:
- $\text{Cost} = 800 + \lceil 800 / (102 - 2) \rceil \times 2,000 = 800 + 8 \times 2,000 = \mathbf{16,800\text{ I/Os}}$.

### Problem 21: ARIES Recovery Crash Scenario
**Given**: `CL` (Checkpoint) → `T1: write P1` → `T2: write P2` → `T1: commit` → `T3: write P3` → **CRASH** (before `T2` or `T3` commit).
- **Analysis Phase**: Determines `T1` committed (winner); `T2` and `T3` are active at crash (losers).
- **Redo Phase** (*Repeating History*): Replays **all** logged updates (`P1, P2, P3`) whose `pageLSN < logLSN` — even `T2` and `T3`!
- **Undo Phase**: Walks backward undoing `T3` (`P3`) and `T2` (`P2`), writing **CLRs (Compensation Log Records)** so a second crash during recovery never repeats the same undo.

### Problem 22: Two-Phase Commit (2PC) Blocking Scenario
**Question**: When does 2PC block, and how does Raft-replicated 2PC solve it?
- In classic 2PC, if a participant votes **YES** (enters *prepared/uncertain* state) and the **coordinator crashes** before sending `COMMIT` or `ABORT`, the participant must hold locks and **block** indefinitely until the coordinator recovers.
- **Solution (Spanner / CockroachDB)**: Replicate both the coordinator's and participants' transaction states via **Raft** consensus groups. If the coordinator node dies, its Raft group elects a new leader in milliseconds and completes the 2PC decision without blocking.

---

## 6. Study Questions
1. **Why does `COUNT(DISTINCT skill)` in a `HAVING` clause work for relational division in SQL?**
   After inner-joining with `RequiredSkill`, each candidate group only contains distinct skills that are in the required set; if that count equals the total number of required skills, the candidate has all of them.
2. **If every attribute of a relation $R$ is prime, what normal form is $R$ guaranteed to satisfy?**
   At least **3NF**, because the 3NF condition allows $X \to A$ whenever $A$ is a prime attribute (even if $X$ is not a superkey).
3. **Why is Snapshot Isolation vulnerable to Write Skew even though it prevents Dirty Reads, Non-Repeatable Reads, and Lost Updates?**
   Snapshot Isolation only checks for **write-write** conflicts on the *same* row. Write Skew occurs when two concurrent transactions read an overlapping set of rows and modify *disjoint* rows, breaking a cross-row invariant.
4. **In Problem 17, why does an unclustered index become worse than a sequential scan at ~10% selectivity?**
   Each matching row in an unclustered index may reside on a different heap page, causing random I/Os that can exceed the total number of pages in the table (whereas a sequential scan reads each page once sequentially).
5. **During ARIES recovery, why does the Redo phase replay updates from loser transactions that will immediately be undone in the Undo phase?**
   Repeating history restores the database to the exact physical page state at the moment of the crash, ensuring that subsequent Undo operations and CLR logging apply cleanly without structural inconsistencies (e.g., B+ tree splits).
