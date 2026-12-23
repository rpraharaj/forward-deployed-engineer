---
name: data-pipeline-work
description: "Design, fix, or backfill ETL, ELT, CDC, and dbt/lakehouse pipelines with end-to-end lineage, idempotency, late/duplicate handling, quarantine thresholds, FinOps guardrails, and reconciliation. Use when pipelines produce wrong numbers, need backfilling, or break on CDC or schema drift. Not for CI/CD failures (ci-forensics), shared KPI governance (semantic-modeling), schema discovery (data-archaeology), or outages (incident-triage)."
---

# Data pipeline work

Where the failure mode is a silent wrong number, not a loud crash.

## Why this exists

Pipelines fail differently from transactional services: **they keep running and write plausible wrong answers.** Nobody notices until month-end, a customer invoice dispute, or a regulatory audit. Furthermore, re-running a pipeline is routine — backfills, late arrivals, schema drift recovery, and bug fixes all replay history. Turning silent decay into loud, bounded failure requires deterministic idempotent transforms, explicit quarantine rules, cost-guarded backfills, and automated source-to-target reconciliation.

## When this applies / when it doesn't

- **Applies:** Building or changing ETL/ELT, CDC, dbt, or lakehouse pipelines; diagnosing wrong/drifting report numbers; planning multi-month backfills; stabilizing incremental merges, tombstones, or bad-record handling.
- **Doesn't apply:** CI/CD build or test pipeline failures (`ci-forensics` if `fde-operate` is installed); defining cross-team business metric contracts (`semantic-modeling`); reconstructing an undocumented source schema (`data-archaeology`); assessing use-case data fitness (`data-readiness`); active production outages (`incident-triage` if `fde-core` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Execution Trace`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes. Keep credentials, personal emails, and raw PII out of artifacts (use `team:<role>`). Prepare drafts by default; obtain explicit authorization before executing production backfills, DDL, or schedule changes.
- **Inputs:** `<workspace>/traces/data-model-<area>.md` (`data-archaeology`, if available), `<workspace>/data/semantics-<domain>.md` (`semantic-modeling`, if available), `<workspace>/02-system-map.md` *(optional)*, plus orchestrator/dbt/CDC configs.

## Procedure

### 1. Map end-to-end lineage and grain changes

Trace every hop: source → ingestion/CDC → staging → incremental transform → mart → consumer. At each hop record filter predicates, joins, aggregation keys, **exact grain transitions**, and the designated **source of truth**. Nearly every disputed figure originates at an undocumented grain change or fan-out join.

### 2. Audit CDC and ingestion failure modes

For streaming or CDC pipelines (Debezium, DMS, Fivetran, Kafka Connect), verify handling of four classic failure modes:
- **Out-of-order events:** Compare source commit LSN / event sequence (`_source_lsn`, `updated_at`), never arrival time, so older retries cannot overwrite newer state.
- **Tombstones & hard deletes:** Verify whether source deletes emit tombstone messages, soft-delete flags, or vanish silently; ensure downstream merges honor deletes rather than leaving stale rows.
- **Upstream schema drift:** Define behavior on added/widened/dropped columns (schema registry compatibility mode, additive evolution vs fail-closed quarantine).
- **Snapshot-to-WAL/binlog handoff:** Confirm initial snapshot LSN overlap is deduplicated idempotently so rows modified during the snapshot are neither dropped nor duplicated.

### 3. Design deterministic dbt/lakehouse incremental transforms

Every step must be safe to re-run for any historical window:
- **Incremental strategy:** Choose `merge` (upsert on natural/surrogate key) or bounded `delete+insert` / `insert_overwrite` by partition. Never use bare append on re-runnable jobs.
- **Watermarks & lookback windows:** Parameterize the run window (`--vars '{"run_date":"2026-04-09"}'`) — forbid wall-clock `NOW()`/`CURRENT_DATE` inside transforms. Use an explicit lookback window (e.g., `3 days`) when late-arriving facts restate open periods, or document period-freeze rules.
- **History modeling (SCD Type 1 vs Type 2):** State explicitly whether mutable dimensions overwrite in place (Type 1, altering historical joins) or version with `[valid_from, valid_to)` (Type 2, preserving point-in-time attribution — align with `semantic-modeling`).

