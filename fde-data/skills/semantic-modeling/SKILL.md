---
name: semantic-modeling
description: "Define governed business entities, grain, relationships, SCD Type 2 and bitemporal time rules, survivorship and unmerge contracts, and certified metrics bound to SQL, dbt MetricFlow, or LookML. Use when teams disagree on entity or KPI meaning, joins double-count, or historical figures shift. Not for physical schemas (data-archaeology), pipeline backfills (data-pipeline-work), ML fitness (data-readiness), or API schemas (contract-design)."
---

# Semantic modeling

Establishing one auditable business meaning for entities, relationships, time, and metrics across systems.

## Why this exists

Organizations routinely report three different "active customer" or "monthly revenue" numbers from the same warehouse — not because pipelines crashed, but because nobody codified grain, join paths, temporal semantics, or entity identity. Joining two 1:N child tables through a shared parent silently multiplies revenue (fan and chasm traps). Overwriting an account's parent or region in place (SCD Type 1) quietly rewrites last year's closed board numbers. Automatic name-based customer merges corrupt billing history with no way to unmerge. A semantic model binds business definitions to testable SQL/semantic-layer contracts so every dashboard, AI agent, and operational report computes the same answer.

## When this applies / when it doesn't

- **Applies:** Conflicting KPI or entity definitions across teams; fan/chasm-trap double counting; bitemporal / as-was vs as-is reporting disputes; customer/account master identity & survivorship rules; certifying metrics in dbt Semantic Layer/MetricFlow, LookML, or governed SQL views.
- **Doesn't apply:** Reconstructing undocumented physical tables (`data-archaeology`); debugging CDC, incremental merges, or backfills (`data-pipeline-work`); assessing ML/analytics fitness (`data-readiness`); designing service API/event payloads (`contract-design` if `fde-platform` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Data Model`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep personal emails and raw customer PII out of artifacts (use `team:<role>` and synthetic examples). Prepare drafts by default; obtain named business-owner sign-off before certifying or changing a published metric definition.
- **Inputs:** Competing definitions and sample business questions, `<workspace>/traces/data-model-<area>.md` (`data-archaeology`, if available), existing BI/dbt metric code, and named metric owners (`02b-ownership.md` if `fde-core` is installed).

## Procedure

### 1. Anchor to a decision, grain, and canonical identity

For every core concept, state **"one record represents..."** and separate distinct roles that legacy systems conflate (e.g., `LegalEntity` vs `BillingAccount` vs `Workspace` vs `User`). Specify:
- **Canonical key & crosswalk:** Separate deterministic verified links (tax ID + verified ERP ID) from heuristic matches (never auto-merge on display name alone).
- **Attribute-level survivorship:** Assign one authoritative system per attribute (e.g., ERP owns `legal_name` and `credit_status`; CRM owns `sales_segment`).
- **Unmerge & split rules:** Store immutable `source_record -> golden_entity` link history with effective timestamps so a false merge can be split and historical metrics cleanly replayed without losing source provenance.

### 2. Model relationships and prevent fan traps & chasm traps

Document cardinality, optionality, and direction for every join, and guard explicitly against join multiplication:
- **Fan trap (1 → N → M):** Summing a measure on the "1" side (e.g., `contract_arr`) after joining to the "N" side (`users` or `invoices`) multiplies `contract_arr` by child row count.
- **Chasm trap (N ← 1 → M):** Joining two independent child tables (`contracts` and `support_tickets`) through one parent (`account`) creates an `N × M` Cartesian product.
- **Remediation rule:** Never rely on `SUM(DISTINCT ...)` (fails when two legitimate rows share the same dollar amount). Pre-aggregate each fact table to the shared reporting grain in CTEs/subqueries or enforce symmetric aggregates in the semantic layer (dbt MetricFlow / LookML).

### 3. Specify SCD Type 2 and bitemporal reporting rules

Define **two time axes** whenever historical attribution or retroactive corrections matter:
- **Valid / effective time (`valid_from`, `valid_to`):** When a fact or relationship was true in the business world (e.g., account transferred to EMEA on `2026-02-01`). Model slowly changing attributes and ownership links as **SCD Type 2** ranges rather than overwriting in place.
- **Recorded / system time (`recorded_at`):** When the system learned of it (e.g., transfer entered on `2026-02-12`).
- **As-was vs As-is contract:** State explicitly whether each metric is **as-was** (frozen as originally published at period close, e.g., statutory finance) or **as-is** (restated with late corrections and current hierarchy, e.g., operational cohort analysis).

