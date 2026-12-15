# DBMS: Relational Algebra, Relational Calculus, and ER-to-Relational Mapping

## 1. Relational Algebra Overview & Core Unary Operators
Relational Algebra (RA) is a **procedural query language** that takes one or more relations (tables) as input and produces a new relation as output. Because the output of every operation is a relation, RA is closed under composition and forms the formal algebraic foundation for SQL query execution plans.

### Core Unary Operators
1. **Selection ($\sigma_p(R)$)**: Filters rows (tuples) of relation $R$ that satisfy predicate $p$.
   - Degree (number of columns) remains unchanged; cardinality (number of rows) is $\le |R|$.
   - Predicates may combine comparisons ($=, \neq, <, \le, >, \ge$) with logical connectives ($\land, \lor, \neg$).
   - **Commutativity**: $\sigma_{p_1}(\sigma_{p_2}(R)) = \sigma_{p_2}(\sigma_{p_1}(R)) = \sigma_{p_1 \land p_2}(R)$.
2. **Projection ($\pi_{A_1, A_2, \dots, A_k}(R)$)**: Retains only the specified attributes $A_1, \dots, A_k$ and eliminates duplicate tuples (under pure set semantics).
   - SQL's `SELECT` defaults to multiset (bag) semantics unless `SELECT DISTINCT` is specified.
   - **Non-commutativity**: $\pi_L(\sigma_p(R))$ is only valid if all attributes referenced in predicate $p$ are included in $L$, or if selection is applied before projection.
3. **Rename ($\rho_{S(B_1, \dots, B_n)}(R)$ or $\rho_S(R)$)**: Renames a relation $R$ to $S$ and/or renames its attributes to $B_1, \dots, B_n$. Essential for **self-joins** and resolving attribute-name collisions in binary operations.

```sql
-- Relational Algebra: π_{name, salary}(σ_{dept='Engineering' ∧ salary > 90000}(Employee))
-- Equivalent SQL:
SELECT DISTINCT name, salary
FROM Employee
WHERE dept = 'Engineering' AND salary > 90000;
```

---

## 2. Set Operations & Cartesian Product
Binary set operations require **union-compatibility** (same arity/number of attributes, and corresponding attributes must share compatible domains).

| Operator | Notation | Semantics | Union-Compatible Required? |
| :--- | :--- | :--- | :--- |
| **Union** | $R \cup S$ | Tuples in $R$ or $S$ (duplicates removed) | Yes |
| **Intersection** | $R \cap S$ | Tuples in both $R$ and $S$ ($R - (R - S)$) | Yes |
| **Set Difference** | $R - S$ | Tuples in $R$ but **not** in $S$ | Yes |
| **Cartesian Product** | $R \times S$ | Every pair $(r, s)$ for $r \in R, s \in S$ | No |

- **Cardinality of $R \times S$**: $|R| \times |S|$; **Degree**: $\text{deg}(R) + \text{deg}(S)$.
- **Non-commutativity of Difference**: $R - S \neq S - R$ in general.
- Note that Intersection ($\cap$) is a derived operator because $R \cap S = R - (R - S)$.

---

## 3. Joins & the Division Operator
Joins combine related tuples from two relations into single tuples without computing the full un-filtered Cartesian product in practice.

### Join Variants
1. **Theta Join ($R \bowtie_\theta S$)**: Defined as $\sigma_\theta(R \times S)$, where $\theta$ is an arbitrary join condition.
   - **Equi-Join**: Special case of Theta Join where $\theta$ uses only equality ($=$) comparisons. Both join columns are retained in the result.
2. **Natural Join ($R \bowtie S$)**: Joins $R$ and $S$ on all **common attribute names** using equality, and projects out duplicate columns so each common attribute appears only once.
   - If $R$ and $S$ share no common attributes, $R \bowtie S = R \times S$.
