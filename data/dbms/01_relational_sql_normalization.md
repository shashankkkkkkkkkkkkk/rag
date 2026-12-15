# DBMS: Relational Model, ER Modeling, SQL, and Normalization

## 1. Database Management System (DBMS) Overview
A **DBMS** is software that stores, retrieves, and manages structured data while enforcing consistency, security, and concurrency. Examples include PostgreSQL, MySQL, Oracle, SQL Server, and SQLite.

### DBMS vs File System
- **Redundancy & Inconsistency**: DBMS minimizes duplication through normalization.
- **Concurrency Control**: Safely handles simultaneous multi-user access.
- **Atomicity & Recovery**: Ensures partial failures do not corrupt data.
- **Data Independence**: Logical and physical schemas can evolve independently (Three-Schema Architecture: External, Conceptual, Internal).

---

## 2. Entity-Relationship (ER) Model & Relational Model
### ER Model Concepts
- **Entity**: Real-world object (Strong entity has its own primary key; Weak entity depends on an owner entity).
- **Attributes**: Simple vs Composite, Single-valued vs Multi-valued, Derived.
- **Relationships**: Cardinality ratios (`1:1`, `1:N`, `M:N`) and participation constraints (total vs partial).

### Relational Keys
- **Super Key**: Any set of attributes that uniquely identifies a tuple (row).
- **Candidate Key**: Minimal super key (no redundant attributes).
- **Primary Key**: Chosen candidate key (`NOT NULL` and `UNIQUE`).
- **Alternate Key**: Candidate keys not chosen as primary key.
- **Foreign Key**: Attribute referencing the primary/unique key of another relation, enforcing **referential integrity**.

---

## 3. SQL (Structured Query Language)
### SQL Command Categories
- **DDL (Data Definition Language)**: `CREATE`, `ALTER`, `DROP`, `TRUNCATE` (auto-committed schema operations).
- **DML (Data Manipulation Language)**: `SELECT`, `INSERT`, `UPDATE`, `DELETE`.
- **DCL (Data Control Language)**: `GRANT`, `REVOKE`.
- **TCL (Transaction Control Language)**: `COMMIT`, `ROLLBACK`, `SAVEPOINT`.

### Joins
- **`INNER JOIN`**: Returns rows with matching keys in both tables.
- **`LEFT (OUTER) JOIN`**: All rows from the left table + matching rows from the right (`NULL` if no match).
- **`RIGHT (OUTER) JOIN`**: All rows from the right table + matching from the left.
- **`FULL OUTER JOIN`**: All rows from both tables.
- **`CROSS JOIN`**: Cartesian product ($m \times n$ rows).

### Aggregation & Filtering
- **`WHERE`** filters individual rows *before* grouping.
- **`GROUP BY`** groups rows sharing column values.
- **`HAVING`** filters aggregated groups *after* `GROUP BY`.
- **Execution Order**: `FROM` -> `JOIN` -> `WHERE` -> `GROUP BY` -> `HAVING` -> `SELECT` -> `DISTINCT` -> `ORDER BY` -> `LIMIT`.

---

## 4. Normalization and Functional Dependencies
Normalization decomposes relations to eliminate **insertion, update, and deletion anomalies**.

### Normal Forms
1. **1NF (First Normal Form)**: All attribute values are atomic (no repeating groups or multi-valued attributes).
2. **2NF (Second Normal Form)**: In 1NF + **no partial dependency** (no non-prime attribute depends on a proper subset of a candidate key).
3. **3NF (Third Normal Form)**: In 2NF + **no transitive dependency** of non-prime attributes on a candidate key (for every $X \to A$, either $X$ is a super key or $A$ is a prime attribute).
4. **BCNF (Boyce-Codd Normal Form)**: For every non-trivial functional dependency $X \to Y$, **$X$ must be a super key**. Strictly stronger than 3NF.
5. **4NF**: Eliminates multi-valued dependencies ($X \twoheadrightarrow Y$).

### Denormalization
Intentionally introducing controlled redundancy (e.g., pre-joined tables or summary columns) to speed up read-heavy analytical queries at the expense of write complexity.

---

## 5. Study Questions
1. **What is the difference between `DELETE`, `TRUNCATE`, and `DROP`?**
   `DELETE` (DML) removes specific rows with `WHERE` and can be rolled back; `TRUNCATE` (DDL) quickly removes all rows by deallocating data pages; `DROP` (DDL) removes the entire table structure and data.
2. **How does BCNF differ from 3NF?**
   3NF allows $X \to A$ if $A$ is a prime attribute even when $X$ is not a super key; BCNF requires the determinant $X$ to be a super key for all non-trivial functional dependencies.
