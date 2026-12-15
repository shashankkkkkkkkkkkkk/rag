# DBMS: Advanced SQL, Window Functions, CTEs, Views, and Triggers

## 1. Window Functions
Unlike `GROUP BY` (which collapses rows into one row per group), **window functions** compute aggregates or rankings across a window of rows while **preserving every individual row**.

### Syntax
```sql
SELECT
    emp_id,
    dept_id,
    salary,
    ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn,
    RANK()       OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk,
    DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS drnk,
    SUM(salary)  OVER (PARTITION BY dept_id ORDER BY emp_id)      AS running_total
FROM employees;
```
- **`ROW_NUMBER()`**: Unique sequential integer (`1, 2, 3, 4`).
- **`RANK()`**: Same rank for ties, leaves gaps (`1, 2, 2, 4`).
- **`DENSE_RANK()`**: Same rank for ties, no gaps (`1, 2, 2, 3`).
- **`LAG(col, n)` / `LEAD(col, n)`**: Accesses a value from `n` rows before or after the current row.

---

## 2. Common Table Expressions (CTEs) & Recursive CTEs
CTEs (`WITH`) improve readability and modularity over deeply nested subqueries.
```sql
WITH dept_avg AS (
    SELECT dept_id, AVG(salary) AS avg_sal
    FROM employees
    GROUP BY dept_id
)
SELECT e.name, e.salary, d.avg_sal
FROM employees e
JOIN dept_avg d ON e.dept_id = d.dept_id
WHERE e.salary > d.avg_sal;
```

### Recursive CTEs (Hierarchical Data)
Used to traverse org charts, bill-of-materials, or graph paths:
```sql
WITH RECURSIVE org_tree AS (
    SELECT id, name, manager_id, 1 AS level
    FROM employees WHERE manager_id IS NULL
    UNION ALL
    SELECT e.id, e.name, e.manager_id, t.level + 1
    FROM employees e
    JOIN org_tree t ON e.manager_id = t.id
)
SELECT * FROM org_tree;
```

---

## 3. Subqueries: `EXISTS` vs `IN`
- **Correlated Subquery**: References columns from the outer query and is evaluated per outer row (unless rewritten by the optimizer as a semi-join).
- **`EXISTS`**: Short-circuits as soon as one matching row is found; safe when the subquery returns `NULL`s.
- **`NOT IN` Pitfall**: If the subquery result contains *any* `NULL`, `x NOT IN (1, 2, NULL)` evaluates to `UNKNOWN` (returning 0 rows!). Prefer `NOT EXISTS` or `LEFT JOIN ... WHERE right.id IS NULL`.

---

## 4. Views, Materialized Views, and Triggers
- **View**: Virtual table defined by a saved `SELECT` query; stores no data itself (always up to date).
- **Materialized View**: Physically caches the query result on disk for fast reads; must be refreshed (`REFRESH MATERIALIZED VIEW`) when base tables change.
- **Trigger**: Procedural code automatically executed `BEFORE` or `AFTER` an `INSERT`, `UPDATE`, or `DELETE` event (e.g., audit logging).
- **Referential Actions**: `ON DELETE CASCADE`, `ON DELETE SET NULL`, `ON DELETE RESTRICT`.

---

## 5. Study Questions
1. **What is the difference between `RANK()` and `DENSE_RANK()`?**
   If two rows tie for rank 2, `RANK()` assigns both 2 and skips to 4 for the next row, whereas `DENSE_RANK()` assigns 3 to the next row.
2. **Why is `NOT EXISTS` safer than `NOT IN`?**
   `NOT IN` returns an empty result if the subquery produces any `NULL` value because SQL three-valued logic evaluates `x != NULL` as `UNKNOWN`.
