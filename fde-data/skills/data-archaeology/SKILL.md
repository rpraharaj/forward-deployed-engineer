---
name: data-archaeology
description: "Reconstruct an undocumented physical data model from migrations, DDL, ORM code, active queries, and aggregate profiling, surfacing schema-vs-reality gaps, eras, triggers, semi-structured drift, and readers. Use when schemas are undocumented, columns disagree with contents, or before migrations or pipelines. Not for control flow (trace-the-flow), shared KPIs (semantic-modeling), ML fitness (data-readiness), or test fixtures (test-data-strategy)."
---

# Data archaeology

Working out what the data actually means rather than what the schema claims.

## Why this exists

In any mature system, the declared schema is an unreliable narrator. Nullable columns are never null; `NOT NULL` columns store empty strings or `1970-01-01` sentinels; enums contain values the code stopped writing years ago; foreign keys are omitted for performance and violated in production; JSONB or Parquet blobs silently change shape across releases; triggers, views, RLS policies, and CDC publications enforce hidden behavior invisible to application grep.

The gap between **what the schema permits**, **what the code queries**, and **what the data contains** is where migrations corrupt records and reports silently drift.

## When this applies / when it doesn't

- **Applies:** Undocumented schema or domain model; before `data-pipeline-work`, `db-change-management`, `historical-data-migration`, `semantic-modeling`, or `data-readiness`; columns whose names disagree with live values; hidden triggers/views/readers.
- **Doesn't apply:** Well-documented, actively governed schema; control-flow tracing (`trace-the-flow` if `fde-core` is installed); defining shared business metrics (`semantic-modeling`); evaluating ML/analytics fitness (`data-readiness`); generating test fixtures (`test-data-strategy` if `fde-core` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Data Model`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes. Keep personal emails, secrets, and raw customer rows out of artifacts (use `team:<role>` and synthetic examples). Prepare drafts by default; obtain explicit owner approval and query budgets before running aggregate SQL on production or replicas.
- **Inputs:** `<workspace>/02-system-map.md` *(if available)*; repository access; optional read-only aggregate access on an approved replica. Without DB access, work from migrations and code and mark runtime shape claims `[unverified]`.
- **Shape queries:** Read `references/data-shape.md` beside this skill before running any database aggregates.

## Procedure

### 1. Reconstruct declared schema and database-side objects

Read migrations **in chronological order** (not just the final schema dump) — a column added and later relaxed marks a failed domain assumption.

```bash
# 1) Enumerate migration history and SQL/DDL files (tracked files only)
git ls-files '*migration*' '*db/*' '*.sql' '*.ddl' | sort | tail -40

# 2) Detect top source extensions (case-folded) and bind EXT before searching
git ls-files | awk -F/ '{f=$NF; if (index(f,".")>1) {sub(/.*\./,"",f); print tolower(f)}}' | sort | uniq -c | sort -rn | head -15
# Example EXT=java, py, ts, cs, go — match both lower and upper case
git grep -inE "CREATE TABLE|CREATE VIEW|CREATE TRIGGER|Schema\(|DbSet|@Entity|BaseModel" -- "*.$EXT" "*.sql" "*.ddl" | head -40
```

Also inspect **database-side logic and governance** via catalog queries or DDL: triggers, views/materialized views, stored procedures/functions, row-level security (RLS) policies, and logical replication/CDC publications (`pg_trigger`, `pg_views`, `pg_proc`, `pg_policies`, `pg_publication` in PostgreSQL, or engine equivalents). Record any object that mutates rows or filters visibility outside application code.

### 2. Inspect active queries, soft-delete, and timezone conventions

Search the bound source extensions — never an unpruned `grep --include="*.*"` across vendored trees:

```bash
git grep -inE "SELECT |INSERT INTO|UPDATE .* SET|DELETE FROM" -- "*.$EXT" "*.sql" | head -40
git grep -inE "findBy|where\(|filter\(|\.query\(|deleted_at|is_deleted" -- "*.$EXT" | head -40
```

