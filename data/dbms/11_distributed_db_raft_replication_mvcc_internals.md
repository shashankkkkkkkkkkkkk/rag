# DBMS: Distributed Databases, Raft Consensus, Replication, and MVCC Internals

## 1. Replication Topologies & Consistency Models
Databases replicate data across nodes for **high availability** (fault tolerance), **low-latency geo-reads**, and **read scalability**. Three primary architectures exist:

| Topology | Write Path | Conflict Handling | Typical Systems |
| :--- | :--- | :--- | :--- |
| **Single-Leader (Primary-Replica)** | All writes go to 1 leader; replicated to followers via WAL/binlog. | None on single leader (failover split-brain risk). | PostgreSQL, MySQL, MongoDB |
| **Multi-Leader (Active-Active)** | Writes accepted at multiple leaders (e.g., per datacenter) and synced asynchronously. | **Required**: LWW (Last-Write-Wins), CRDTs, or app-level merge. | CockroachDB (multi-region), CouchDB |
| **Leaderless (Dynamo-Style)** | Client sends writes directly to $N$ replicas in parallel; uses quorums. | Read repair + anti-entropy (Merkle trees) + vector clocks. | Amazon Dynamo, Apache Cassandra, Riak |

### Synchronous vs. Asynchronous Replication
- **Synchronous**: Leader waits for follower ACK before confirming commit to client. Guarantees zero data loss (RPO = 0) on leader crash, but increases write latency and blocks if follower is down (often implemented as **semi-synchronous**: at least 1 follower is sync, others async).
- **Asynchronous**: Leader commits immediately and ships logs in background. Fast writes, but risks losing recent commits on leader failure and exposes **replication lag** anomalies.

### Client-Side Consistency Guarantees Under Replication Lag
1. **Read-Your-Writes (Read-Your-Own-Writes)**: A user who updates their profile must immediately see their own change on subsequent reads.
   - *Fix*: Route reads of user-editable data (or all reads for $t$ seconds after a write) to the leader, or track the write's LSN/timestamp and wait until the replica catches up.
2. **Monotonic Reads**: A user should never see time move backward (e.g., reading a comment from replica A, refreshing, and hitting lagging replica B where the comment disappears).
   - *Fix*: Pin each user session to the same replica (consistent hashing by `user_id`), or enforce a minimum replication LSN per session.
3. **Consistent Prefix Reads**: If event B causally follows event A (question → answer), no observer should see B without A.
   - *Fix*: Route causally related writes to the same partition or track causal dependencies via Lamport/vector clocks.

---

## 2. Leaderless Replication & Dynamo-Style Quorums
In a leaderless cluster with $N$ replicas for a key:
- **$W$ (Write Quorum)**: Minimum replicas that must acknowledge a write for it to succeed.
- **$R$ (Read Quorum)**: Minimum replicas queried on a read; the client takes the value with the highest version/timestamp.

### The Quorum Condition: $W + R > N$
If $W + R > N$, by the Pigeonhole Principle, the write set and read set **must overlap by at least one replica**, ensuring the reader sees at least one copy of the latest write.
- Common balanced configuration ($N = 3$): $W = 2, R = 2$ ($2 + 2 > 3$, tolerates 1 node failure for both reads and writes).
- Read-heavy ($N = 3$): $W = 3, R = 1$ (fast reads, but any single node outage blocks writes).
- Write-heavy ($N = 3$): $W = 1, R = 3$.

### Nuances & Failure Modes
- **Sloppy Quorums & Hinted Handoff**: When network partitions prevent reaching $W$ home nodes, Cassandra/Dynamo may write to reachable fallback nodes with a "hint" to replay later. This preserves availability (**AP** in CAP) but **breaks $W + R > N$ strictness** until hints are replayed.
- **LWW (Last-Write-Wins) Hazard**: Using wall-clock timestamps to resolve concurrent writes can silently drop updates due to **clock skew** (NTP drift). **Version Vectors / Dotted Version Vectors** detect true concurrency instead.

---

## 3. Raft Consensus Algorithm
Distributed databases (CockroachDB, TiKV, etcd, Consul) use **Raft** to replicate a deterministic state machine (or transaction log) across nodes with **linearizable** strong consistency. Raft decomposes consensus into three subproblems:

### 1. Leader Election
- Nodes are in one of three states: **Follower**, **Candidate**, or **Leader**.
- Time is divided into monotonically increasing **terms** (logical clocks).
- If a follower's **randomized election timeout** (e.g., 150–300 ms) expires without receiving a heartbeat from the leader, it increments `currentTerm`, becomes a **Candidate**, votes for itself, and sends `RequestVote` RPCs.
- A node wins election if it receives votes from a **majority** ($\lfloor N/2 \rfloor + 1$) of nodes. Random timeouts prevent perpetual split votes.

### 2. Log Replication
- The leader accepts client commands, appends them to its local log with `(term, index)`, and sends `AppendEntries` RPCs to followers.
- Once a **majority** of followers persist the entry, the leader **commits** it (`commitIndex` advances), applies it to its state machine, and notifies followers in subsequent heartbeats.
- **Log Matching Property**: If two logs contain an entry with the same index and term, their logs are identical up through that index (enforced via `prevLogIndex` and `prevLogTerm` checks).

