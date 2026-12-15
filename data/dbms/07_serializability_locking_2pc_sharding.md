# DBMS: Transactions, Serializability Testing, and Distributed Consensus

## 1. Schedules and Conflict Serializability
A **schedule** interleaves operations (`R(X)`, `W(X)`) from concurrent transactions $T_1, T_2, \dots, T_n$.
- **Serial Schedule**: Transactions run one after another with zero interleaving (always consistent, poor throughput).
- **Conflict Equivalence**: Two operations **conflict** if they belong to *different* transactions, access the *same* data item, and **at least one is a write** (`R-W`, `W-R`, `W-W`). Swapping non-conflicting adjacent operations produces a conflict-equivalent schedule.

### Precedence (Serialization) Graph Algorithm
To test if schedule $S$ is **conflict-serializable**:
1. Create a node for each transaction $T_i$.
2. Add a directed edge $T_i \to T_j$ whenever $T_i$ performs an operation before a conflicting operation in $T_j$ on the same item.
3. **$S$ is conflict-serializable if and only if the precedence graph is acyclic (a DAG)**! Any topological sort gives an equivalent serial order.

### View Serializability & Recoverability
- **View Serializable**: Slightly broader than conflict serializability (allows **blind writes**), but NP-Complete to test.
- **Cascadeless Schedule**: Transactions only read committed data (prevents dirty reads and cascading aborts). **Strict 2PL** guarantees both conflict serializability and cascadelessness!

---

## 2. Granular Locking & Phantom Prevention
- **Lock Granularity Hierarchy**: Database $\to$ Table $\to$ Page $\to$ Row.
- **Intention Locks (`IS`, `IX`, `SIX`)**: Before locking a row with `S` or `X`, a transaction places `IS` or `IX` on the parent table/page so table-level lock requests can detect conflicts in $O(1)$ without scanning every row.
- **Gap Locks / Next-Key Locks (MySQL InnoDB)**: Lock the *gap between index keys* so another transaction cannot insert a new row into a queried range, preventing **Phantom Reads** under `REPEATABLE READ`.

---

## 3. Distributed Transactions: Two-Phase Commit (2PC)
When a transaction spans multiple database shards/nodes:
1. **Prepare (Voting) Phase**: Coordinator asks all participants `"Can you commit?"`. Participants write redo/undo to durable WAL and reply `YES` or `NO`.
2. **Commit / Abort Phase**: If all voted `YES`, coordinator logs `COMMIT` and sends `COMMIT` to all; if any voted `NO` (or timed out), coordinator sends `ABORT`.
- **2PC Limitation**: It is a **blocking protocol**—if the coordinator crashes after participants vote `YES` (in-doubt state), participants must hold locks until the coordinator recovers!

---

## 4. Partitioning, Sharding, and Consistent Hashing
- **Vertical Partitioning**: Splitting columns into separate tables (e.g., `users_core` vs `users_profile_blobs`).
- **Horizontal Sharding**: Splitting rows across servers by shard key:
  - **Range Sharding**: Easy range scans, risk of hot shards (e.g., all today's writes hit the latest date shard).
  - **Hash Sharding / Consistent Hashing**: Places servers and keys on a $0..2^{32}-1$ hash ring with virtual nodes, minimizing key movement ($O(K/N)$) when adding/removing shards.

---

## 5. Study Questions
1. **How do you check if a concurrent schedule is conflict-serializable?**
   Build a precedence graph with edges $T_i \to T_j$ for conflicting operations (`R-W`, `W-R`, `W-W`) on the same item; the schedule is conflict-serializable iff the graph has no cycles.
2. **What is the main drawback of Two-Phase Commit (2PC)?**
   It is a blocking protocol: if the coordinator crashes after participants reply `YES` in the Prepare phase, participants remain blocked holding locks until the coordinator recovers.
3. **Why are Intention Locks (`IS`, `IX`) needed in multi-granularity locking?**
   They signal at the table/page level that a transaction holds or intends to acquire finer-grained locks below, allowing fast conflict detection for table-level locks.
