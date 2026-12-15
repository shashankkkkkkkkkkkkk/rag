# DBMS: B+ Tree Indexing, Hashing, Buffer Pool, and Storage Internals

## 1. Disk & Storage Hierarchy
Databases optimize for minimizing random disk/SSD I/O by organizing files into fixed-size **pages** (typically 4 KB, 8 KB in PostgreSQL, or 16 KB in MySQL InnoDB).
- **Slotted Page Layout**: Stores a page header, slot directory (growing forward with offsets), and variable-length tuple records (growing backward from the end of the page) so records can be compacted without breaking external Tuple IDs (`RID = (page_id, slot_num)`).

### Buffer Pool Manager
Caches disk pages in RAM:
- **Pin Count**: Tracks how many active queries are currently using a page (pinned pages cannot be evicted).
- **Dirty Bit**: Marks pages modified in memory that must be flushed to disk before eviction.
- **Replacement Policies**: Clock / LRU-K (avoids sequential-scan pollution where a single full-table scan flushes hot index pages out of an ordinary LRU cache!).

---

## 2. B+ Tree Operations & Fanout Calculation
### Why B+ Trees Scale
Suppose a page is 4096 bytes, a key is 8 bytes, and a page pointer is 8 bytes:
- Each entry = 16 bytes $\implies$ **fanout $m \approx 255$** children per internal node!
- Height 1: 255 leaves; Height 2: $255^2 \approx 65,000$ leaves; Height 3: $255^3 \approx 16.5\text{ million}$ leaves!
- Keeping the top 2–3 levels pinned in the Buffer Pool means almost any point lookup takes at most **1 disk I/O**.

### Insert & Delete Mechanics
- **Insert**: Locate leaf; if leaf has space, insert in sorted order. If full, **split** the leaf in half and **copy up** the middle separator key to the parent (internal node splits **push up** the middle key).
- **Delete**: Remove from leaf; if occupancy drops below $\lceil m/2 \rceil - 1$, **borrow** from a sibling or **merge** two sibling nodes.

---

## 3. Dynamic Hashing (Extendible & Linear Hashing)
Static hash indexes degrade when the table grows.
- **Extendible Hashing**: Uses a directory of size $2^d$ (global depth $d$) pointing to buckets with local depth $d'$. When a bucket overflows, only that bucket splits (doubling the directory only if $d' == d$).
- **Linear Hashing**: Splits buckets sequentially (`0, 1, 2, ...`) using a split pointer `next` without requiring a directory, avoiding sudden directory-doubling pauses.

---

## 4. Index Selection Best Practices
1. **High Selectivity**: Index columns with many distinct values (`email`, `order_id`), not low-cardinality booleans (`is_active`)—unless using a **partial index** (`CREATE INDEX ... WHERE is_active = false`).
2. **Composite Index Column Order**: Put **equality (`=`)** columns first, then **range (`>`, `<`, `BETWEEN`)** columns, because range predicates stop further leftmost-prefix index usage!
3. **Avoid Functions on Indexed Columns**: `WHERE YEAR(created_at) = 2026` prevents index use; rewrite as a sargable range: `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'`.
4. **Write Overhead**: Every `INSERT`/`UPDATE`/`DELETE` must update all secondary indexes on that table—don't over-index write-heavy tables.

---

## 5. Study Questions
1. **In a composite index `(a, b, c)`, which queries can use the index efficiently?**
   Queries filtering on `(a)`, `(a, b)`, or `(a, b, c)` (leftmost prefix rule). A query filtering only on `(b, c)` cannot use the B+ tree order directly.
2. **Why is `WHERE YEAR(dob) = 2000` slow even if `dob` is indexed?**
   Wrapping the indexed column in a function makes the predicate non-sargable, forcing a full scan unless a functional/expression index exists.
3. **What is sequential-scan pollution in a database buffer pool, and how is it prevented?**
   A large sequential scan can evict hot working-set pages from a plain LRU cache; databases use LRU-K or Clock-sweep with ring buffers for sequential scans.