3. **Outer Joins**: Preserve unmatched tuples by padding missing attributes with `NULL`:
   - **Left Outer Join ($R \mathbin{\text{⟕}} S$)**: All tuples from $R$ plus matching tuples from $S$ (unmatched $R$ tuples get `NULL` for $S$'s attributes).
   - **Right Outer Join ($R \mathbin{\text{⟖}} S$)**: All tuples from $S$ plus matching tuples from $R$.
   - **Full Outer Join ($R \mathbin{\text{⟗}} S$)**: Preserves all tuples from both $R$ and $S$.
4. **Semijoin ($R \ltimes_\theta S$)**: $\pi_{\text{attrs}(R)}(R \bowtie_\theta S)$ — returns tuples in $R$ that have at least one match in $S$. Widely used in distributed query optimization to minimize data transfer.

### The Division Operator ($R \div S$)
Division answers **"for all"** (universal quantification) queries. Suppose $R(A, B)$ and $S(B)$ where $B \subseteq \text{attrs}(R)$:
$$R \div S = \{ t[A] \mid t \in R \land \forall s \in S, \langle t[A], s[B] \rangle \in R \}$$
In words: find every $A$-value in $R$ that is paired with **every** $B$-value present in $S$.

**Expressing Division using Basic Operators**:
$$R \div S = \pi_A(R) - \pi_A\big((\pi_A(R) \times S) - R\big)$$
1. $\pi_A(R) \times S$: All *possible* $(A, B)$ pairs that should exist if an $A$ matched every $B$ in $S$.
2. $(\pi_A(R) \times S) - R$: Pairs that are *missing* from $R$.
3. $\pi_A(\dots)$: The $A$-values that failed to match at least one $B$ in $S$ (disqualified).
4. Subtract disqualified $A$-values from all $A$-values $\pi_A(R)$.

```sql
-- Example: Find students (sid) who completed ALL courses in Required(cid)
-- RA: Completed(sid, cid) ÷ Required(cid)
-- SQL translation using double negation (NOT EXISTS):
SELECT DISTINCT c1.sid
FROM Completed c1
WHERE NOT EXISTS (
    SELECT r.cid
    FROM Required r
    WHERE NOT EXISTS (
        SELECT 1
        FROM Completed c2
        WHERE c2.sid = c1.sid AND c2.cid = r.cid
    )
);
```

---

## 4. Tuple Relational Calculus (TRC) & Domain Relational Calculus (DRC)
Unlike Relational Algebra (procedural: *how* to compute), Relational Calculus is **declarative** (*what* to retrieve), based on first-order predicate logic.

### Tuple Relational Calculus (TRC)
Variables range over **tuples** of relations. General form:
$$\{ t \mid P(t) \}$$
where $t$ is a tuple variable and $P(t)$ is a logical formula built from atoms ($t \in R$, $t.A \;\text{op}\; c$, $t.A \;\text{op}\; s.B$), Boolean operators ($\land, \lor, \neg$), and quantifiers ($\exists s \in R, \forall s \in R$).

- **Example (TRC)**: Names of employees in department `'Sales'` earning over 80,000:
  $$\{ t.\text{name} \mid t \in \text{Employee} \land t.\text{dept} = \text{'Sales'} \land t.\text{salary} > 80000 \}$$
- **Example (Universal Quantifier in TRC)**: Students who took all courses in `Required`:
  $$\{ s.\text{sid} \mid s \in \text{Student} \land \forall r \in \text{Required}\; (\exists c \in \text{Completed}\; (c.\text{sid} = s.\text{sid} \land c.\text{cid} = r.\text{cid})) \}$$

### Domain Relational Calculus (DRC)
Variables range over **individual attribute domain values** rather than whole tuples. General form:
$$\{ \langle x_1, x_2, \dots, x_n \rangle \mid P(x_1, \dots, x_n) \}$$
- **Example (DRC)**: Names of employees in `'Sales'` earning over 80,000, given `Employee(eid, name, dept, salary)`:
  $$\{ \langle n \rangle \mid \exists e, d, s\; (\langle e, n, d, s \rangle \in \text{Employee} \land d = \text{'Sales'} \land s > 80000) \}$$

### Safety of Expressions & Codd's Theorem
An unsafe calculus expression can return an infinite set (e.g., $\{ t \mid \neg(t \in R) \}$). A formula is **safe** if every value in its result belongs to the **active domain** $\text{dom}(P)$ (constants appearing in the query or in the database relations referenced).
- **Codd's Theorem**: Relational Algebra, **safe** Tuple Relational Calculus, and **safe** Domain Relational Calculus have **identical expressive power** (termed *relationally complete*). Note that basic RA/TRC/DRC cannot compute transitive closure (graph reachability) or aggregations without extensions.

---

## 5. ER-to-Relational Schema Mapping Rules
Converting an Entity-Relationship (ER) or Enhanced ER (EER) diagram into a relational schema follows a deterministic 7-step algorithm:

| ER Construct | Relational Mapping Rule | Primary Key & Foreign Keys |
| :--- | :--- | :--- |
| **Strong Entity ($E$)** | Create relation $R$ with all simple attributes of $E$. Flatten composite attributes into simple columns. | PK = $E$'s key attribute(s). |
| **Weak Entity ($W$)** | Create relation $R_W$ with all attributes of $W$ **plus** the PK of its identifying strong/owner entity $E$. | PK = $\text{PK}(E) \cup \text{PartialKey}(W)$; FK references $E$ with `ON DELETE CASCADE`. |
| **1:1 Relationship** | Merge into one entity (prefer total-participation side) by adding the other's PK as an FK, **or** merge both entities into one table if both sides are total. | PK = host entity's PK; FK = other entity's PK (add `UNIQUE` constraint). |
| **1:N Relationship** | Add the PK of the **1-side** as an FK to the **N-side** relation. Include any relationship attributes on the N-side. | PK = N-side PK; FK references 1-side (`NOT NULL` if N-side has total participation). |
| **M:N Relationship** | Create a **new junction/bridge relation** $R_{rel}$ containing the PKs of both participating entities plus any relationship attributes. | PK = $(\text{PK}(E_1), \text{PK}(E_2))$; both are FKs to $E_1$ and $E_2$. |
| **Multivalued Attribute ($A$)** | Create a new relation $R_A$ with $\text{PK}(E)$ and attribute $A$. | PK = $(\text{PK}(E), A)$; FK references $E$. |
| **N-ary Relationship ($n \ge 3$)** | Create a new relation $R_{rel}$ containing the PKs of all $n$ participating entities plus relationship attributes. | PK = combination of FKs (unless a 1-cardinality constraint allows omitting one). |

### Mapping ISA (Specialization / Generalization) Hierarchies
Given superclass $C(k, a_1, a_2)$ and subclasses $S_1(b_1)$ and $S_2(b_2)$:
1. **Class-Table Inheritance (ER / Normalized approach)**: Create 3 tables: $C(k, a_1, a_2)$, $S_1(k, b_1)$, $S_2(k, b_2)$ where $k$ in $S_1, S_2$ is both PK and FK to $C$.
   - *Pros*: No `NULL`s, clean normalization, works for overlapping and disjoint. *Cons*: Requires joins to reconstruct full subclass rows.
2. **Concrete-Table Inheritance (Subclass-only tables)**: Create $S_1(k, a_1, a_2, b_1)$ and $S_2(k, a_1, a_2, b_2)$.
   - *Valid only when specialization is **total** and **disjoint**.* *Cons*: Duplicated superclass data if overlapping; querying all $C$ requires `UNION`.
3. **Single-Table Inheritance (All-in-one table)**: Create $C(k, a_1, a_2, b_1, b_2, \text{type})$ with a discriminator column `type`.
   - *Pros*: Zero joins. *Cons*: Many `NULL` values when subclasses have distinct attributes; cannot enforce `NOT NULL` on subclass attributes directly without `CHECK` constraints.

```sql
-- Example: Weak Entity (OrderItem) + M:N (Product-Tag)
CREATE TABLE Orders (
    order_id INT PRIMARY KEY,
    order_date DATE NOT NULL
);

CREATE TABLE OrderItem (
    order_id INT,
    line_no INT, -- Partial key
    qty INT NOT NULL,
    PRIMARY KEY (order_id, line_no),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE
);
```

---

## 6. Study Questions
1. **Why is the Relational Algebra expression $\sigma_p(\pi_L(R))$ not always equivalent to $\pi_L(\sigma_p(R))$?**
   If predicate $p$ references any attribute not present in projection list $L$, $\sigma_p(\pi_L(R))$ is invalid because those attributes were already discarded by $\pi_L$. They are only equivalent when $\text{attrs}(p) \subseteq L$.
2. **How do you express the intersection $R \cap S$ using only the five primitive Relational Algebra operators ($\sigma, \pi, \cup, -, \times$)?**
   $R \cap S = R - (R - S)$.
3. **What is the difference between a Natural Join and an Equi-Join?**
   An Equi-Join matches tuples based on explicit equality predicates and retains both join columns in the output. A Natural Join implicitly equates all identically named attributes and eliminates the duplicate columns.
4. **When is a Relational Calculus query considered "unsafe"?**
   When it can evaluate to an infinite set of tuples (e.g., $\{ t \mid \neg(t \in R) \}$), because the result is not bounded by the active domain of constants in the query and database relations.
5. **In ER-to-Relational mapping, why does a 1:N relationship place the foreign key on the N-side rather than the 1-side?**
   Placing an FK on the 1-side would require storing multiple foreign keys (a multivalued attribute) in a single row, violating First Normal Form (1NF). Placing the 1-side's PK on the N-side stores a single atomic value per row.
6. **Which ISA mapping strategy should be avoided if the specialization is overlapping (an entity can belong to multiple subclasses)?**
   Concrete-Table Inheritance (subclass-only tables), because an entity belonging to two subclasses would have its superclass attributes duplicated across both tables, risking update anomalies.
