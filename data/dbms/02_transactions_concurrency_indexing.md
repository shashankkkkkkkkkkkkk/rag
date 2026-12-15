# DBMS: Transactions, ACID, Concurrency Control, and Indexing

## 1. Transactions and ACID Properties
A **transaction** is a logical unit of work consisting of one or more database operations.

### ACID Properties
1. **Atomicity**: "All or nothing" — either all operations commit, or all are rolled back (managed by recovery/undo logs).
2. **Consistency**: A transaction brings the database from one valid state to another, preserving all constraints and triggers.
3. **Isolation**: Concurrent transactions execute without interfering with each other's intermediate states (managed by concurrency control).
4. **Durability**: Once committed, changes persist even after power loss or crashes (managed by Write-Ahead Logging / redo logs).

---

## 2. Concurrency Anomalies & Isolation Levels
### Concurrency Problems
- **Dirty Read**: Reading uncommitted changes from another transaction that later rolls back.
- **Non-Repeatable Read**: Reading the same row twice yields different values because another transaction committed an update in between.
- **Phantom Read**: Re-executing a range query returns new/missing rows inserted/deleted by another committed transaction.
- **Lost Update**: Two transactions read and update the same item, and one overwrites the other's update.

### SQL Isolation Levels
| Isolation Level | Dirty Read | Non-Repeatable Read | Phantom Read |
| :--- | :--- | :--- | :--- |
| `READ UNCOMMITTED` | Possible | Possible | Possible |
| `READ COMMITTED` | Prevented | Possible | Possible |
| `REPEATABLE READ` | Prevented | Prevented | Possible (Prevented in MySQL InnoDB via gap locks) |
| `SERIALIZABLE` | Prevented | Prevented | Prevented |

---

## 3. Concurrency Control Mechanisms
- **Two-Phase Locking (2PL)**:
  - **Growing Phase**: Transaction acquires locks (Shared `S` for read, Exclusive `X` for write) and cannot release any.
  - **Shrinking Phase**: Transaction releases locks and cannot acquire new ones.
  - **Strict 2PL**: Holds all exclusive locks until `COMMIT`/`ABORT` to prevent cascading aborts.
- **MVCC (Multi-Version Concurrency Control)**: Readers do not block writers and writers do not block readers; each transaction sees a consistent snapshot of committed versions (used in PostgreSQL, MySQL InnoDB).
- **Serializability**:
  - **Conflict Serializability**: Checked by building a **precedence (serialization) graph**; if acyclic, the schedule is conflict-serializable.

---

## 4. Indexing and Query Optimization
An **index** is a data structure (typically a **B+ Tree** or **Hash Index**) that speeds up data retrieval at the cost of extra storage and slower writes.

### Index Types
- **Clustered Index**: Determines the physical sort order of rows in the table (at most one per table, often the Primary Key).
- **Non-Clustered (Secondary) Index**: Separate structure holding indexed key + pointer (or primary key) to the data row.
- **Composite Index**: Index on multiple columns `(col1, col2)`; follows the **leftmost prefix rule**.
- **Covering Index**: Includes all columns needed by a query, avoiding table heap lookups (Index-Only Scan).

---

## 5. Study Questions
1. **What is Write-Ahead Logging (WAL)?**
   WAL requires log records describing changes to be flushed to stable storage *before* the modified data pages are written to disk, ensuring atomicity (undo) and durability (redo).
2. **Why does MVCC improve read performance?**
   Readers read a consistent historical snapshot without acquiring read locks, eliminating read-write lock contention.
