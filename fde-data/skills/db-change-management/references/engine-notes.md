# Engine-specific migration notes

Load only the section matching the detected database engine and exact version. For engines or versions not listed below, consult the matching official vendor documentation and mark unverified lock behavior `[unverified]`. Never borrow lock or online-DDL guarantees across engines or major versions.

---

## PostgreSQL (14–17)

### Metadata-only DDL still requires `ACCESS EXCLUSIVE`
`ALTER TABLE ... ADD COLUMN currency varchar(3) NULL` (and in PG 11+, non-volatile `DEFAULT` values) avoids a full table rewrite, **but still acquires an `ACCESS EXCLUSIVE` lock**. If a long-running reporting query holds `ACCESS SHARE` on the table, the `ALTER TABLE` queues behind it — and every subsequent read/write queues behind the `ALTER TABLE`, causing an outage.

Always wrap DDL in short transactions with explicit timeouts (agreed with DBA/ops):

```sql
BEGIN;
SET LOCAL lock_timeout = '2s';
SET LOCAL statement_timeout = '10s';
ALTER TABLE orders ADD COLUMN currency varchar(3) NULL;
COMMIT;
```

If `lock_timeout` expires, immediately `ROLLBACK` and retry with jitter/backoff outside peak traffic; never leave an idle-in-transaction session holding locks.

### Two-phase non-blocking constraints (`NOT VALID` -> `VALIDATE CONSTRAINT`)
- **Foreign keys and `CHECK` constraints:** Adding a validated constraint scans the whole table under `ACCESS EXCLUSIVE`. Instead, run two separate statements:
  1. `ALTER TABLE orders ADD CONSTRAINT chk_orders_currency_nn CHECK (currency IS NOT NULL) NOT VALID;` (brief `SHARE UPDATE EXCLUSIVE` / `ACCESS EXCLUSIVE` depending on constraint type; no scan).
  2. `ALTER TABLE orders VALIDATE CONSTRAINT chk_orders_currency_nn;` (acquires `SHARE UPDATE EXCLUSIVE` — allows concurrent reads and writes while scanning).
- **`SET NOT NULL` (PG 12+):** Once a validated `CHECK (col IS NOT NULL)` exists, `ALTER TABLE orders ALTER COLUMN currency SET NOT NULL;` proves non-nullness from the constraint metadata without a full table scan, then the redundant check constraint can be dropped.

### `CREATE INDEX CONCURRENTLY` hazards
- Cannot run inside an explicit transaction block (`BEGIN ... COMMIT`); configure migration runners (Flyway/Liquibase/Alembic) to run non-transactional for that file.
- Builds in two passes (`SHARE UPDATE EXCLUSIVE`), waiting for concurrent transactions to finish.
- **Failure leaves an `INVALID` index** that consumes disk and slows writes while never serving queries. Always verify via `SELECT indexrelid::regclass, indisvalid FROM pg_index WHERE NOT indisvalid;` and clean up with `DROP INDEX CONCURRENTLY`.

### Backfill bloat, autovacuum, WAL, and logical replication
- PostgreSQL MVCC updates write new row versions; multi-million-row backfills generate heavy dead tuples and WAL bursts. Batch by PK range, commit each batch, monitor `pg_stat_replication` lag, `pg_stat_user_tables.n_dead_tup`, and WAL generation rate, and coordinate autovacuum / manual `VACUUM` cadence.
- **Logical replication / CDC:** Native logical replication does **not** replicate DDL. Add new columns on subscribers before publishers (or verify Debezium/connector schema handling) and confirm `REPLICA IDENTITY` before updating or deleting rows on tables without primary keys.
- **PgBouncer / cached plans:** In transaction pooling or with prepared statements, adding/dropping columns can trigger `cached plan must not change result type` if code issues `SELECT *`.

Sources: PostgreSQL 14–17 docs (`ALTER TABLE`, Explicit Locking, `CREATE INDEX CONCURRENTLY`, Logical Replication).

---

## MySQL 8.0 / 8.4 (InnoDB)

