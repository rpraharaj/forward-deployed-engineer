---
name: field-to-product
description: "Turn field deployment evidence into a sanitized, reproducible product-gap proposal with workaround-tax ROI and a deferred fallback plan. Use when workarounds recur across deployments or pitching a core product fix without building a component. Not for placing tenant rules (customization-boundary), extracting shared code (reusable-pattern-extraction), site rollouts (deployment-replication), or handovers (handover-pack)."
---

# Field to product

**Maturity:** Stable procedure for channeling field deployment evidence into shared product decisions without exporting private customer context.

## Why this exists

Field engineers constantly rebuild the same fragile workarounds across customer deployments while product teams ignore vague "Customer X wants Feature Y" requests that lack reproduction steps, cost evidence, or clean IP boundaries. A disciplined field-to-product proposal proves the limitation with a sanitized synthetic reproduction, quantifies the recurring **workaround-tax ROI**, respects customer confidentiality and reuse permissions, and pre-commits a **declined/deferred fallback strategy** so field teams do not quietly accumulate permanent fork debt if Product says no.

## When this applies / when it doesn't

Use in vendor/product-company FDE work when field evidence may justify a shared core capability, configuration option, defect fix, or documentation improvement — without building a reusable code package yet.

- **Deciding where a tenant-specific variation belongs** → use `customization-boundary` (config vs hook vs adapter vs core vs fork).
- **Building a standalone reusable component/template** → use `reusable-pattern-extraction` when the deliverable is working shared code.
- **Adapting a working deployment for another site/customer** → use `deployment-replication`.
- **Customer handover, sponsor brief, or active outage** → use `handover-pack`, `stakeholder-brief`, or `incident-triage` *(fde-core)* first.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Decision Record`, `title`, `description`, `tags`, `status` — `draft | reviewed | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use roles (`team:<role>`) and approved alias/reviewer IDs (`human:<id>`); never export customer source code, real datasets, logs, secrets, PII, or colleague remarks. Unknown reuse permission is a **restriction** until resolved.
- **Authority & fallback:** Preparing a proposal grants zero authority to share externally, publish to a shared tracker, or commit roadmap dates. If `fde-core` or other packs are absent, record upstream gaps in `x-fde-confidence` and proceed without inventing facts.

**Skill-specific inputs:** Observed limitation and workaround, product version/config, confirmed deployment evidence, permitted audience, and sharing/IP restrictions.

## Procedure

### 1. Classify the field signal and rule out existing capabilities

Separate the exact user task, expected behavior, observed limitation, and current workaround. Before asking Product to build anything, verify against current docs/code whether an existing feature, supported config flag, documented hook, or enablement fix already solves it. Classify the signal cleanly as **defect**, **documentation gap**, **configuration gap**, **shared capability gap**, or **customer-specific requirement** (route customer-specific variations to `customization-boundary`).

### 2. Quantify workaround-tax ROI and separate recurrence evidence

Calculate the concrete **Workaround Tax** using observed engineering effort — never guess market size:
- **Formula:** `(Initial build hrs/deployment + Annual upgrade/support hrs/deployment × recurring multiplier) × Verified affected deployments`.
- Keep **single-customer observation** strictly separate from **independently verified multi-deployment recurrence**. Do not extrapolate one account into "all enterprise customers need this."
- Separate the **shared core constraint** from **customer-specific conventions** so unlike workarounds are never lumped together.

### 3. Build a clean-room synthetic reproduction

Construct the smallest permitted synthetic setup (version, config, input payload, expected vs actual output) that reproduces the limitation without touching customer code, data, or schemas. If the limitation only manifests inside a restricted environment, supply an approved redacted observation and tag it `[inferred]` / `[unverified: restricted reproduction]` with explicit limits. Confirm confidentiality and licensing boundaries before moving *any* snippet out of the engagement workspace.

### 4. Frame the product decision and declined/deferred fallback strategy

Present the smallest useful shared improvement alongside real alternatives (including docs/config improvements and "do nothing in core"), compatibility/operational constraints, and the named Product decision owner (`team:<role>` or explicit routing gap).

**Always include a Declined / Deferred Fallback Strategy:** specify exactly what the field team will do if Product declines or defers > 2 quarters so the engagement does **not** slip into an unmaintained core fork:
- Bounded local containment (config/adapter wrapper via `customization-boundary` or reusable pattern via `reusable-pattern-extraction`).
- Named maintenance owner and upgrade cost owner.
- Concrete re-pitch trigger (e.g., third independent deployment hits the same constraint) and deprecation/sunset date.

### 5. Close the loop within authorized audience boundaries

Submit or share only after explicit user authorization for the target audience. Record submission status (`draft | submitted | accepted | declined | deferred`) only when evidenced, with receiving owner and next review date. Never promise roadmap delivery dates to the customer; route approved customer updates through `stakeholder-brief` *(fde-core)* and approved product engineering through `requirements-to-spec` / `solution-design` *(fde-core)*.

**Stop** when the classified signal, workaround-tax ROI, synthetic reproduction, sharing boundary, product ask, declined/deferred fallback, and decision owner are documented. A proposal prepared is not a product change shipped.

## Output template

Write `<workspace>/product/feedback-<topic>.md` *(compatibility note: if migrating an older workspace with `<workspace>/product-feedback/<topic>.md`, keep the old file marked `status: deprecated` with `superseded_by` pointing to the new path)*:

