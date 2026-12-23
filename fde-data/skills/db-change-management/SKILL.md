---
name: db-change-management
description: "Plan and rehearse zero-downtime live schema changes with expand-and-contract, non-blocking locks and constraints, batched backfills, deploy ordering, and engine safeguards. Use before altering, indexing, constraining, or dropping columns on a live production database or large replicated table. Not for system switchovers (cutover-plan), runtime EOL upgrades (dependency-upgrade), schema discovery (data-archaeology), or bulk migrations (historical-data-migration)."
---

# Database change management

Changing a live production schema without locking out traffic or breaking rolling deploys.

## Why this exists

Schema changes fail in ways unit tests never catch. A migration that finishes in 40 ms on staging can hold an exclusive lock for 11 minutes on a 40M-row production table while every request queues behind it. Equally common is deploy-order breakage: new application pods run alongside old pods during a rolling deploy, so any migration that renames, narrows, or drops a column in one step breaks half the fleet. Expand-and-contract, bounded lock timeouts, non-blocking constraints, batched backfills, and volume rehearsal turn database outages into boring, independently reversible steps.

## When this applies / when it doesn't

- **Applies:** Any DDL on a live production table; adding/altering/dropping columns, indexes, constraints, or FKs on large or replicated tables; changes requiring explicit app-vs-schema deploy ordering or reversibility.
- **Doesn't apply:** Greenfield tables with no data/users; full system-to-system swap (`cutover-plan` if `fde-migration` is installed); runtime/library version upgrades (`dependency-upgrade` if `fde-migration` is installed); physical schema discovery (`data-archaeology`); cross-system bulk data migration (`historical-data-migration`).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). When appending to `<workspace>/runbooks/deploy-<change>.md`, **if the target runbook does not exist yet, create it with full valid OKF v0.3 frontmatter (`type: Runbook`, `title`, `description`, `tags`, `status` incl. `deprecated`/`superseded_by`, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`) before adding the schema section**; if it already exists, preserve all existing frontmatter, unknown `x-*` keys, and prior sections while updating `generated.at` and `sources`. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep credentials and PII out of artifacts (use `team:<role>`). Prepare drafts by default; never execute production DDL or backfills without explicit authorization and change-control approval.
- **Inputs:** `<workspace>/traces/data-model-<area>.md` (`data-archaeology`), `<workspace>/06-blast-radius-*.md` *(if `fde-core` is installed)*, production engine/version and table stats (from catalog/replica — **never** classify locks from staging). Read `references/engine-notes.md` beside this skill for the detected engine.

## Procedure

### 1. Gather real production dimensions and engine version

Inspect catalog statistics or an approved read replica (with `statement_timeout`) for exact engine + minor version, row count, table/index size, write TPS, read replicas, CDC/logical replication slots, and long-running reporting jobs. If production volume cannot be obtained, **stop**, record the gap in `00b-access.md` *(if `fde-core` is installed)*, and do not classify lock risk from staging.

### 2. Classify locks, non-blocking patterns, and engine hazards

Verify every DDL statement against `references/engine-notes.md` for your exact engine/version:
- **Metadata-only ≠ lock-free:** Adding a nullable column still acquires `ACCESS EXCLUSIVE` (PostgreSQL), exclusive MDL (MySQL), or `Sch-M` (SQL Server). Always enforce short transactions with explicit lock/statement timeouts (`lock_timeout`, `lock_wait_timeout`, `WAIT_AT_LOW_PRIORITY`, `DDL_LOCK_TIMEOUT`) and abort/backoff on contention.
- **Two-phase non-blocking constraints:** Never add a validated `CHECK`, `FOREIGN KEY`, or `NOT NULL` scan under an exclusive lock on a large table. Use `ADD CONSTRAINT ... NOT VALID` (metadata-only) followed by a separate `VALIDATE CONSTRAINT` (`SHARE UPDATE EXCLUSIVE` in PostgreSQL) — or engine-equivalent online validation.
- **`CREATE INDEX CONCURRENTLY` hazards:** Cannot run inside a transaction block; failure leaves an `INVALID` index that degrades writes without serving reads. Always inspect catalog validity (`pg_index.indisvalid`) and drop invalid indexes concurrently. On MySQL rewrites, use `gh-ost`/`pt-online-schema-change` rather than `ALGORITHM=COPY`.

