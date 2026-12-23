---
name: refactor-seams
description: "Restructure monoliths and shared databases incrementally behind code and DB seams using branch-by-abstraction, strangler fig, anti-corruption layers, transactional outbox/CDC, dark-launch parity diffing, and sticky tenant routing while staying releasable. Use when extracting a monolith component or countering a rewrite. Not for single-PR edits (safe-change), go-live switchovers (cutover-plan), EOL upgrades (dependency-upgrade), or policy tables (business-rule-extraction)."
---

# Refactor seams

Changing the architecture of a live system in small, independently shippable steps — never on a doomed rewrite branch.

## Why this exists

Big-bang rewrites on long-lived branches fail the same way every time: main keeps moving, merge conflicts compound, priorities shift, and months of work are abandoned. Incremental restructuring behind a **seam** (both in code and at the database boundary) converts an all-or-nothing bet into small, reviewable, behavior-preserving commits where the system stays shippable at every step. If an FDE rolls off or priorities change mid-way, every shipped step remains durable value instead of half-finished debris.

## When this applies / when it doesn't

- **Applies:** Extracting a subsystem from a monolith; decoupling shared database tables; replacing a core component incrementally; countering a proposed rewrite; proving behavioral parity via dark launch / Scientist shadow runs.
- **Doesn't apply:** Small, well-scoped edits that fit in one safe diff (`safe-change` if `fde-core` is installed); final stateful system switchovers (`cutover-plan`); runtime/library EOL jumps (`dependency-upgrade`); reverse-engineering legacy policy rules into business decision tables (`business-rule-extraction`).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). When appending to `<workspace>/06b-change-log.md`, **if the target file does not exist yet, create it with full valid OKF v0.3 frontmatter (`type: Runbook`, `title`, `description`, `tags`, `status` incl. `deprecated`/`superseded_by`, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`) before adding the refactor tracker**; if it already exists, preserve existing frontmatter, unknown `x-*` keys, and prior sections while updating `generated.at` and `sources`. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep credentials and personal emails out of artifacts (use `team:<role>`). Prepare drafts by default; obtain explicit approval before enabling production dark-launch traffic or routing flags.
- **Inputs:** `<workspace>/06-blast-radius-*.md` and `<workspace>/adr/` *(if `fde-core` is installed)*, plus **`characterization-tests` first** — never restructure untested code.

## Procedure

### 1. Identify code seams AND database / shared-state seams

A seam lets you change behavior without editing callers. Audit both layers before coding:
- **Code & network seams (in preference order):** existing interface → factory/DI binding → feature-flag router → module boundary → HTTP/gRPC gateway seam (strangler fig). If none exists, Step 1 is a boring, pure-refactor commit introducing the seam with characterization tests passing before and after.
- **Database & shared-state seams:** Monolith extractions fail when the new service still joins directly onto monolith tables. Break shared state explicitly:
  - **Logical views:** Expose a read-only compatibility view while physical tables move.
  - **Anti-corruption layer (ACL):** Translate legacy codes, nulls, and schemas at the boundary so legacy leaks never enter the new domain model.
  - **Transactional outbox / CDC:** Replace cross-module writes with an outbox table committed atomically alongside the local write, published asynchronously via CDC/poller.
  - **Breaking distributed transactions:** Replace cross-table ACID joins / 2PC with explicit domain events, idempotency keys, and compensating actions (sagas).

### 2. Select the migration pattern and isolate side effects

Choose **Branch by abstraction** (in-place replacement), **Strangler fig** (route-by-route subsystem extraction), **Adapter / ACL insertion** (shape translation), or **Dark-launch / Parallel run** (live parity proof). For dark launch, **verify side-effect isolation first**: shadow execution must be read-only or redirect writes, payments, emails, and outbound events to isolated sinks — discarding an HTTP response does not undo a charge or published event.

### 3. Engineer parity-diffing and dark-launch mechanics (Scientist pattern)

When comparing old vs new implementations on live traffic:
- **Nondeterministic field scrubbing:** Normalize or mask expected non-deterministic differences (timestamps, request UUIDs, floating-point tolerance, unordered collection sort order) before diffing so real regressions are not buried in false alarms.
- **Async latency isolation:** Execute the candidate path asynchronously on a bounded worker pool with strict timeouts, CPU/DB load caps, and an instant kill switch so a slow candidate can never degrade live `p99` latency.
- **Mismatch budget & promotion gate:** Set an explicit quantitative promotion gate (e.g., `< 0.01%` unexplained mismatches over 7 consecutive days across all active tenant tiers) and log structured diff summaries without raw PII.

### 4. Roll out with sticky per-tenant routing and ship every step separately

- **Strict separation of commits:** Never mix a structural refactor PR with a behavior change. Steps 1–3 (introduce seam, migrate callers, land inactive new implementation) must carry **zero behavior change** so reviewers verify them by reading.
- **Sticky per-tenant routing:** When shifting live traffic (`1% -> 10% -> 100%`), route deterministically by `tenant_id` or `account_id` (not random per-request percentages) so a single customer never bounces between legacy and new state or pricing logic mid-session.

### 5. Enforce flag-debt expiry and document safe pause points

Name the **deletion condition, expiry date, and owner** for the old path and feature flag before turning the flag on (e.g., remove within 30 days of 100% traffic). If priorities pause the refactor mid-way, leave the system coherent and record the exact pause state and remaining steps so future engineers do not inherit an undocumented dual-path puzzle.