```sql
-- Fan/chasm-safe pre-aggregation + bitemporal attribution (parameterize :as_of_valid, :as_of_recorded)
WITH account_as_of AS (
  SELECT golden_account_id, region
  FROM dim_account_bitemporal
  WHERE :as_of_valid >= valid_from AND :as_of_valid < valid_to
    AND recorded_at <= :as_of_recorded
  QUALIFY ROW_NUMBER() OVER (PARTITION BY golden_account_id ORDER BY recorded_at DESC) = 1
),
arr_by_acct AS (
  SELECT golden_account_id, SUM(mrr_usd * 12) AS net_arr_usd
  FROM fct_contract_version
  WHERE status = 'ACTIVE' AND :as_of_valid >= valid_from AND :as_of_valid < valid_to
  GROUP BY 1
),
seats_by_acct AS (
  SELECT golden_account_id, COUNT(DISTINCT user_id) AS active_seats
  FROM fct_seat_daily
  WHERE activity_date = :as_of_valid
  GROUP BY 1
)
SELECT a.region, COALESCE(SUM(c.net_arr_usd), 0) AS net_arr_usd, COALESCE(SUM(s.active_seats), 0) AS active_seats
FROM account_as_of a
LEFT JOIN arr_by_acct c ON a.golden_account_id = c.golden_account_id
LEFT JOIN seats_by_acct s ON a.golden_account_id = s.golden_account_id
GROUP BY 1;
```

### 4. Bind metrics to physical artifacts and certification tiers

For every measure, define numerator, denominator, entity deduplication key, currency/FX rule, timezone, exclusions, and late-correction rule. Bind the definition to an executable physical layer (**dbt Semantic Layer / MetricFlow YAML**, **LookML explore**, or **governed SQL view**) and assign a lifecycle tier (`draft`, `certified`, `deprecated` with `superseded_by`).

### 5. Verify with a counterexample and `Attested Computation`

Walk synthetic rows through the exact SQL/semantic definition testing: (a) a 1:N:M fan/chasm join, (b) an unmatched key, (c) a mid-quarter ownership transfer at two as-of dates, and (d) an unmerge replay. Save the deterministic verification SQL under `<workspace>/references/` (e.g., `/references/verify-semantics-<domain>.sql`) and record it as an **`Attested Computation`** so CI and future changes re-verify the contract automatically.

**Stop** when every entity, relationship, temporal rule, survivorship rule, and metric has either an executable certified binding proven on the counterexample or an explicitly logged `[unverified]` open definition with a named decision owner.

## Output

Write to `<workspace>/data/semantics-<domain>.md`:

