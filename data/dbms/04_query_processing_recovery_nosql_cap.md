# DBMS: Query Processing, ARIES Recovery, Deadlocks, and NoSQL / CAP

## 1. Query Processing & Execution Plans
SQL is declarative; the **Query Optimizer** (cost-based) translates a query into the lowest-cost physical execution plan using table statistics (histograms, row counts).
Use `EXPLAIN ANALYZE` to inspect actual vs estimated rows and timing.

### Scan & Join Algorithms
- **Sequential Scan**: Reads all table pages (best when fetching a large fraction of the table).
- **Index Scan**: Traverses B+ Tree index, then fetches matching heap rows.
- **Index-Only Scan**: Satisfies the query purely from the index (covering index) without touching the table heap.
- **Nested Loop Join**: Good for small outer tables or when the inner table has an index on the join key.
- **Hash Join**: Builds a hash table on the smaller relation in memory and probes it with the larger relation; $O(M + N)$ for equi-joins.
- **Sort-Merge Join**: Sorts both relations (or uses existing index order) and merges them in one pass; great for large pre-sorted inputs or inequality joins.

---

## 2. Crash Recovery: ARIES Algorithm
ARIES (Algorithms for Recovery and Isolation Exploiting Semantics) uses **Steal / No-Force** buffer management with **Write-Ahead Logging (WAL)** and three phases after a crash:
1. **Analysis**: Scans forward from the last checkpoint to identify dirty pages and active (uncommitted) transactions at crash time.
2. **Redo ("Repeating History")**: Replays all logged updates from the earliest dirty page LSN forward, restoring the exact state at crash time (even for uncommitted transactions).
3. **Undo**: Rolls back uncommitted transactions backward using Compensation Log Records (CLRs) so crashes during recovery are idempotent.

---

## 3. Deadlock Handling in DBMS
- **Deadlock Detection**: Periodically checks the **Wait-For Graph** for cycles and aborts a victim transaction (chosen by age, locks held, or work done).
- **Timestamp-Based Prevention**:
  - **Wait-Die (Non-preemptive)**: Older transaction waits for younger; younger requesting a lock held by older aborts ("dies").
  - **Wound-Wait (Preemptive)**: Older transaction preempts ("wounds") younger; younger waits for older.

---

## 4. Distributed Databases, CAP Theorem, and NoSQL
### CAP Theorem (Brewer)
In the presence of a **Network Partition (P)**, a distributed data store must choose between:
- **Consistency (C)**: Every read receives the most recent write or an error (linearizability).
- **Availability (A)**: Every request receives a non-error response (without guaranteeing it has the latest write).
- **CP Systems**: HBase, MongoDB (majority), etcd/ZooKeeper.
- **AP Systems**: Cassandra, DynamoDB (eventual consistency).

### Scaling & NoSQL Families
- **Replication**: Primary-Replica (read scaling, failover) vs Multi-Primary.
- **Sharding (Horizontal Partitioning)**: Splits rows across nodes using hash partitioning (even distribution, hard range queries) or range partitioning (easy range queries, potential hotspots).
- **NoSQL Types**:
  - **Key-Value** (Redis, DynamoDB): Sub-millisecond lookups, caching, sessions.
  - **Document** (MongoDB): JSON/BSON documents, flexible schemas.
  - **Wide-Column** (Cassandra, Bigtable): High write throughput, time-series/event logs.
  - **Graph** (Neo4j): Traversing highly connected relationships (social networks, fraud detection).

---

## 5. Study Questions
1. **When does the query optimizer prefer a Sequential Scan over an Index Scan?**
   When the query selects a large percentage of rows (e.g., >15–20%) or the table is very small, because random I/O from an index scan becomes slower than sequential page reads.
2. **Why does ARIES Redo uncommitted transactions before Undoing them?**
   "Repeating history" simplifies recovery by bringing the database to its exact pre-crash state, after which standard backward Undo with CLRs cleanly rolls back only the uncommitted transactions.
