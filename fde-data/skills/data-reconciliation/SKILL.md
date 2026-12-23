---
name: data-reconciliation
description: "Run an auditable System-A vs System-B tie-out with population key-set diffing, aggregate and row-hash checksums, field-level tolerances, discrepancy taxonomy, root-cause sampling, and Finance/Audit sign-off. Use during migrations, ERP/billing integrations, pipeline rewrites, or AI baselines. Not for recurring ETL work (data-pipeline-work), bulk loads (historical-data-migration), metric contracts (semantic-modeling), or test plans (verification-plan)."
---

# Data reconciliation

Proving two systems agree to the cent — and accounting for every single variance that does not.

## Why this exists

"The load finished with zero errors" is not proof that a migration, ERP sync, or pipeline rewrite is correct. Aggregate totals alone can also lie: a `+$50,000` duplicated invoice and a `-$50,000` dropped credit memo net to `$0.00` variance while corrupting two customer accounts. Auditable reconciliation compares **populations (key sets)**, **aggregates**, and **field-level row hashes** at an aligned cutoff, classifies every variance by root cause, and produces a repeatable `Attested Computation` sign-off pack that Finance, Audit, and release owners can approve with confidence.

## When this applies / when it doesn't

- **Applies:** System-A vs System-B tie-outs for migrations, cutovers, ERP/billing integrations, warehouse/pipeline rewrites, shadow-run parity, or AI-vs-human baseline validation; producing a Finance/Audit sign-off pack.
- **Doesn't apply:** Building or debugging ongoing ETL/CDC pipelines (`data-pipeline-work`); planning bulk extract/cleansing/trial loads (`historical-data-migration`); agreeing shared business metric formulas (`semantic-modeling`); software test plans (`verification-plan` if `fde-core` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Data Model`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep personal emails, credentials, and raw customer PII out of workspace artifacts (use synthetic IDs or aggregate counts, and `team:<role>` / `human:<approved-reviewer-id>` for sign-offs). Prepare drafts by default; obtain explicit owner approval before signing off waivers or promoting a cutover.
- **Inputs:** Designated System A (authoritative baseline) and System B (target/new), ID crosswalk (`<workspace>/data/migration-<name>.md` if available), metric contract (`<workspace>/data/semantics-<domain>.md` if available), agreed snapshot cutoff timestamp/LSN, and read-only access to both sides.

## Procedure

### 1. Align population, cutoff, and key mapping

Never compare moving targets. Lock an exact cutoff boundary (`as_of_ts` / LSN / accounting period close) on both systems, apply the agreed ID crosswalk (`legacy_id -> target_id`), and compute the **key-set symmetric difference**:
- **Left-only (in A, missing in B):** Dropped records, filter mismatches, or quarantined rejects.
- **Right-only (in B, missing in A):** Phantom inserts, test data, or unmigrated deletes.
- **Duplicates on either side:** Non-unique keys that inflate totals or mask missing rows.

### 2. Run aggregate and canonical row-hash tie-outs

Compare across three progressively tighter layers so offsetting errors cannot hide:
1. **Layer 1 — Population & counts:** Total rows, distinct keys, counts by status/era/currency.
2. **Layer 2 — Signed & absolute measures:** Sum of debits, credits, net amount, tax, and **`SUM(ABS(amount))`** (prevents `+X` and `-X` netting to zero).
3. **Layer 3 — Canonical field-level hash:** Normalize strings (trim/case), dates (UTC ISO-8601), and decimals (fixed scale) on both sides, compute a deterministic per-row hash (`SHA-256` / `MD5`), and compare hashes for matched keys.

```sql
-- Reusable tie-out core (store in <workspace>/references/reconcile-<name>.sql)
WITH a AS (
  SELECT xw.target_id AS k, src.amount_cents,
         SHA256(CONCAT_WS('|', UPPER(TRIM(src.status)), src.currency, CAST(src.amount_cents AS VARCHAR))) AS row_hash
  FROM sys_a_invoices src JOIN migration_crosswalk xw ON src.id = xw.legacy_id
  WHERE src.updated_at <= :cutoff_ts
),
b AS (
  SELECT id AS k, amount_cents,
         SHA256(CONCAT_WS('|', UPPER(TRIM(status)), currency, CAST(amount_cents AS VARCHAR))) AS row_hash
  FROM sys_b_invoices WHERE updated_at <= :cutoff_ts
)
SELECT
  SUM(CASE WHEN b.k IS NULL THEN 1 ELSE 0 END) AS left_only_rows,
  SUM(CASE WHEN a.k IS NULL THEN 1 ELSE 0 END) AS right_only_rows,
  SUM(CASE WHEN a.k IS NOT NULL AND b.k IS NOT NULL AND a.row_hash <> b.row_hash THEN 1 ELSE 0 END) AS hash_mismatches,
  COALESCE(SUM(a.amount_cents), 0) - COALESCE(SUM(b.amount_cents), 0) AS net_cents_diff,
  COALESCE(SUM(ABS(a.amount_cents)), 0) - COALESCE(SUM(ABS(b.amount_cents)), 0) AS abs_cents_diff
FROM a FULL OUTER JOIN b ON a.k = b.k;
```