```markdown
---
type: Decision Record
title: Field-to-product proposal — Multi-currency refund idempotency keys
description: Sanitized product-gap proposal quantifying recurring workaround tax for idempotent multi-currency refunds and defining a deferred-decision fallback.
tags: [product, field-feedback, billing-idempotency]
status: draft
generated:
  by: fde-skills/field-to-product
  at: "2026-06-15T09:00:00Z"
sources:
  - id: core-api
    resource: "billing-core@c3d4e5f:src/refunds/handler.py:112-145"
    title: Core refund handler inspection
  - id: deploy-log
    resource: /06b-change-log.md
    title: Sanitized deployment workaround log
x-fde-engagement: billing-field-synthesis
x-fde-source-revision: billing-core@c3d4e5f
x-fde-confidence: "Handler behavior and synthetic repro [confirmed]; 2nd deployment recurring hours [inferred] from sprint records."
x-fde-owner: "team:fde-delivery"
x-fde-skill: field-to-product
---

# Field-to-product proposal — Multi-currency refund idempotency keys

**Executive Verdict:** Requesting Product (`team:pm-billing`) add an optional `Idempotency-Key` header to `POST /v2/refunds` (`billing-core v4.2`). Across **2 independently verified deployments**, field teams spend an estimated **~136 engineering hrs/year** building and re-patching bespoke retry tables [confirmed: deployment A; inferred: deployment B][^deploy-log]. If deferred, field deployments will standardize on an external proxy adapter with a Site-#3 re-pitch trigger (zero core forks).

## Audience, classification, and reuse boundary

- **Classification:** Shared capability gap (not solvable via current v4.2 config [confirmed: `src/refunds/handler.py:112-145`][^core-api]).
- **Permitted audience:** Internal `team:pm-billing`, `team:eng-billing` · **Excluded material:** Customer schemas, merchant IDs, production payloads (retained in restricted engagement store).

## Workaround-tax ROI & recurrence evidence

| Deployment (alias) | Recurrence status | Initial workaround | Annual upgrade tax | Shared constraint | Confidence |
|---|---|---|---|---|---|
| `acct-north` | Independently observed | 40 hrs (proxy + ledger table) | 28 hrs/yr (2 core upgrades) | Duplicate refund on 504 timeout retry | `[confirmed]`[^deploy-log] |
| `acct-west` | Independently observed | 36 hrs (queue dedupe shim) | 32 hrs/yr (schema drift fixes) | Same `POST /v2/refunds` non-idempotency | `[inferred]` |
| **Verified total** | **2 deployments** | **76 hrs one-time** | **60 hrs/yr recurring** | **~136 hrs yr-1; +60 hrs/yr per site** | No market extrapolation |

## Clean-room synthetic reproduction

1. Run `billing-core v4.2` locally with synthetic tenant `synth-01` and currency `USD`.
2. Send two identical `POST /v2/refunds` requests (`amount: 500`, `payment_id: "pay_syn_01"`) simulating a gateway timeout retry.
3. **Expected:** Second call returns original refund ID (`200`/`409`). **Actual:** Core creates two distinct refund rows (`ref_001`, `ref_002`) [confirmed][^core-api].

## Decision requested and declined/deferred fallback strategy

- **Smallest shared capability:** Accept client `Idempotency-Key` (24h TTL, tenant-scoped unique index) on `POST /v2/refunds`.
- **Alternatives considered:** Docs warning only (does not stop gateway retries); permanent per-customer proxy (high recurring tax).
- **Declined / deferred fallback (anti-fork containment):** Keep core untouched; isolate retry ledger in an external adapter (`customization-boundary` Layer 4) owned by `team:fde-delivery`, extract via `reusable-pattern-extraction` if Site #3 needs it, and re-pitch `team:pm-billing` upon verified Site #3 demand (review `2026-09-15`).

```mermaid
flowchart LR
  Sig["Field Signal + Clean-Room Repro"] --> ROI["Workaround-Tax ROI (2 Verified Sites)"]
  ROI --> PM{"Product Decision (team:pm-billing)"}
  PM -->|"Accepted"| Core["requirements-to-spec / Core v4.3"]
  PM -->|"Declined / Deferred"| Fall["L4 External Adapter (Zero Fork) + Site #3 Re-Pitch"]
```

## Submission & follow-up log

| Date | Status | Counterparty | Evidence | Next action & review date |
|---|---|---|---|---|
| 2026-06-15 | `draft` | `team:pm-billing` | Proposal drafted; awaiting send authorization | Review by `2026-06-22` |

## Gaps and unknowns

- Impact on `billing-core` high-throughput write lock latency under 1k RPS is `[unverified]` — owned by `team:eng-billing`.

## Related concepts

- [Customization Boundary](/product/boundary-refund-idempotency.md) *(fallback containment)*
- [Reusable Pattern Extraction](/product/pattern-retry-ledger.md) *(if deferred to Site #3)*
```

## Common traps

- **Copying customer code into a "sanitized" example:** Stripping names does not grant IP or licensing permission to move client assets into a shared product ticket.
- **Extrapolating one customer into universal demand:** Reporting "all enterprise customers hit this" when only one deployment is confirmed destroys credibility with Product.
- **Omitting workaround-tax ROI:** Submitting a feature wish without concrete hours-per-deployment and recurring upgrade tax makes prioritization impossible.
- **No declined/deferred fallback plan:** Leaving the field team without a containment path when Product defers invites silent core forks that break every upgrade.
- **Combining unlike problems:** Bundling three unrelated customer requests because their workarounds all touched the same service produces an unbuildable abstraction.
- **Promising roadmap dates early:** Telling a customer "Product will ship this next quarter" before an authorized decision turns a draft proposal into a broken commitment.
- **Skipping existing capability checks:** Pitching a new core feature without verifying whether current flags, hooks, or docs already cover it wastes engineering review cycles.