### 3. Sequence via expand-and-contract across separate deploys

Never rename or rewrite in place. Every step must remain compatible with **both old and new application versions** running concurrently during a rolling deploy:

1. **Expand (schema):** Add new nullable column/table (bounded lock timeout).
2. **Dual-write (app):** Deploy code writing both old and new columns (reads still from old).
3. **Backfill (data):** Populate historical rows in resumable PK-bounded batches.
4. **Migrate reads (app):** Deploy code reading new column (still dual-writing).
5. **Stop writing old (app):** Deploy code writing **only** the new column (legacy column now unused).
6. **Contract (schema, deferred):** Drop legacy column/table only after verifying zero readers/writers across a soak window (one-way door).

### 4. Check rolling-deploy ORM, connection-pool, and CDC hazards

- **ORM / PgBouncer / `SELECT *`:** Audit for `SELECT *`, ORM column caches (Hibernate/ActiveRecord/Prisma), and PgBouncer transaction-pooling prepared-statement plan caches (`cached plan must not change result type`) before adding or dropping columns.
- **CDC & logical replication:** Logical replication (Debezium, pglogical, DMS) often does not auto-replicate DDL and requires valid `REPLICA IDENTITY` and updated column lists. Coordinate subscriber/connector schemas before publisher DDL.

### 5. Design batched backfills with bloat, WAL, and lag controls

Never run a single-statement `UPDATE` across millions of rows. Backfill in PK-range batches (e.g., 5k–10k rows), commit every batch, sleep between chunks, make the cursor resumable, and enforce live abort triggers on:
- **Replication lag** (physical and logical/CDC slots)
- **Autovacuum / dead-tuple bloat & WAL generation rate** (PostgreSQL MVCC dead tuples, MySQL undo/redo spikes, SQL Server log fullness)
- **Lock-wait queue depth** on the target table

### 6. State reversibility honestly and rehearse at production volume

Distinguish additive rollback (roll back app, **leave** the new column intact so newly written values are not lost) from destructive DDL (**one-way door** — "restore from backup" is only valid with a tested RTO). Rehearse the exact script on a production-sized copy and record measured timings, peak replica lag, and bloat; if no prod-sized copy exists, mark durations `[unverified]`.

**Stop** when every DDL statement has verified engine-specific lock behavior, a 6-step expand/contract deploy order (including stop-writing before drop), ORM/CDC checks, backfill abort thresholds, and rehearsal results (or explicit `[unverified]` gaps).

## Output

Append to `<workspace>/runbooks/deploy-<change>.md` (creating it with valid OKF v0.3 frontmatter if absent) and summarize in `<workspace>/06b-change-log.md`:

```markdown
---
type: Runbook
title: "Deploy Runbook — Orders Currency Column Migration (Synthetic Example)"
description: "Six-step expand-and-contract zero-downtime PostgreSQL 16 schema migration for orders.currency_code."
tags: [db-change-management, postgresql, zero-downtime, expand-contract]
status: draft
generated:
  by: fde-skills/db-change-management
  at: "2026-04-10T12:00:00Z"
sources:
  - id: engine-stats
    resource: "db:orders-replica-ro (PG 16.4, 2026-04-09)"
    title: "Production catalog stats and replication topology"
  - id: rehearsal
    resource: "db:orders-clone-40m (2026-04-09)"
    title: "Production-volume rehearsal timings"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/orders-svc@a1b2c3d
x-fde-confidence: "PG 16.4 lock behavior & 40M-row rehearsal [confirmed]; BI downstream SELECT * audit [inferred]."
x-fde-owner: "team:orders-platform"
x-fde-skill: db-change-management
---

# Deploy Runbook — Orders Currency Column Migration

## Executive verdict
Migrating `orders.legacy_curr` → `orders.currency_code` (40.2M rows, 12 GB, PostgreSQL 16.4, 2 streaming replicas + Debezium CDC) is safe without downtime across **6 separate deploys** `[confirmed]`[^engine-stats]. Rehearsal on a 40M-row clone completed the batched backfill in 94 min with 4s peak replica lag `[confirmed]`[^rehearsal]; Step 6 (`DROP`) is deferred 30 days as a one-way door.

```mermaid
flowchart LR
  S1["1. Schema: ADD NULLABLE"] --> S2["2. App: Dual-Write"]
  S2 --> S3["3. Data: Batched Backfill + NOT VALID->VALIDATE"]
  S3 --> S4["4. App: Read New Col"]
  S4 --> S5["5. App: Stop Writing Legacy"]
  S5 -->|30d soak + 0 readers| S6["6. Schema: DROP Legacy (One-Way Door)"]