### 3. Apply explicit field-level tolerance rules

Agree tolerances **before** running the tie-out — never loosen them retroactively to force a green status:

| Field class | Default rule | Example approved tolerance |
|---|---|---|
| Identifiers, counts, statuses | Exact match | `0` variance |
| Monetary amounts (same currency) | Exact or documented rounding rule | `±0.01` per row only when half-up vs banker's rounding is documented; aggregate variance bounded (e.g., `<= 0.001%`) |
| Multi-currency FX | Fixed rate table + date | Document ECB/close rate source; compare both native currency (exact) and reporting currency |
| Timestamps | Normalized to UTC | `±1s` truncation only when engine precision differs (`ms` vs `s`) |

### 4. Classify every discrepancy using the 4-bucket taxonomy

Every out-of-tolerance record or aggregate delta must land in exactly one bucket with a count, dollar impact, and owner — never "unexplained minor noise":
1. **Intentional business-rule change:** Approved spec difference (e.g., new system excludes voided drafts). Must cite an approved ADR/requirement and pass Finance/Audit sign-off.
2. **Source-system bug / legacy era defect:** Known bad legacy data fixed intentionally during migration (requires written waiver).
3. **Mapping / transform bug:** Defect in migration/pipeline code — **blocks sign-off** until fixed and re-run.
4. **Timing / cutoff lag:** In-flight transaction crossing snapshot boundary — must zero out in the next synchronized window.

### 5. Perform stratified root-cause sampling & save `Attested Computation`

Sample records from **every** non-zero discrepancy bucket (not just the largest bucket) to verify root cause at `path:line` or transform-rule level. Package the deterministic SQL/Python tie-out script under `<workspace>/references/` (for example `<workspace>/references/reconcile-<name>.sql`) and record it as an **`Attested Computation`** (runtime, input snapshots, tolerances, exit gate) so Dress Rehearsal and Production Cutover re-run the exact same check.

### 6. Assemble the Finance / Audit Sign-Off Pack

Compile the executive waterfall (`System A -> +/- approved rule diffs -> Expected B -> Observed B -> Residual unexplained variance`), evidence links, open waivers, and explicit sign-off block (`human:<approved-reviewer-id>` once actually reviewed).

**Stop** when residual unexplained variance is within approved tolerance (or explicitly flagged `NO-GO` with blocking defects and owners) and the deterministic tie-out script is stored under `<workspace>/references/`.

## Output

Write to `<workspace>/data/reconciliation-<name>.md`:

```markdown
---
type: Data Model
title: "Data Reconciliation — Legacy ERP vs Cloud Billing (Mock 2) (Synthetic Example)"
description: "Auditable population, aggregate, and row-hash tie-out between Legacy ERP and Cloud Billing for Mock 2."
tags: [data-reconciliation, tie-out, audit, migration]
status: draft
generated:
  by: fde-skills/data-reconciliation
  at: "2026-04-10T14:00:00Z"
sources:
  - id: tieout-script
    resource: "/references/reconcile-erp-billing.sql"
    title: "Attested SQL tie-out script (population + hash + waterfall)"
  - id: crosswalk
    resource: "/data/migration-erp-billing.md"
    title: "Historical migration plan & ID crosswalk spec"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/migration-etl@b7c8d9e
x-fde-confidence: "Mock 2 counts, sums, and hashes [confirmed] at 2026-04-09T23:59:59Z cutoff; FX rounding waiver [unverified] pending Controller."
x-fde-owner: "team:finance-systems"
x-fde-skill: data-reconciliation
---

# Data reconciliation — Legacy ERP vs Cloud Billing (Mock 2)

## Executive verdict
**Tie-out status: `NO-GO (1 blocking mapping defect)`.** Across 4,812,400 open and historical invoices at cutoff `2026-04-09T23:59:59Z`, 99.91% match bit-for-bit on canonical row hash `[confirmed]`[^tieout-script]. Of 4,318 variances, 4,102 are approved legacy-draft exclusions, 198 are sub-cent rounding (`$1.42` net), and **18 are a blocking credit-memo sign inversion (`$41,280.00` gross impact)** that must be fixed before Dress Rehearsal.

```mermaid
flowchart LR
  A["System A: Legacy ERP (4,812,400 rows / $912.40M)"] --> DIFF["Key-Set + Hash Tie-Out"]
  B["System B: Cloud Billing (4,808,298 rows / $912.36M)"] --> DIFF
  DIFF --> OK["4,808,082 Exact Hash Match"]
  DIFF --> B1["4,102 Intentional Rule Diff (Void Drafts)"]
  DIFF --> B2["198 Rounding Within Tolerance ($1.42)"]
  DIFF --> B3["18 BLOCKING Mapping Bug ($41,280)"]