### 4. Enforce quarantine/DLQ and bad-record thresholds

Never silently drop malformed rows, unmapped foreign keys, or cast failures:
- Route rejected records to a typed quarantine/DLQ table with `source_pk`, `error_code`, `ingested_at`, and `batch_id` (no unmasked PII in logs).
- Set explicit **circuit-breaker thresholds** (e.g., abort and page if reject rate > `0.1%` or > `500` rows in a batch) and name the owner who replays or resolves quarantined rows.

### 5. Build in-pipeline assertions and attested reconciliation

Pair stage assertions (non-null PKs, uniqueness, bounded row-count delta, sum conservation) with scheduled source-to-target reconciliation. Store the repeatable reconciliation query/script under `<workspace>/references/` (for example `<workspace>/references/reconcile-<name>.sql`) and document it as an **`Attested Computation`** (runtime, parameters, executor, tolerance) so reruns verify deterministically rather than re-inventing SQL. For large one-time cutover tie-outs, hand off to `data-reconciliation`.

### 6. Plan backfills with FinOps compute guardrails

Treat backfills as production operations:
- **Dry-run & cost cap first:** Run `EXPLAIN`, BigQuery `--dry_run`, or Snowflake/Spark partition-pruning checks to verify **bytes scanned** and confirm partition/cluster predicates are not defeated by functions (`DATE(ts)` on a partitioned column).
- **Batching & concurrency:** Bound slice size (e.g., 7-day chunks), warehouse/cluster tier, and max parallelism so backfills do not starve live SLAs or blow monthly compute budgets.
- **Verify by reconciliation, never job exit status.** Notify every downstream consumer before corrected numbers land; check `data-readiness` if downstream ML/automation consumes the output.

**Stop** when lineage, CDC/incremental mechanics, quarantine thresholds, reconciliation attester, FinOps backfill bounds, and consumers are all `[confirmed]` or logged as `[unverified]` gaps with owners.

## Output

Write to `<workspace>/traces/pipeline-<name>.md`:

```markdown
---
type: Execution Trace
title: "Pipeline — Daily Net Revenue (Synthetic Example)"
description: "End-to-end CDC, dbt incremental, quarantine, FinOps backfill, and reconciliation spec for daily_net_revenue."
tags: [data-pipeline, cdc, dbt, reconciliation]
status: draft
generated:
  by: fde-skills/data-pipeline-work
  at: "2026-04-10T10:00:00Z"
sources:
  - id: dbt-models
    resource: "repo:analytics/models/marts/fct_daily_revenue.sql"
    title: "dbt incremental revenue mart"
  - id: cdc-cfg
    resource: "repo:infra/debezium/orders-connector.json"
    title: "Debezium PostgreSQL connector config"
  - id: reconcile-sql
    resource: "/references/reconcile-daily-revenue.sql"
    title: "Attested daily source-vs-mart reconciliation query"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/analytics@f4e5d6c
x-fde-confidence: "dbt SQL and CDC config [confirmed]; BI dashboard list [inferred]; backfill BigQuery bytes [unverified] until dry-run."
x-fde-owner: "team:data-platform"
x-fde-skill: data-pipeline-work
---

# Pipeline — Daily Net Revenue

## Executive verdict
The `daily_net_revenue` pipeline silently under-reports by 1.4% on restated refunds because Debezium tombstones are ignored during `merge` and the incremental filter uses `CURRENT_DATE` instead of a parameterized run window `[confirmed]`[^dbt-models][^cdc-cfg]. Fixing both requires a 90-day partitioned backfill (dry-run capped at 180 GB scanned) and an automated daily reconciliation attester.

```mermaid
flowchart LR
  SRC["Postgres orders (SoT)"] -->|Debezium WAL| RAW["raw.orders_cdc"]
  RAW -->|dedupe LSN + DLQ| STG["stg_orders (SCD1)"]
  STG -->|delete+insert 3d lookback| MART["fct_daily_revenue"]
  RAW -->|malformed/orphan| DLQ["quarantine.orders_dlq"]
  MART --> BI["Finance Dashboard"]