```markdown
---
type: Data Model
title: "Semantic Model — Commercial Accounts & ARR (Synthetic Example)"
description: "Governed entity grain, SCD Type 2 bitemporal rules, survivorship/unmerge policy, and MetricFlow ARR contract."
tags: [semantic-modeling, metrics, scd2, bitemporal, arr]
status: draft
generated:
  by: fde-skills/semantic-modeling
  at: "2026-04-10T13:00:00Z"
sources:
  - id: metricflow
    resource: "repo:analytics/models/semantic/sem_arr.yml"
    title: "dbt MetricFlow semantic model for ARR"
  - id: verify-sql
    resource: "/references/verify-semantics-arr.sql"
    title: "Attested counterexample SQL (fan-trap + bitemporal checks)"
x-fde-engagement: acme-revops-alignment
x-fde-source-revision: acme/analytics@f4e5d6c
x-fde-confidence: "Entity grain and MetricFlow SQL [confirmed]; EMEA commission as-was freeze rule [unverified] pending Finance VP."
x-fde-owner: "team:revops-analytics"
x-fde-skill: semantic-modeling
---

# Semantic model — Commercial Accounts & ARR

## Executive verdict
Sales and Finance ARR dashboards diverged by 6.8% because Sales joined `accounts -> contracts -> seats` directly (fan trap) and overwrote `region` in place (SCD Type 1) `[confirmed]`[^metricflow]. This model separates `LegalAccount` from `Contract`, enforces SCD Type 2 bitemporal attribution, defines ERP-wins survivorship with reversible crosswalk links, and binds certified `net_arr_usd` to dbt MetricFlow.

```mermaid
erDiagram
  LEGAL_ACCOUNT ||--o{ CONTRACT_SCD2 : "1:N (pre-agg before seat join)"
  LEGAL_ACCOUNT ||--o{ ACTIVE_SEAT_DAILY : "1:M (chasm guard: separate CTE)"
  SOURCE_CROSSWALK }o--|| LEGAL_ACCOUNT : "reversible link_id + valid_from/to"
```

## Entities, survivorship & unmerge contract
| Concept | Grain ("1 row = ...") | Canonical key & authority | Survivorship & Unmerge rule |
|---|---|---|---|
| `LegalAccount` | 1 contracting legal entity | `golden_account_id` via `source_crosswalk` | ERP owns `legal_name`/`tax_id`; CRM owns `segment`. Links versioned with `link_status`; unmerge closes bad link and replays facts `[confirmed]`[^metricflow] |
| `Contract` | 1 subscription term version | `(contract_id, valid_from, recorded_at)` | Billing ERP authoritative; SCD Type 2 + `recorded_at` bitemporal log `[confirmed]`[^metricflow] |

## Certified metric contract & physical binding
| Metric | Formula & Exclusions | Temporal Mode | Physical Binding & Tier | Owner |
|---|---|---|---|---|
| `net_arr_usd` | `SUM(contract_mrr_usd * 12)` excl. `trial`, `cancelled`, one-time fees; UTC month-end FX | **As-was** for Board close (`recorded_at <= close_ts`); **As-is** for RevOps | `analytics/models/semantic/sem_arr.yml#net_arr_usd` (`certified`)[^metricflow] | `team:finance-ops` |

## Synthetic reconciliation & counterexample (Attested Computation)
Verified by `/references/verify-semantics-arr.sql` (`Attested Computation`, DuckDB 1.2 / Snowflake, params: `as_of_valid`, `as_of_recorded`)[^verify-sql]:
- **Fan/chasm case:** Synthetic `Acct-1` has 2 contracts (`$100k`, `$100k`) and 3 active seats. Naive join yields 6 rows (`$600k` — **wrong**); `SUM(DISTINCT)` yields `$100k` (**wrong** — drops equal contract); pre-aggregated MetricFlow CTE yields **`$200k`** and **`3 seats`** `[confirmed]`[^verify-sql].
- **Bitemporal transfer:** `Acct-1` moves NA → EMEA effective `2026-02-01`, recorded `2026-02-10`. Querying `2026-02-05` **as-was** attributes `$200k` to NA; querying `2026-02-05` **as-is** (recorded `2026-02-15`) attributes `$200k` to EMEA `[confirmed]`[^verify-sql].
- **Unmatched key:** `Contract-99` with unmapped `crm_id` routes to `golden_account_id = 'UNMAPPED'` (counted in global ARR, flagged in exception queue — never silently dropped).

## Gaps and unknowns
- Whether Q1 sales commission clawbacks use `as-was` or `as-is` regional attribution is `[unverified]` — owner: `team:finance-ops`.

## Related concepts
- Physical model: [/traces/data-model-billing.md](/traces/data-model-billing.md) (`data-archaeology`)
- Pipeline implementation: [/traces/pipeline-daily-revenue.md](/traces/pipeline-daily-revenue.md) (`data-pipeline-work`)
- Use-case fitness: [/data/readiness-churn.md](/data/readiness-churn.md) (`data-readiness`)

[^metricflow]: `repo:analytics/models/semantic/sem_arr.yml`
[^verify-sql]: `/references/verify-semantics-arr.sql` (`Attested Computation`)
```

## Common traps

- **Fixing a fan trap with `SUM(DISTINCT amount)`.** Silently drops legitimate equal-value contracts or orders. Always pre-aggregate to a common grain.
- **Chasm trap across two child tables.** Joining `contracts` and `tickets` directly to `accounts` creates `N × M` inflation.
- **Using SCD Type 1 for dimensions tied to closed financials.** Updating a region or parent account in place silently rewrites historical board reports.
- **Conflating valid time and recorded time.** Without both axes, you cannot explain why last month's report changed after a backdated entry.
- **Destructive entity merges with no unmerge path.** Auto-merging on fuzzy names without immutable crosswalk history permanently corrupts attribution.
- **Dropping unmatched keys via `INNER JOIN`.** Hides broken mappings and makes totals disagree with the general ledger.
- **Leaving definitions in a slide deck instead of physical code.** Unbound prose drifts from dbt/LookML within a sprint.