```

## Population alignment & aggregate tie-out
| Layer / Check | System A (ERP) | System B (Cloud) | Variance | Tolerance | Status |
|---|---|---|---|---|---|
| Total rows (`cutoff 2026-04-09T23:59:59Z`) | 4,812,400 | 4,808,298 | -4,102 (left-only) | 0 (after rule diff) | Explained `[confirmed]`[^tieout-script] |
| Duplicate keys | 0 | 0 | 0 | 0 | Pass `[confirmed]`[^tieout-script] |
| Net invoice total (`USD`) | `$912,401,110.50` | `$912,359,829.08` | `-$41,281.42` | `±$50.00` | **FAIL** `[confirmed]`[^tieout-script] |
| Absolute sum `SUM(ABS(amount))` | `$984,112,004.10` | `$984,112,002.68` | `-$1.42` | `±$50.00` | Pass (masked sign bug caught above!) |
| Canonical row hash match | 4,808,298 compared | 4,808,082 exact | 216 hash diffs | 0 unexplained | **FAIL (18 blocking)** |

## Discrepancy waterfall & taxonomy
| Bucket | Class | Row count | Gross `$` impact | Root cause & sample check | Disposition / Owner |
|---|---|---|---|---|---|
| D1 | Intentional rule change | 4,102 | `$0.00` | Pre-2020 `VOID_DRAFT` excluded per ADR-0007 (50/50 sampled) | Approved waiver (`team:finance-ops`) |
| D2 | Tolerance (rounding) | 198 | `$1.42` | Tax line half-up vs banker's rounding (`±0.01/row`) | Waiver requested (`team:finance-ops`) |
| D3 | **Mapping bug** | **18** | **`$41,280.00`** | Multi-currency credit memo sign flipped in `transform/credit.py:114` | **Blocker — fix before Dress Rehearsal** (`team:data-eng`) |
| D4 | Timing / cutoff lag | 0 | `$0.00` | Synchronized cold snapshot | Clear |

## Attested computation & audit sign-off
- **Attester:** `/references/reconcile-erp-billing.sql` (`Attested Computation`, Postgres 16 + Snowflake, params: `cutoff_ts='2026-04-09T23:59:59Z'`, `fx_table='ecb_20260409'`, hash=`SHA-256`)[^tieout-script].
- **Sign-off gates:** Engineering (`team:data-eng`: pending D3 fix) · Finance Controller (`team:finance-ops`: pending D2 waiver & Dress Rehearsal rerun).

## Gaps and unknowns
- Formal Finance sign-off on D2 sub-cent rounding waiver (`$1.42` across 198 rows) is `[unverified]` — owner: `team:finance-ops`.

## Related concepts
- Migration plan: [/data/migration-erp-billing.md](/data/migration-erp-billing.md) (`historical-data-migration`)
- Cutover plan: [/runbooks/cutover-billing.md](/runbooks/cutover-billing.md) (`cutover-plan`)
- Metric rules: [/data/semantics-billing.md](/data/semantics-billing.md) (`semantic-modeling`)

[^tieout-script]: `/references/reconcile-erp-billing.sql` (`Attested Computation`)
[^crosswalk]: `/data/migration-erp-billing.md`
```

## Common traps

- **Relying on net aggregate sums alone.** Opposite-signed bugs (`+$40k` and `-$40k`) cancel out; always pair net sums with `SUM(ABS(...))`, key-set diffing, and per-row hashes.
- **Comparing live moving tables without a synchronized cutoff.** Timing lag contaminates every bucket and hides real mapping bugs.
- **Loosening tolerances after seeing failures.** Agree rounding, FX, and timestamp tolerances with Finance before running the tie-out.
- **Lumping variances into "immaterial noise."** Every discrepancy needs a taxonomy bucket, root cause, and owner.
- **One-off ad-hoc queries instead of an `Attested Computation`.** Re-writing SQL manually between Mock 2 and Cutover introduces verification bugs at 2am.
- **Checking counts without verifying duplicate keys.** 100 missing rows plus 100 duplicated rows produces a `0` row-count delta.
