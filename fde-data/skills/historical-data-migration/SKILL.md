---
name: historical-data-migration
description: "Plan and rehearse multi-million-row cross-system legacy data migrations with extract profiling, cleansing rules, owner reject dispositions, ID crosswalks, staged mock loads, and throughput math. Use when moving historical records across platforms, replatforming ERP/CRM systems, or cleansing eras pre-go-live. Not for live DDL (db-change-management), switchover runbooks (cutover-plan), tie-outs (data-reconciliation), or recurring ETL (data-pipeline-work)."
---

# Historical data migration

Moving millions of messy, multi-era legacy records into a new system cleanly, measurably, and on schedule.

## Why this exists

Cross-system historical data migration is where replatform timelines quietly slip by months. Legacy systems accumulate decades of orphan keys, invalid postcodes, unclosed invoices, schema eras, and business workarounds that the target platform's validation rules will reject. Teams that treat migration as a one-shot script written two weeks before go-live discover at 2am that 14% of records fail validation, no one knows who owns the rejects, ID mappings were not saved for downstream systems, and the load takes 46 hours inside an 8-hour cutover window. Staged trial loads (`Mock 1 -> Mock 2 -> Dress Rehearsal`), explicit cleansing governance, immutable ID crosswalks, and throughput math turn migration risk into measured progress.

## When this applies / when it doesn't

- **Applies:** Multi-million-row cross-system migrations (legacy ERP/CRM/core-banking/monolith → target platform); historical data cleansing & reject governance; ID crosswalk design; staged mock loads and load-window sizing.
- **Doesn't apply:** Zero-downtime DDL on an existing live database (`db-change-management`); go-live traffic switchover and point-of-no-return runbook (`cutover-plan` if `fde-migration` is installed); formal System-A vs System-B tie-out sign-off (`data-reconciliation`); recurring analytics/CDC pipelines (`data-pipeline-work`).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Data Model`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep credentials, personal emails, and raw customer PII out of artifacts (use `team:<role>` and synthetic examples). Prepare drafts by default; never execute production extracts, bulk loads, or source-system cleansing writes without explicit written authorization and data-owner sign-off.
- **Inputs:** `<workspace>/traces/data-model-<area>.md` (`data-archaeology`, if available), target platform schema/API limits, retention policy (how many years of history must migrate vs archive), and named business data owners (`02b-ownership.md` if `fde-core` is installed).

## Procedure

### 1. Profile extracts and bound migration scope

Separate **active operational data** (open orders, active customers, current balances) from **closed historical records**. Confirm with legal/finance whether older years (e.g., > 3 years closed) belong in the live target platform or in a queryable read-only archive — migrating unnecessary history multiplies cleansing effort and cutover duration. Profile every in-scope entity by era (referencing `data-archaeology`) to surface nulls, duplicates, orphans, encoding issues, and format breaks before writing transforms.

### 2. Define dirty-data cleansing and exception disposition rules

Engineers must **never** silently drop failing rows or invent business defaults. For every defect class, record a written disposition approved by the business data owner:

| Disposition | When to use | Audit & ownership rule |
|---|---|---|
| **Fix in source** | Active customer/billing defects fixable before cutover | Owned by business ops; tracked by burn-down count across mock loads |
| **Deterministic transform rule** | Consistent legacy formatting/enum mapping (e.g., `UK` → `GB`) | Coded in versioned ETL + unit-tested; signed off by data owner |
| **Approved default / sentinel** | Missing non-critical historical field required by target schema | Explicitly approved in writing; tagged with migration metadata |
| **Quarantine / Exclude with waiver** | Corrupt or obsolete era rows (e.g., 2016 test accounts) | Routed to typed `migration_rejects` table with `reason_code`; written waiver required |

### 3. Design and govern the ID crosswalk table

Maintain an immutable, indexed **ID crosswalk** (`migration_crosswalk`) persisted outside ephemeral ETL memory:
- Required columns: `entity_type`, `legacy_system`, `legacy_id`, `target_id`, `batch_id`, `load_wave`, `source_checksum`, `migrated_at`.
- Used for: (a) idempotent delta reloads without duplicating records, (b) foreign-key resolution for child entities loaded in dependency order (Parent → Child → Transactions), (c) remapping downstream integrations/reports, and (d) audit traceability back to the legacy primary key.