Look for:
- **Live literals:** enum values compared in code (often narrower than DB constraints).
- **Soft-delete conventions:** `deleted_at IS NULL`, `is_active`, or archive tables — and whether unique indexes or reporting queries forget the predicate.
- **Timezone and temporal semantics:** `TIMESTAMP` (naive) vs `TIMESTAMPTZ`, mixed UTC/local columns, date-only columns stored as midnight timestamps.

### 3. Profile live shape, semi-structured drift, and eras

Using approved aggregate queries from `references/data-shape.md` (with agreed `statement_timeout` and disclosure floor `HAVING COUNT(*) >= k`):
- Check row counts, distinct keys, null/empty/sentinel rates, and `MIN`/`MAX` `created_at` per enum value to uncover **historical eras**.
- For **JSONB, NoSQL documents, or lakehouse tables (Parquet/Delta/Iceberg)**, profile key presence and type drift by creation year/partition (see `references/data-shape.md` §5) and check schema-evolution logs (`DESCRIBE HISTORY` / catalog versions). Never dump raw document payloads.

### 4. Verify declared vs implied relationships and orphans

Foreign keys omitted for write throughput are frequently violated. Run aggregate orphan checks (`LEFT JOIN ... WHERE parent.id IS NULL`) for every implied relationship. Do **not** recommend deleting orphans on sight — they often encode purged accounts, pre-migration eras, or async out-of-order writes; investigate via `git-archaeology` *(if `fde-core` is installed)*.

### 5. Inventory downstream readers and hidden contracts

A schema is an interface. Identify BI dashboards, warehouse/CDC syncs, partner extracts, ML feature pipelines, and ad-hoc ops scripts (via DB roles/sessions, replication slots, and `02b-ownership.md` if available). Feed confirmed and `[unverified]` readers into `blast-radius` *(if `fde-core` is installed)*, `data-readiness`, and `semantic-modeling`.

**Stop** when grain, column reality, live vocabulary, historical eras, semi-structured drift, DB-side objects, implied relationships, and downstream readers are each `[confirmed]` or explicitly logged as `[unverified]` with an owner. Do not model tables outside the engagement scope.

## Output

Write to `<workspace>/traces/data-model-<area>.md`:

