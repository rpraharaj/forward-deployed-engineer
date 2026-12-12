# Shape queries

Use only approved aggregate access. Agree on a query budget, a statement timeout and any minimum group size with the data owner. Prefer existing statistics or a permitted replica. Adapt identifiers to the schema. If an aggregate would expose restricted data or permission is unclear, stop and record the gap.

Query for shape, never content:

```sql
-- ANSI-shaped aggregates. Check disclosure limits before recording results.
-- Some engines want FILTER (WHERE …); if that fails, use the SUM(CASE) form.
SELECT COUNT(*), COUNT(DISTINCT customer_id),
       MIN(created_at), MAX(created_at)
FROM orders;

SELECT
  SUM(CASE WHEN postcode IS NULL THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS pct_null_postcode,
  SUM(CASE WHEN postcode = '' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS pct_empty_postcode
FROM addresses;

SELECT status, COUNT(*) FROM orders GROUP BY status ORDER BY 2 DESC;

SELECT n_orders, COUNT(*) FROM (
  SELECT customer_id, COUNT(*) AS n_orders FROM orders GROUP BY customer_id
) t GROUP BY n_orders ORDER BY 1 DESC;
```