```sql
CREATE TABLE migration_crosswalk (
  entity_type     VARCHAR(40)  NOT NULL,
  legacy_system   VARCHAR(40)  NOT NULL,
  legacy_id       VARCHAR(128) NOT NULL,
  target_id       VARCHAR(128) NOT NULL,
  load_wave       VARCHAR(32)  NOT NULL, -- bulk | delta_1 | final_delta
  source_checksum CHAR(64)     NOT NULL,
  migrated_at     TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (entity_type, legacy_system, legacy_id)
);

CREATE TABLE migration_rejects (
  entity_type VARCHAR(40)  NOT NULL,
  legacy_id   VARCHAR(128) NOT NULL,
  batch_id    VARCHAR(64)  NOT NULL,
  reason_code VARCHAR(64)  NOT NULL, -- e.g. ORPHAN_CUSTOMER, INVALID_CURRENCY
  disposition VARCHAR(32)  NOT NULL DEFAULT 'PENDING', -- FIX_SOURCE | DEFAULT | WAIVED
  owner_role  VARCHAR(64)  NOT NULL
);
```

### 4. Plan throughput, throttling, and load-window math

Calculate load duration explicitly before Mock 1 and replace estimates with measured timings after each mock:
- **Throughput formula:** `Estimated hours = Total rows / (Effective workers × Sustained rows/sec × 3600) + Index/FK rebuild + Reconciliation time`.
- **Target constraints:** Account for SaaS/API rate limits (requests/sec, bulk batch size), DB write IOPS, replica lag, trigger/webhook suppression (disable outbound customer emails/billing webhooks during historical loads!), and secondary index defer-and-rebuild where supported.
- **Wave split:** Separate **Historical Bulk Load** (days/weeks pre-cutover), **Incremental Delta Sync(s)** (shrinking lag), and **Final Delta** (must fit comfortably inside the `cutover-plan` window with >= 2× safety margin).

### 5. Execute staged trial loads (Mock 1 → Mock 2 → Dress Rehearsal)

Never go straight from unit tests to production cutover:
- **Mock 1 (Schema & volume smoke):** Full production-volume anonymized/approved copy; discovers structural rejects, throughput bottlenecks, and missing crosswalks.
- **Mock 2 (Cleansing & delta rehearsal):** Re-run after business ops burns down source defects; exercises bulk + delta sync + `data-reconciliation` tie-out.
- **Dress Rehearsal (Full timed dry-run):** Exact production runbook, operators, final-delta timing, and sign-off gates; outputs become the authoritative timings for `cutover-plan` *(if `fde-migration` is installed)*.

### 6. Hand off to `data-reconciliation` and `cutover-plan`

Every trial load ends with a formal tie-out in `data-reconciliation` (counts, sums, row hashes, waiver tracking). Feed the verified final-delta duration, reject threshold, and crosswalk freeze procedure directly into `cutover-plan`.

**Stop** when migration scope, dependency load order, cleansing dispositions, crosswalk schema, throughput math, and Mock 1/2/Dress Rehearsal exit gates are documented and owned — or blocking gaps are logged as `[unverified]`.

## Output

Write to `<workspace>/data/migration-<name>.md`:

```markdown
---
type: Data Model
title: "Historical Data Migration — Legacy ERP to Cloud Billing (Synthetic Example)"
description: "Scope, cleansing dispositions, ID crosswalk, throughput math, and staged mock-load gates for 18.4M legacy records."
tags: [historical-data-migration, cleansing, crosswalk, mock-loads]
status: draft
generated:
  by: fde-skills/historical-data-migration
  at: "2026-04-10T15:00:00Z"
sources:
  - id: data-model
    resource: "/traces/data-model-orders.md"
    title: "Data archaeology profile of legacy ERP eras"
  - id: mock1-log
    resource: "etl:runs/mock-1-2026-04-02"
    title: "Mock 1 full-volume trial load metrics"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/migration-etl@b7c8d9e
x-fde-confidence: "Entity volumes and Mock 1 timings [confirmed]; API burst-limit increase [unverified] pending vendor ticket."
x-fde-owner: "team:data-migration"
x-fde-skill: historical-data-migration
---

# Historical data migration — Legacy ERP to Cloud Billing

## Executive verdict
Migrating 18.4M active and 3-year historical records (archiving 29M pre-2023 closed records to cold parquet) is feasible within a 6-hour bulk + 18-minute final-delta window once 1,412 orphan customers are remediated and the vendor raises bulk API throughput from 250 to 800 rows/sec `[confirmed]`[^mock1-log]. Outbound webhooks and billing emails **must remain suppressed** across all load waves.

```mermaid
flowchart LR
  EXT["Extract & Era Profile"] --> CLN["Cleansing + Reject Queue"]
  CLN -->|valid| XW["ID Crosswalk (Parent->Child)"]
  CLN -->|invalid| REJ["migration_rejects (Biz Owner)"]
  XW --> M1["Mock 1 -> Mock 2 -> Dress Rehearsal"]
  M1 --> REC["data-reconciliation Tie-Out"]
  REC --> CUT["cutover-plan Final Delta"]