**Stop** when code and DB seams, characterization coverage, dark-launch isolation/scrubbing/mismatch budget, sticky rollout steps, flag-expiry owner, and pause-point state are recorded in the ADR and change log — or gaps are tagged `[unverified]`.

## Output

Record target architecture in `<workspace>/adr/NNNN-<slug>.md` and append the execution tracker to `<workspace>/06b-change-log.md` (creating it with valid OKF v0.3 frontmatter if absent):

```markdown
---
type: Runbook
title: "Refactor Change Log — Extract Pricing Engine from Order Monolith (Synthetic Example)"
description: "Incremental branch-by-abstraction, transactional outbox DB seam, Scientist parity-diffing, and sticky tenant rollout."
tags: [refactor-seams, strangler-fig, outbox, dark-launch]
status: draft
generated:
  by: fde-skills/refactor-seams
  at: "2026-04-10T19:00:00Z"
sources:
  - id: adr-0011
    resource: "/adr/0011-pricing-extraction.md"
    title: "ADR-0011: Pricing service boundary and outbox seam"
  - id: char-tests
    resource: "repo:tests/characterization/pricing_parity_test.py"
    title: "34 characterization tests pinning legacy pricing"
x-fde-engagement: acme-monolith-extraction
x-fde-source-revision: acme/orders-monolith@12ab34c
x-fde-confidence: "Code seam, outbox DDL, and dark-launch metrics [confirmed]; legacy BI view consumers [inferred]."
x-fde-owner: "team:pricing-platform"
x-fde-skill: refactor-seams
---

# Refactor change log — Extract Pricing from Order Monolith

## Executive verdict
Pricing extraction uses a `PricingCalculator` code seam plus a **read-only SQL view + transactional outbox** database seam to eliminate shared-table joins without a big-bang rewrite `[confirmed]`[^adr-0011]. Characterization tests (34 cases) and a 7-day async dark launch confirmed `0.002%` mismatches (2 legacy rounding quirks resolved in ADR-0011); sticky tenant rollout is at 25% with flag removal scheduled for `2026-05-30`.

```mermaid
flowchart LR
  CALL["Order Callers (14)"] --> SEAM["PricingCalculator Seam + Sticky Tenant Router"]
  SEAM -->|Control| OLD["Legacy Monolith Pricing"]
  SEAM -->|Async Shadow / Active| ACL["Anti-Corruption Layer -> New Pricing Svc"]
  OLD --> DIFF["Scientist Diff (Scrubbed UUID/TS, Budget <0.01%)"]
  ACL --> DIFF
  ACL --> OUT["Transactional Outbox -> CDC -> Monolith Read View"]
```

## Incremental step tracker (`06b-change-log.md`)
| Step | Seam / Action | Behavior change? | PR / Evidence | Status & Owner |
|---|---|---|---|---|
| 1 | Pin legacy pricing with 34 characterization tests | None | PR #401 `[confirmed]`[^char-tests] | Done (`team:pricing-platform`) |
| 2 | Introduce `PricingCalculator` interface + DB outbox/view seam | None | PR #402, #404 `[confirmed]` | Done (`team:pricing-platform`) |
| 3 | Migrate 14 monolith callers to seam | None | PR #405–408 `[confirmed]` | Done (`team:pricing-platform`) |
| 4 | Deploy new pricing behind ACL + **async Scientist dark launch** (50ms timeout, scrubbed `quote_id`/`quoted_at`, writes suppressed) | Shadow only | PR #412 `[confirmed]` | Done — 0.002% diff (below 0.01% gate) |
| 5 | Sticky per-tenant routing (`hash(tenant_id)`) 5% → 25% → 100% | **Yes** | PR #415 (currently 25%) | In progress (`team:pricing-platform`) |
| 6 | **Delete legacy path + remove flag** (flag expiry `2026-05-30`) | Cleanup | Ticket `PRC-490` | Scheduled (`team:pricing-platform`) |

**If paused here:** System is coherent and releasable at 25% sticky tenant traffic; rollback is a single flag flip (`0%`). Completing requires Step 5 (100%) and Step 6 (cleanup).

## Gaps and unknowns
- Two ad-hoc warehouse queries referencing `monolith.pricing_rules` directly instead of `v_pricing_rules` are `[unverified]` — owner: `team:data-analytics` (must verify before Step 6).

## Related concepts
- Target decision: [/adr/0011-pricing-extraction.md](/adr/0011-pricing-extraction.md)
- Business rules extracted: [/traces/rules-pricing.md](/traces/rules-pricing.md) (`business-rule-extraction`)
- Blast radius: [/06-blast-radius-pricing.md](/06-blast-radius-pricing.md) *(if `fde-core` installed)*

[^adr-0011]: `/adr/0011-pricing-extraction.md`
[^char-tests]: `repo:tests/characterization/pricing_parity_test.py`
```

## Common traps

- **Extracting code while keeping shared database tables.** Two services writing the same table creates a distributed monolith worse than the original.
- **Dark-launching without side-effect isolation or async latency bounds.** Duplicate payments or slow shadow queries degrade live production immediately.
- **Diffing raw responses without scrubbing nondeterministic fields.** UUID and timestamp noise drowns real logic bugs until engineers ignore alerts.
- **Random per-request percentage rollouts on stateful flows.** Always use sticky per-tenant/entity routing so sessions stay consistent.
- **Bundling structural refactors with behavior changes.** Breaks code review and `git bisect`.
- **No flag-expiry date or deletion owner.** Leaves both implementations and permanent conditional sprawl in production forever.