### `ALGORITHM` and `LOCK` clauses — make them explicit
Do not let MySQL silently fall back from online DDL to `ALGORITHM=COPY` (which blocks writes and copies the whole table). Specify the expected algorithm and lock mode so DDL fails fast if the engine cannot honor it:

```sql
SET SESSION lock_wait_timeout = 2;
ALTER TABLE orders
  ADD COLUMN currency CHAR(3) NULL,
  ALGORITHM=INSTANT;
```

- **`ALGORITHM=INSTANT`:** Metadata-only (instantaneous). Supported for adding nullable/default columns (including arbitrary positions in 8.0.29+; note InnoDB row-version limit of 64 `INSTANT` versions before a rebuild is required).
- **`ALGORITHM=INPLACE, LOCK=NONE`:** Rebuilds or adds secondary indexes online while allowing concurrent DML, but still requires disk space, redo/temp log capacity, and replica apply time (which causes replication lag on replicas applying DDL serially).
- **Unsafe operations (type changes, charset changes, narrowing columns, dropping PK):** Fall back to `ALGORITHM=COPY`. Use an external online schema migration tool (**`gh-ost`** or **`pt-online-schema-change`**) with throttle thresholds on replication lag and threads-running, instead of native `ALTER TABLE`.

### Metadata Lock (MDL) queue starvation
Even `ALGORITHM=INSTANT` requires a brief exclusive Metadata Lock (`MDL`) at statement start and commit. A long-running `SELECT` or uncommitted transaction holds a shared MDL, causing `ALTER TABLE` to wait and blocking all new queries behind it. Always set `lock_wait_timeout` (e.g., `2` seconds) and check `performance_schema.metadata_locks` before executing.

Sources: MySQL 8.0/8.4 Reference Manual (InnoDB and Online DDL, Metadata Locking).

---

## SQL Server (2019 / 2022 / Azure SQL) & Oracle (19c / 21c / 23ai)

### SQL Server
- **`Sch-M` (Schema Modification) locks:** Every `ALTER TABLE` acquires a `Sch-M` lock, blocking all concurrent reads and writes while waiting in queue.
- **Online operations (Enterprise / Azure SQL):** Use `WITH (ONLINE = ON, WAIT_AT_LOW_PRIORITY (MAX_DURATION = 1 MINUTES, ABORT_AFTER_WAIT = SELF))` for index builds (`CREATE INDEX ... WITH (ONLINE = ON)`) and supported `ALTER COLUMN` operations so the DDL aborts itself instead of piling up application queries behind `Sch-M`.
- **Metadata-only defaults:** Adding a `NOT NULL` column with a constant default is metadata-only in modern SQL Server Enterprise/Standard (2012+), whereas adding a nullable column is always metadata-only; changing data types or nullability generally requires a data-page scan/update.
- **Transaction log & Always On AG lag:** Batch backfills (e.g., `TOP (5000)` in a loop with `WAITFOR DELAY`), monitor log-space utilization and Availability Group redo queue (`sys.dm_hadr_database_replica_states`).

### Oracle
- **`DDL_LOCK_TIMEOUT`:** Default is `0` (immediate `ORA-00054: resource busy`). Set `ALTER SESSION SET DDL_LOCK_TIMEOUT = 5;` to wait briefly without hanging indefinitely.
- **Online DDL:** Adding a nullable column or a `NOT NULL` column with a constant default (11g+/12c+ metadata optimization) is fast; use `CREATE INDEX ... ONLINE` and `ALTER TABLE ... MOVE ONLINE` (Enterprise Edition) to avoid blocking DML.
- **Dropping columns:** Prefer `ALTER TABLE orders SET UNUSED (legacy_col);` (fast metadata hide, irreversible) during normal hours, and defer `DROP UNUSED COLUMNS CHECKPOINT 10000` to an off-peak maintenance window to avoid massive undo/redo spikes.
- **Invalidated PL/SQL & views:** DDL invalidates dependent packages/views; verify `DBA_OBJECTS WHERE STATUS = 'INVALID'` after schema changes.

Sources: Microsoft SQL Server `ALTER TABLE` / Online Index docs; Oracle Database SQL Language Reference (`ALTER TABLE`, Online DDL).