### 3. Safety & Split-Brain Prevention
- **Election Restriction**: A candidate cannot win an election unless its log is at least as **up-to-date** as any majority's log (compared by last entry's term, then index). Thus, any committed entry is guaranteed to exist on every future leader.
- **Fencing Stale Leaders**: Only one leader can exist per term, and an old partitioned leader cannot commit new entries because it cannot reach a majority. For **linearizable reads**, a leader must confirm it is still leader (e.g., via heartbeat quorum or **ReadIndex** / **leader leases**) before serving a read.

---

## 4. MVCC Internals: PostgreSQL vs. MySQL (InnoDB)
**Multi-Version Concurrency Control (MVCC)** allows readers and writers to operate concurrently without blocking each other: *"readers don't block writers, writers don't block readers."* Each transaction sees a consistent **snapshot** of the database as of its start time (or statement start time in `READ COMMITTED`).

### PostgreSQL MVCC (Append-Only Heap + Tuple Headers)
PostgreSQL stores all row versions **inline in the main heap pages**:
- Every tuple header carries `xmin` (transaction ID that inserted the row) and `xmax` (transaction ID that deleted/updated it, or `0` if live).
- **Update = Delete + Insert**: Updating a row marks the old tuple's `xmax = current_txid` and inserts a brand-new tuple with `xmin = current_txid` (creating **dead tuples**).
- **Visibility Check**: A tuple is visible to transaction $T$ if `xmin` committed before $T$'s snapshot and `xmax` is either `0`, aborted, or not yet committed in $T$'s snapshot.
- **Write Amplification & Index Maintenance**: Because the new tuple has a new physical location (`ctid`), **all** secondary indexes must be updated unless **HOT (Heap-Only Tuple)** optimization applies (new tuple fits on the same page and no indexed column changed).
- **VACUUM & Transaction ID Wraparound**:
  - `VACUUM` (and background `autovacuum`) reclaims space from dead tuples whose `xmax` is older than any active transaction, making space reusable (without shrinking the OS file; only `VACUUM FULL` rewrites and compacts the file while holding an `ACCESS EXCLUSIVE` lock).
  - Because `txid` is 32-bit (~4 billion), `VACUUM FREEZE` marks old `xmin` values as permanently visible ("frozen") to prevent **TXID wraparound**.

### MySQL InnoDB MVCC (In-Place Update + Rollback/Undo Logs)
InnoDB uses a **clustered B+ tree index** (table rows live in the primary key index) and stores old versions **out-of-line in the Undo Log**:
- Each row contains hidden metadata: `DB_TRX_ID` (last modifying transaction) and `DB_ROLL_PTR` (pointer into the Undo Log).
- **Update**: InnoDB overwrites the row **in place** in the clustered index and writes the old column values (delta) into the **Undo Log**, chaining multiple versions via `DB_ROLL_PTR`.
- **Read View**: Older transactions follow `DB_ROLL_PTR` backward through the undo chain until they find a version committed before their snapshot.
- **Purge Thread**: Background purge threads discard undo log segments once no active transaction's Read View needs them.

| Feature | PostgreSQL | MySQL (InnoDB) |
| :--- | :--- | :--- |
| **Version Storage** | Inline in heap pages (new tuple per update) | Out-of-line in Undo Log (in-place update) |
| **Read Speed (Latest Row)** | Fast (no undo traversal), but bloats if unvacuumed | Very fast (clustered PK, latest version in-place) |
| **Old Snapshot Read** | Fast (inline in heap) | Slower if long undo chain must be traversed |
| **Rollback Cost** | Instant ($O(1)$—just mark tx aborted in CLOG) | Expensive ($O(\text{changes})$—must replay undo log) |
| **Garbage Collection** | `autovacuum` (dead tuple cleanup + TXID freeze) | Purge thread (frees undo log pages) |
| **Secondary Index Impact** | High (unless HOT update applies) | Low (secondary indexes store PK, unaffected by non-indexed updates) |

---

## 5. Study Questions
1. **If a Dynamo-style system has $N = 5$ replicas and $W = 3$, what is the minimum $R$ needed for strong quorum overlap?**
   $W + R > N \implies 3 + R > 5 \implies R \ge 3$.
2. **How does Raft prevent two candidates from splitting votes indefinitely during leader election?**
   Each follower chooses a randomized election timeout (e.g., 150–300 ms). One candidate typically times out first, requests votes, and wins a majority before others start an election.
3. **What is the difference between "Read-Your-Writes" and "Monotonic Reads"?**
   Read-Your-Writes guarantees a user immediately sees updates they themselves wrote. Monotonic Reads guarantees that if a user reads a value at version $t$, subsequent reads will never return an older version $< t$ (preventing time from appearing to go backward across replicas).
4. **Why are rollbacks instant in PostgreSQL but potentially slow in MySQL InnoDB?**
   PostgreSQL writes new tuple versions in the heap and simply marks the transaction ID as aborted in the commit log (`pg_xact`). InnoDB updates rows in place, so rolling back requires walking the Undo Log and restoring every modified row back to its prior state.
5. **What is a HOT (Heap-Only Tuple) update in PostgreSQL, and why is it important?**
   A HOT update occurs when an updated tuple fits on the same 8 KB heap page as the old tuple and no indexed column was modified. PostgreSQL chains the old tuple to the new one on the same page, avoiding expensive updates to every secondary index.