```

## Entity scope, dependency order & throughput math
| Wave / Order | Entity | Scope (Rows) | Archive (>3y) | Target Method & Rate | Est. Bulk Time | Final Delta (24h) |
|---|---|---|---|---|---|---|
| 1 | `Customers` | 1.2M active | 0.9M archived | Bulk API (800 r/s, 4 workers) | 25m `[confirmed]`[^mock1-log] | 2m |
| 2 | `Subscriptions` | 2.4M | 1.8M archived | Bulk API (600 r/s, 4 workers) | 67m `[confirmed]`[^mock1-log] | 4m |
| 3 | `Invoices` | 14.8M (2023+) | 26.3M archived | Direct staging COPY (1,200 r/s) | 3h 25m `[confirmed]`[^mock1-log] | 12m |

## Dirty-data cleansing & exception dispositions
| Defect class | Observed count | Disposition | Approved rule / Owner |
|---|---|---|---|
| Missing `country_code` (pre-2021) | 18,420 | Deterministic rule | Derive from `tax_jurisdiction`; else quarantine (`team:finance-ops`) `[confirmed]`[^data-model] |
| Orphan `orders.customer_id` | 1,412 | Fix in source / Waiver | 1,380 purged test accounts → exclude with waiver; 32 active → fix in ERP (`team:billing-ops`) |
| Invalid email syntax | 4,110 | Approved default | Store in `legacy_contact_note`, leave `billing_email = NULL`, flag for ops outreach (`team:cs-ops`) |

## ID crosswalk contract & staged trial-load gates
- **Crosswalk table:** `migration_crosswalk(entity_type, legacy_system, legacy_id, target_id, batch_id, source_checksum, migrated_at)` with unique index on `(entity_type, legacy_system, legacy_id)`.
- **Staged gates:**
  - **Mock 1 (Done 2026-04-02):** 2.1% reject rate; 6h 10m bulk; identified credit-memo bug `[confirmed]`[^mock1-log].
  - **Mock 2 (Target 2026-04-16):** Gate = reject rate `< 0.1%`, 0 unexplained variances in `data-reconciliation`, webhooks verified suppressed.
  - **Dress Rehearsal (Target 2026-04-28):** Gate = Final delta `< 20m` (2× margin on 45m window), 100% Finance tie-out sign-off.

## Gaps and unknowns
- Vendor confirmation of 800 rows/sec bulk API quota increase (ticket `VEND-4419`) is `[unverified]` — owner: `team:platform-vendor`.
- Cold archive query format (Parquet vs DuckDB) for 26.3M pre-2023 invoices awaits Audit approval `[unverified]` — owner: `team:finance-ops`.

## Related concepts
- Physical source profile: [/traces/data-model-orders.md](/traces/data-model-orders.md) (`data-archaeology`)
- Tie-out sign-off: [/data/reconciliation-erp-billing.md](/data/reconciliation-erp-billing.md) (`data-reconciliation`)
- Go-live switchover: [/runbooks/cutover-billing.md](/runbooks/cutover-billing.md) (`cutover-plan`)

[^data-model]: `/traces/data-model-orders.md`
[^mock1-log]: `etl:runs/mock-1-2026-04-02`
```

## Common traps

- **Migrating every row since 1998 by default.** Archive closed history where permitted; migrating dead decades doubles cleansing cost and blows cutover windows.
- **Silently dropping or guessing defaults for dirty rows.** Every exception needs a named business-owner disposition and an auditable reject table.
- **Forgetting to persist the ID crosswalk.** Without `(legacy_id -> target_id)`, delta loads duplicate rows and auditors cannot trace balances back to source.
- **Triggering live notifications, invoices, or webhooks during bulk load.** Always verify side-effect suppression before Mock 1 and Production load.
- **Extrapolating load time from 1,000 rows.** Index growth, API throttling, lock contention, and network overhead are non-linear; measure at full volume.
- **Skipping Mock 2 or Dress Rehearsal.** Mock 1 finds defects; Mock 2 proves the fixes; Dress Rehearsal proves the clock.