```markdown
---
type: Data Model
title: "Data Model — Orders & Billing (Synthetic Example)"
description: "Physical schema-vs-reality profile, historical eras, DB-side objects, and readers for the orders area."
tags: [data-archaeology, orders, schema]
status: draft
generated:
  by: fde-skills/data-archaeology
  at: "2026-04-10T09:00:00Z"
sources:
  - id: migrations
    resource: "repo:db/migrations/"
    title: "SQL migration sequence (001–048)"
  - id: replica-profile
    resource: "db:orders-replica-ro (2026-04-09, timeout=10s, k>=20)"
    title: "Approved aggregate shape queries"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/orders-svc@a1b2c3d
x-fde-confidence: "Schema/queries [confirmed]; replica aggregates [confirmed] on 2026-04-09; warehouse readers [unverified]."
x-fde-owner: "team:orders-platform"
x-fde-skill: data-archaeology
---

# Data model — Orders & Billing

## Executive verdict
`orders` (40.2M rows) carries two undocumented eras, an unenforced `customer_id` link with 1,412 orphans, a JSONB `metadata` schema break in 2023, and an active CDC publication feeding an unmapped warehouse role `[confirmed]`[^replica-profile]. Any migration or metric build must handle pre-2021 `PENDING_V1` rows, naive-timestamp `billed_at`, and soft-delete filtering (`deleted_at IS NULL`) before altering columns.

```mermaid
erDiagram
  CUSTOMERS ||--o{ ORDERS : "implied FK (1,412 orphans)"
  ORDERS ||--|{ ORDER_LINES : "declared FK"
  ORDERS ||--o{ PAYMENTS : "via order_id + trigger sync"
```

## Entities, DB-side objects & conventions
| Object | Kind | Rows / Scope | Grain / Behavior | Soft-delete & TZ | Confidence |
|---|---|---|---|---|---|
| `orders` | Table | 40.2M | 1 row per customer order | `deleted_at` (TIMESTAMPTZ); `billed_at` is **naive TIMESTAMP (local)** | `[confirmed]`[^replica-profile] |
| `trg_orders_audit` | Trigger | `AFTER UPDATE` | Writes `order_audit_log` outside app code | UTC trigger timestamp | `[confirmed]`[^migrations] |
| `pub_orders_cdc` | CDC Pub | `orders`, `order_lines` | Logical replication slot `wh_sync_01` | Streams hard deletes as tombstones | `[confirmed]`[^replica-profile] |

## Column reality & semi-structured drift
| Column / Path | Declared | Observed reality (`k >= 20`) | Note |
|---|---|---|---|
| `orders.postcode` | `VARCHAR(16) NOT NULL` | 3.2% `''` (empty string) | Used as "unknown" in pre-2021 rows `[confirmed]`[^replica-profile] |
| `orders.metadata` | `JSONB` | Keys `tax_code` (2019–2022) → `tax_lines[]` (2023+) | Nested array shape changed without version key `[confirmed]`[^replica-profile] |

## Live vocabulary & eras
| Era / Value | Count | First seen | Last seen | Still written? | Must handle |
|---|---|---|---|---|---|
| `PENDING_V1` (Era 1) | 240k | 2019-01 | 2021-03 | No — legacy | Yes — no `currency` column populated `[confirmed]`[^migrations] |
| `SETTLED` (Era 2) | 31.4M | 2021-04 | 2026-04 | Yes | Current live state `[confirmed]`[^replica-profile] |

## Implied relationships & downstream readers
| Source / Consumer | Target | Enforced / Access | Findings / Owner | Confidence |
|---|---|---|---|---|
| `orders.customer_id` | `customers.id` | No FK | 1,412 orphans (pre-2021 purge) | `[confirmed]`[^replica-profile] |
| Role `bi_readonly` | `orders`, `v_daily_sales` | Direct replica read | Owner `team:data-analytics` | `[unverified]` |

## Gaps and unknowns
- Exact downstream dashboards reading `pub_orders_cdc` (`wh_sync_01`) are `[unverified]` — owner: `team:data-platform`.
- Whether `billed_at` naive timestamps changed from `Europe/London` to `UTC` in 2022 is `[unverified]` — owner: `team:orders-platform`.

## Related concepts
- System topology: [/02-system-map.md](/02-system-map.md)
- Next: [/data/readiness-orders.md](/data/readiness-orders.md) (`data-readiness`) · [/data/semantics-orders.md](/data/semantics-orders.md) (`semantic-modeling`)

[^migrations]: `repo:db/migrations/`
[^replica-profile]: `db:orders-replica-ro (2026-04-09, timeout=10s, k>=20)`
```

## Common traps

- **Trusting the DDL over the data.** DDL states what is allowed today, not what older code wrote five years ago.
- **Unpruned `grep` across vendored files or wrong extensions.** Always use `git ls-files` + `git grep` bound to the detected `$EXT`.
- **Missing database-side logic.** Triggers, views, RLS policies, and CDC publications execute outside the application codebase and break silently on refactors.
- **Ignoring semi-structured drift and timezone/soft-delete conventions.** JSONB keys mutate across eras, naive timestamps mix timezones, and missing `deleted_at IS NULL` predicates double-count rows.
- **Dumping raw rows or omitting a disclosure floor.** Always aggregate with `HAVING COUNT(*) >= k` and a strict `statement_timeout`.
- **Cleaning up orphans on sight.** Orphans usually record a historical rule or purge; investigate before deleting.
