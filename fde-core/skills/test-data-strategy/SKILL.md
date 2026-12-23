---
name: test-data-strategy
description: "Design a compliant, reproducible test-data strategy (03c-test-data.md) combining shape-matched synthesis, masking verification, awkward edge cases, environment reset/isolation, and explicit coverage limits when production data cannot be copied. Use when verification is blocked by missing or unrealistic data, or someone suggests copying prod. Not for environment access blockers (access-and-onboarding) or pure in-memory unit logic."
---

# Test data strategy

Getting data you are allowed to have that behaves like data you are not.

## Why this exists

In regulated organizations, copying production data into lower environments is prohibited by policy and law (GDPR, PCI-DSS, HIPAA). Teams fall back to three hand-written rows ("Test User", "123 Test Street"), ship green tests, and fail immediately on `O'Brien`, null postcodes, legacy enum statuses, or one customer with 4,000 orders.

The bottleneck in enterprise delivery is often not code — it is having lawful, representative, reproducible test data and documenting honestly what it does **not** cover.

## When this applies / when it doesn't

Use when tests need data you do not have, staging is empty or unrepresentative, someone proposes copying production data, a bug only reproduces on real shapes, or performance tests need realistic volume.

Skip when representative fixtures already exist (verify edge cases first), for pure in-memory unit logic with no data-shape dependency, or when the blocker is environment access rather than data (`access-and-onboarding`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/00-engagement.md` & `<workspace>/03-requirements.md` — criteria determine required data conditions
- `<workspace>/02-system-map.md` & `<workspace>/03b-nfrs.md` *(optional)* — storage shapes, scale, and data sensitivity
- Read `../_shared/enterprise-constraints.md` (policy rules) and `../_shared/data-shape.md` (approved aggregate queries)

## Procedure

### 1. Establish what is legally and policy-permitted first

Confirm before building: whether masked production subsets are permitted, whether an **approved masking pipeline** or synthetic dataset already exists (never rebuild an existing one), applicable classifications (PII/PCI/PHI), and exception authority/lead time.

**Hard rule:** Never copy production data "temporarily to unblock testing." Record policy citations honestly (`[confirmed]` only when reading the written policy doc; verbal confirmation from a role is `[inferred]`).

### 2. Profile real data shape using aggregate queries only

Use `../_shared/data-shape.md` (shared with `data-archaeology` *(fde-data)*) to capture counts, null rates, cardinality tails (median/p99/max), and **legacy enum values** still in production rows that current code no longer writes.

### 3. Pick the right approach (usually two in combination)

| Approach | Use When | Realism |
|---|---|---|
| **Hand-written fixtures** | Specific ACs and awkward edge cases | Low volume, targeted |
| **Seeded synthetic generator** | Integration volume & long-tail distributions | As good as shape analysis |
| **Approved masked prod subset** | High realism required & pipeline exists | High (requires verification below) |
| **Redacted recorded traffic** | Characterizing existing behavior | High (strip PII before storing) |

### 4. Verify masking integrity (when using masked subsets or recordings)

Never assume a masking pipeline is safe without checking three failure modes:
- **Deterministic cross-table tokenization:** Same key maps to the same synthetic token across related tables (`customers`, `orders`, `refunds`) so joins stay valid without reversible salts leaking into lower envs.
- **Free-text PII leakage:** Inspect unstructured columns (`notes`, `memo`, `support_comment`, JSON blobs, error strings) — structured column maskers routinely miss names, emails, or card numbers pasted into free text.
- **Quasi-identifiers:** Check combinations (postcode + DOB, rare extreme-cardinality account) that can re-identify individuals even after direct identifiers are scrubbed.

### 5. Preserve referential integrity and seed awkward cases

Generate in dependency order so foreign keys, long-tail cardinality (e.g., 1 customer with 4,000 orders), temporal ordering (shipment after order), and state-machine transitions (`REFUNDED` requires prior payment) stay valid. Explicitly include: Unicode/diacritics/emoji, apostrophes/hyphens (`O'Brien`), empty vs null vs whitespace, boundary numbers (0, negative, max precision), legacy/null-migration rows, dead enum values, DST/midnight-UTC dates, and column-max strings.

### 6. Ensure reproducibility, versioning, and environment reset/isolation

- **Fixed seed & versioned generator:** Commit the seeded generator script alongside schema migrations (not multi-megabyte SQL dumps) so schema changes update the generator in lockstep.
- **Test-environment reset & isolation:** Define an idempotent reset/re-seed command and isolated schema/tenant prefixes so parallel CI suites or shared staging runs do not corrupt each other's state.

### 7. Document honest coverage limits and hand off downstream

State explicitly what the dataset **does not represent** (volume delta, missing historical archive schemas, omitted edge tenants) and feed those limits directly into `verification-plan` (`07-verification.md` Gap list) and `nfr-validation` (scale qualification).

**Stop** once the permitted approach is chosen, masking checks (if applicable) and reset/isolation rules are defined, one seeded generator/fixture set covers the awkward-case table, and `## What this does NOT represent` is written without contradicting the dataset table. Do not over-engineer a production clone.

## Output template

Write to `<workspace>/03c-test-data.md`:

```markdown
---
type: Specification
title: Test Data Strategy — Multi-Currency Refunds
description: Compliant synthetic + fixture test-data design, awkward edge cases, isolation rules, and coverage limits.
tags: [test-data, privacy, synthesis, verification, payments]
status: draft
generated:
  by: fde-skills/test-data-strategy
  at: "2026-03-16T11:00:00Z"
sources:
  - id: policy
    resource: "Enterprise Data Governance Policy v4.2 §3.1 (read-only internal doc)"
    title: Data Governance Policy v4.2
  - id: shape
    resource: "Approved aggregate profiling queries on payments-db read replica (2026-03-15)"
    title: Production Data Shape Aggregates
  - id: reqs
    resource: /03-requirements.md
    title: Requirements Specification
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Policy prohibition and aggregate shape [confirmed]; absence of an existing masking pipeline [inferred] per Security Lead."
x-fde-owner: "team:payments-eng"
x-fde-skill: test-data-strategy
---

# Test Data Strategy — Multi-Currency Refunds

## Executive Verdict
Production data is prohibited in non-production environments `[confirmed]`[^policy], and no approved masking pipeline exists `[inferred: per Security Lead (team:security-arch), 2026-03-14]`. We combine a **seeded synthetic generator** (5k customers / 12k orders matching aggregate prod distributions) with **hand-written edge fixtures** (including pre-change `currency = NULL` rows for AC-3). This dataset covers functional correctness and edge cases, but **cannot validate 40M-row prod latency or pre-2019 archived ledger records** (routed to `verification-plan` and `nfr-validation`).

## Policy & Masking Position
- **Prod data in lower envs:** Not permitted `[confirmed: Data Governance Policy v4.2 §3.1]`[^policy].
- **Masking pipeline:** None available `[inferred: per Security Lead (team:security-arch), 2026-03-14]` → pure synthesis selected (zero real PII; masking verification checklist n/a unless pipeline adopted later).

## Production Shape Profile
| Aspect | Production Aggregate | Source | Confidence |
|---|---|---|---|
| `orders` row count | ~40M rows | `SELECT COUNT(*)` on read replica | `[confirmed]`[^shape] |
| Orders per customer | median 2, p99 340, max 4,112 | Aggregate percentile query | `[confirmed]`[^shape] |
| `postcode` null rate | 3.2% | Null-ratio aggregate | `[confirmed]`[^shape] |
| `status` values | 7 active, **2 legacy still present** | `GROUP BY status` | `[confirmed]`[^shape] |

## Seeded Dataset & Edge-Case Matrix
**Generator:** `tools/gen-testdata.py` · **Seed:** `20260326` · **Volume:** 5,000 customers / 12,000 orders (2021–2026 active schema)

| Edge Case | Rationale | Count |
|---|---|---|
| Apostrophes & Unicode/emoji (`O'Brien`, `Müller`) | Escaping & UTF-8 export safety | 80 |
| Null `postcode` | Matches 3.2% production null rate | 160 |
| Active-schema rows with `currency = NULL` (2021–2026) | Verifies AC-3 pre-change default (`USD`) | 200 |
| Legacy `status` enum values | Still present in live `orders` rows | 40 |
| Extreme-cardinality customer (4,000 orders) | Catches pagination & N+1 regressions | 1 |

## Environment Reset & Isolation
- **Reset command:** `./scripts/reset-staging-db.sh --seed 20260326 --tenant-prefix ci-${RUN_ID}` (drops/re-seeds isolated tenant namespace in <20s; runs per CI job without cross-test pollution).
- **Schema lockstep:** Any Flyway migration updates `tools/gen-testdata.py` in the same PR.

## What This Does NOT Represent (Feeds `07-verification.md` & `nfr-validation`)
- **Production scale:** 12k orders vs 40M in production — unsuitable for latency sign-off (`nfr-validation` must qualify staging numbers and use DBA `EXPLAIN` / canary).
- **Pre-2019 archived ledger schema:** Orders older than 2019 live in a separate cold archive table not modeled by `tools/gen-testdata.py` (out of scope for Release 1 per `/03-requirements.md`, flagged in `verification-plan`).

## Gaps and unknowns
- Free-text `refund_memo` length/character distribution in production is `[unverified]` — owner `team:dba` to run `MAX(LENGTH(refund_memo))` aggregate if memo field enters scope.

## Related concepts
- Requirements: [03-requirements.md](/03-requirements.md)
- NFRs: [03b-nfrs.md](/03b-nfrs.md)
- Downstream: `verification-plan`, `nfr-validation`

[^policy]: Enterprise Data Governance Policy v4.2 §3.1 (reviewed 2026-03-14).
[^shape]: Approved aggregate profiling queries run against `payments-db` read replica (2026-03-15).
```

## Common traps

- **Copying production data to unblock yourself** — engagement-ending compliance breach.
- **Self-contradicting coverage tables** (claiming a condition is generated while listing it as unrepresented) or misusing `[confirmed]` for verbal claims.
- **Skipping masking verification** (non-deterministic tokens, free-text PII, quasi-identifiers) or omitting test-env reset/isolation.