```

## Lineage, incremental strategy & CDC mechanics
| # | Stage | Strategy / CDC Rule | Grain | Idempotent | Confidence |
|---|---|---|---|---|---|
| 1 | `raw.orders_cdc` | Debezium WAL + snapshot dedupe on `(order_id, _lsn)` | 1 per event | Yes | `[confirmed]`[^cdc-cfg] |
| 2 | `stg_orders` | `merge` on `order_id`, `_op='d'` sets `is_deleted=true` | 1 per order | Yes | `[confirmed]`[^dbt-models] |
| 3 | `fct_daily_revenue` | `delete+insert` on `booking_date`, **3-day lookback**, dim join via SCD2 | 1 per region/day | Yes (after fix) | `[confirmed]`[^dbt-models] |

## Quarantine, assertions & attested reconciliation
| Control | Threshold / Tolerance | Action | Attester / Target |
|---|---|---|---|
| `quarantine.orders_dlq` | Rejects > 0.1% or > 500 rows/run | Fail DAG + page `team:data-platform` | `dbt test` + DLQ table |
| Daily count & net EUR sum | Count delta = `0`; EUR delta ≤ `0.01` | Alert `#data-oncall` | `/references/reconcile-daily-revenue.sql` (`Attested Computation`, Snowflake `WH_RECON_XS`, param `run_date`)[^reconcile-sql] |

## Backfill & FinOps guardrails
- **Range & batches:** 2026-01-01 → 2026-04-09 in 7-day slices (14 runs), max concurrency `2`.
- **Compute guardrail:** Verified partition pruning on `booking_date` (`EXPLAIN` confirms 0 full-table scans); dry-run estimate `12.4 GB/slice` (~`174 GB` total, budget cap `250 GB`) `[unverified: dry-run pending prod warehouse role]`.
- **Consumers notified:** Finance Reporting (`team:finance-ops`) before corrected figures publish.

## Gaps and unknowns
- Upstream `orders` hard-delete retention in legacy purge job is `[unverified]` — owner: `team:orders-platform`.
- Secondary Looker explores reading `fct_daily_revenue` are `[inferred]` from folder permissions — owner: `team:data-analytics`.

## Related concepts
- Physical model: [/traces/data-model-orders.md](/traces/data-model-orders.md) (`data-archaeology`)
- Metric contract: [/data/semantics-revenue.md](/data/semantics-revenue.md) (`semantic-modeling`)
- Fitness check: [/data/readiness-forecasting.md](/data/readiness-forecasting.md) (`data-readiness`)

[^dbt-models]: `repo:analytics/models/marts/fct_daily_revenue.sql`
[^cdc-cfg]: `repo:infra/debezium/orders-connector.json`
[^reconcile-sql]: `/references/reconcile-daily-revenue.sql`
```

## Common traps

- **Ignoring CDC tombstones and out-of-order LSNs.** Deleted rows linger forever in the warehouse and retries clobber newer updates.
- **Wall-clock functions (`NOW()`, `CURRENT_DATE`) in transforms.** Makes backfills non-deterministic and impossible to reconcile.
- **Silently dropping bad rows.** Without a quarantine table and abort threshold, 2% silent data loss looks green in the orchestrator.
- **Unbounded backfills defeating partition pruning.** Wrapping a partition column in a cast or timezone function triggers full scans and surprise cloud bills.
- **Changing metric semantics quietly.** Even fixing a bug shifts executive numbers; align with `semantic-modeling` and notify consumers first.
- **Verifying a backfill by job completion.** Exit code `0` proves the job ran, not that the numbers match the source of truth.
