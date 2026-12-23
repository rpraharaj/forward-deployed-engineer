# Shape queries (aggregate-only profiling)

Use only approved aggregate access on a permitted replica or existing catalog statistics. Before running any query on a shared or production database:

1. **Agree on a query budget and statement timeout** with the data owner (e.g., PostgreSQL `SET LOCAL statement_timeout = '10s';`, MySQL `SET SESSION max_execution_time = 10000;`, Snowflake `STATEMENT_TIMEOUT_IN_SECONDS = 10`).
2. **Enforce a disclosure floor (`HAVING COUNT(*) >= <k>`)** agreed with the data owner (commonly `k >= 10` or `k >= 20`) so rare categories or single-record outliers cannot leak individual customer or employee data into workspace notes.
3. **Query for shape, never raw row content.** If an aggregate could expose restricted data or permission is unclear, **stop** and record the gap as `[unverified]`.

Adapt identifiers and dialect functions to the target engine.

## 1. Volume, cardinality, and date span

```sql
-- Prefer catalog estimates first (e.g., pg_class.reltuples, information_schema.tables)
-- before running full scans on multi-million-row tables.
SELECT
  COUNT(*) AS total_rows,
  COUNT(DISTINCT customer_id) AS distinct_customers,
  MIN(created_at) AS min_created_at,
  MAX(created_at) AS max_created_at
FROM orders;
```

## 2. Nulls, empty strings, and sentinel values

```sql
-- ANSI SUM(CASE ...) works across PostgreSQL, MySQL, SQL Server, Oracle, Snowflake, BigQuery.
SELECT
  SUM(CASE WHEN postcode IS NULL THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS pct_null_postcode,
  SUM(CASE WHEN postcode = '' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS pct_empty_postcode,
  SUM(CASE WHEN deleted_at IS NOT NULL THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS pct_soft_deleted
FROM addresses;
```

## 3. Enum vocabulary and era boundaries (with disclosure floor)

```sql
-- MIN/MAX created_at per value surfaces undocumented historical eras.
-- Replace 10 with the data owner's approved minimum group size k.
SELECT
  status,
  COUNT(*) AS row_count,
  MIN(created_at) AS first_seen,
  MAX(created_at) AS last_seen
FROM orders
GROUP BY status
HAVING COUNT(*) >= 10
ORDER BY row_count DESC;
```

## 4. Relationship cardinality and orphan check

```sql
-- Implied FK orphan count (aggregate only; never dump orphan keys with PII).
SELECT COUNT(*) AS orphan_order_rows
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.id
WHERE c.id IS NULL;

-- Fan-out distribution (bucketed with disclosure floor).
SELECT bucket, COUNT(*) AS customer_count
FROM (
  SELECT
    CASE
      WHEN COUNT(*) = 1 THEN '1'
      WHEN COUNT(*) BETWEEN 2 AND 10 THEN '2-10'
      WHEN COUNT(*) BETWEEN 11 AND 100 THEN '11-100'
      ELSE '101+'
    END AS bucket
  FROM orders
  GROUP BY customer_id
) t
GROUP BY bucket
HAVING COUNT(*) >= 10
ORDER BY customer_count DESC;
```

## 5. Semi-structured / JSONB key drift across eras (PostgreSQL example)

```sql
-- Inspect top-level JSONB keys by creation year without exposing values.
SELECT
  EXTRACT(YEAR FROM created_at) AS yr,
  key,
  COUNT(*) AS present_rows
FROM orders
CROSS JOIN LATERAL jsonb_object_keys(COALESCE(metadata, '{}'::jsonb)) AS key
GROUP BY 1, 2
HAVING COUNT(*) >= 10
ORDER BY 1, 3 DESC;
```