```

## Schema change — `orders.currency_code`
**Table:** `orders` · **Rows:** 40.2M · **Size:** 12 GB · **Engine:** PostgreSQL 16.4 `[confirmed]`[^engine-stats]
**Replication & CDC:** 2 streaming replicas + `pub_orders_cdc` (subscriber column added first) · **ORM/Pool:** PgBouncer transaction mode (`SELECT *` removed in PR #811)

| # | Deploy | Operation | Duration (rehearsed) | Lock & Safeguard | Reversible? |
|---|---|---|---|---|---|
| 1 | Schema | `ADD COLUMN currency_code char(3) NULL` | 0.2s `[confirmed]`[^rehearsal] | `ACCESS EXCLUSIVE`; `lock_timeout='2s'`, `statement_timeout='10s'` | Yes (app rolls back; leave col) |
| 2 | App | Deploy dual-write to `legacy_curr` + `currency_code` | — | Rolling-deploy safe | Yes |
| 3 | Data + Schema | PK-batched backfill (10k rows, 200ms sleep) + `CHECK (currency_code IS NOT NULL) NOT VALID` → `VALIDATE CONSTRAINT` + `CREATE INDEX CONCURRENTLY` | 94m backfill, 6m validate `[confirmed]`[^rehearsal] | `ROW EXCLUSIVE` per batch; `SHARE UPDATE EXCLUSIVE` validate/index; verify `indisvalid=true` | Resumable / drop index concurrently |
| 4 | App | Deploy reads from `currency_code` (still dual-writing) | — | Rolling-deploy safe | Yes |
| 5 | App | **Deploy stop writing `legacy_curr`** (writes `currency_code` only) | — | Old pods drained before Step 6 | Yes (re-enable dual-write) |
| 6 | Schema | *(Deferred 30d)* `DROP COLUMN legacy_curr` | 0.2s `[confirmed]`[^rehearsal] | `ACCESS EXCLUSIVE`, `lock_timeout='2s'`; 0 readers verified | **NO — one-way door** |

### Monitoring & abort thresholds during backfill
- Streaming & logical/CDC replica lag > `30s` → pause cursor automatically.
- Lock wait on `orders` > `5s` or dead-tuple bloat > `15%` (`n_dead_tup`) → throttle batch size and run `VACUUM orders`.
- WAL rate > `80 MB/s` → double sleep interval.

## Gaps and unknowns
- Ad-hoc Finance SQL scripts using `SELECT * FROM orders` on `bi_readonly` are `[unverified]` — owner: `team:data-analytics` (must confirm before Step 6).

## Related concepts
- Physical model: [/traces/data-model-orders.md](/traces/data-model-orders.md) (`data-archaeology`)
- Engine rules: `references/engine-notes.md` (bundled with this skill)

[^engine-stats]: `db:orders-replica-ro (PG 16.4, 2026-04-09)`
[^rehearsal]: `db:orders-clone-40m (2026-04-09)`
```

## Common traps

- **Skipping "Stop writing legacy column" before `DROP`.** Dropping a column while app code still writes to it causes an immediate production outage.
- **Assuming metadata-only DDL is lock-free.** `ACCESS EXCLUSIVE` / MDL / `Sch-M` waits behind long queries and blocks all traffic behind it without a strict lock timeout.
- **Validating constraints or creating indexes with blocking DDL.** Always use `NOT VALID` → `VALIDATE CONSTRAINT`, `CREATE INDEX CONCURRENTLY` (checking `indisvalid`), or `ALGORITHM=INSTANT` / `gh-ost`.
- **Single-statement backfill or ignoring autovacuum bloat & WAL.** Blows up dead tuples, stalls replicas, and breaks read-your-writes.
- **Forgetting ORM column caches, PgBouncer prepared statements, `SELECT *`, and CDC subscribers.** All four break silently during rolling deploys.
- **Classifying lock risk from staging.** Staging volume hides non-linear lock, bloat, and WAL behavior.
