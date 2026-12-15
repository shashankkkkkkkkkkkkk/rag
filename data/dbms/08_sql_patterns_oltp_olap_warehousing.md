# DBMS: SQL Practice Patterns, Analytical Queries, and Schema Design

## 1. Essential SQL Interview & Exam Patterns
### Top-N Per Group (Using `DENSE_RANK` or `ROW_NUMBER`)
Find the top 2 highest-paid employees in each department:
```sql
WITH ranked AS (
    SELECT
        dept_id,
        name,
        salary,
        DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
    FROM employees
)
SELECT dept_id, name, salary
FROM ranked
WHERE rnk <= 2;
```

### Running Total & Moving Average (Window Frame)
```sql
SELECT
    order_date,
    amount,
    SUM(amount) OVER (ORDER BY order_date) AS running_total,
    AVG(amount) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS moving_avg_7d
FROM daily_sales;
```
> Note: `ROWS BETWEEN` counts physical rows, whereas `RANGE BETWEEN` groups peer rows with equal `ORDER BY` values.

### Deduplicating Rows Using CTE + `ROW_NUMBER`
```sql
WITH dupes AS (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id ASC) AS rn
    FROM users
)
DELETE FROM users
WHERE id IN (SELECT id FROM dupes WHERE rn > 1);
```

### Handling `NULL`s Properly
- Never write `WHERE col = NULL` or `WHERE col != NULL` (always evaluates to `UNKNOWN`). Use **`IS NULL`** / **`IS NOT NULL`**.
- **`COALESCE(a, b, 0)`**: Returns the first non-`NULL` argument.
- **`COUNT(*)` vs `COUNT(col)`**: `COUNT(*)` counts all rows including `NULL`s; `COUNT(col)` ignores `NULL`s.

---

## 2. `UNION` vs `UNION ALL` and Set Operations
- **`UNION`**: Combines results from two queries and **removes duplicates** (requires sorting/hashing).
- **`UNION ALL`**: Combines all rows **including duplicates** (much faster—always prefer `UNION ALL` when duplicates are impossible or acceptable).
- **`INTERSECT`** / **`EXCEPT`** (`MINUS` in Oracle): Set intersection and set difference.

---

## 3. OLTP vs OLAP and Data Warehousing
| Dimension | OLTP (Online Transaction Processing) | OLAP (Online Analytical Processing) |
| :--- | :--- | :--- |
| **Workload** | Short, frequent reads/writes (`INSERT`, `UPDATE`) | Complex aggregations over millions/billions of rows |
| **Schema** | Highly normalized (3NF/BCNF) | **Star Schema** / **Snowflake Schema** (Fact + Dimension tables) |
| **Storage** | Row-oriented (PostgreSQL, MySQL) | **Columnar** (ClickHouse, BigQuery, Redshift, Parquet) |
| **Latency** | Milliseconds | Seconds to minutes |

### Why Columnar Storage Excels at Analytics
Storing each column contiguously lets analytical queries read *only* the 2–3 referenced columns (skipping 90% of disk I/O) and achieves high compression because values in a single column share the same type and low entropy.

---

## 4. Study Questions
1. **Why is `UNION ALL` faster than `UNION`?**
   `UNION` performs an extra deduplication pass (sort or hash distinct) across all combined rows, whereas `UNION ALL` simply appends the result sets.
2. **What is the difference between `COUNT(*)` and `COUNT(email)`?**
   `COUNT(*)` counts every row in the group; `COUNT(email)` counts only rows where `email` is not `NULL`.
3. **Why do OLAP warehouses use columnar storage instead of row-oriented storage?**
   Analytical queries typically aggregate a few columns across millions of rows; columnar storage reads only the needed columns and compresses homogeneous column data far better.
