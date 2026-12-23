---
name: cutover-plan
description: "Plan and rehearse a stateful system switchover covering DNS TTL pre-lowering, queue and cron freeze, DB sequence collision guards, consistency window, point of no return, reverse-CDC vs fix-forward, and T-minus roles. Use when replacing a legacy system or swapping platforms at go-live. Not for ordinary deploys (deploy-runbook), live DDL (db-change-management), retiring idle systems (decommission-plan), or bulk cleansing (historical-data-migration)."
---

# Cutover plan

Swapping two live stateful systems safely — and knowing the exact minute rollback stops being cheap.

## Why this exists

A code deploy changes binaries; a cutover changes **state**, and state does not roll back cleanly. Once the new system accepts a write the old system never saw, "just switch back" stops being a rollback and becomes an emergency data-reconciliation project. Most failed cutovers are not failures of the new application — they are unscripted seams in the twenty minutes around switchover: stale DNS caches still routing to the old host, a forgotten cron job writing after the API freeze, colliding auto-increment IDs, or an untested promise of rollback after the point of no return.

## When this applies / when it doesn't

- **Applies:** Replatform or legacy-system replacement where stateful data moves and two systems briefly coexist; phased tenant/region go-lives; parallel-run switchovers with a defined cutover window.
- **Doesn't apply:** Standard application deployments (`deploy-runbook` if `fde-core` is installed); live schema alterations on one database (`db-change-management` if `fde-data` is installed); retiring an already-idle system (`decommission-plan`); standalone bulk data cleansing and mock loads (`historical-data-migration` if `fde-data` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Runbook`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep credentials and personal emails out of artifacts (use `team:<role>`). Prepare drafts by default; never trigger a live write freeze, DNS switch, or production cutover without explicit authorization from the designated release authority.
- **Inputs:** `<workspace>/06-blast-radius-*.md` and `<workspace>/07-verification.md` *(if `fde-core` is installed)*. Where `fde-data` is installed, read `<workspace>/traces/data-model-<area>.md` (`data-archaeology`), `<workspace>/data/migration-<name>.md` (`historical-data-migration`), `<workspace>/data/reconciliation-<name>.md` (`data-reconciliation`), and `db-change-management` runbooks; **standalone fallback if `fde-data` is absent:** inspect legacy eras, consumer inventories, rehearsed delta timings, and tie-out checks directly and tag any unmeasured item `[unverified]`.

## Procedure

### 1. Select cutover shape and isolate parallel-run side effects

Choose explicitly: **Big bang** (hard outage window, small state), **Parallel run** (both run, old authoritative until parity proven), **Phased by segment** (tranches by tenant/region — safest when cleanly partitionable), or **Strangler** (route-by-route via `refactor-seams`). For **Parallel run**, verify shadow writes hit isolated storage and suppress or sandbox all external side effects (payments, emails, webhooks, partner APIs) before routing live traffic.

### 2. Prepare network, queues, sequences, and caches ahead of `T-0`

Eliminate the four classic cutover-seam outages before the window opens:
- **DNS TTL pre-lowering (48–72h prior):** Lower DNS TTLs from `3600s`/`86400s` down to `60s` at least `2×` the old TTL before cutover so resolvers drain cleanly (restore TTL post-hypercare).
- **Async queue, Kafka consumer, and cron freeze:** During the consistency window, freezing only the HTTP API is insufficient. Pause cron/Airflow/batch schedulers, drain in-flight SQS/RabbitMQ/Kafka consumers, and disable retry workers so background jobs cannot write into the old database after the final delta begins.
- **DB sequence & auto-increment ID collision prevention:** Advance target database sequences/identity seeds well past `MAX(migrated_id) + safety_buffer` (or use disjoint odd/even offsets or UUIDv7) so new writes never collide with migrated keys or reverse-sync records.
- **Cache & session continuity:** Define Redis/CDN invalidation or namespace versioning, and confirm whether user sessions/JWTs survive switchover or require a planned re-authentication notice.

### 3. Define the consistency window and rehearsed final delta

Split data movement into **Bulk Load** (days prior) → **Delta Sync(s)** → **Final Delta** (inside the window). Answer explicitly: **what happens to a transaction submitted during the consistency window?** (API `503 Retry-After`, durable ingress queue + replay, or bounded dual-write). Rehearse the full dress rehearsal on production-sized data — **the measured final-delta duration sets your cutover window**. Route failed migration rows to a typed reject table with an owner; never drop silently.

### 4. Name the Point of No Return: reverse-CDC fallback vs honest fix-forward

Mark the exact step where the new system becomes authoritative. Then evaluate post-switchover recovery **honestly**:
- **Reverse-CDC fallback:** Only claim post-switchover rollback if live reverse replication (`New -> Old`) with collision-safe keys and lag alerts is **built and rehearsed in Dress Rehearsal**.
- **Honest fix-forward:** If reverse-CDC does not exist, state explicitly that crossing the Point of No Return commits to **fix-forward** (or destructive restore-from-backup losing post-cutover transactions). Decision-makers act differently when they know the truth.

### 5. Script T-minus countdown, stage abort gates, and war-room roles

Assign single-threaded war-room roles (`Cutover Commander`, `Go/No-Go Decider`, `Data/DB Lead`, `App/Infra Lead`, `Comms Lead`) and stage-specific abort triggers with pre-agreed thresholds (`A1` pre-freeze, `A2` pre-PoNR, `A3` post-PoNR recovery/fix-forward) so exhausted operators never improvise at 3am.

### 6. Schedule hypercare and legacy decommission

Define hypercare duration, ongoing reconciliation cadence, rollback-window expiry, and immediately open the `decommission-plan` ticket so the idle old system does not linger for years.

**Stop** when cutover shape, DNS/queue/sequence/cache guards, rehearsed final-delta timing, Point of No Return (reverse-CDC vs fix-forward), stage abort criteria, T-minus roles, and aftermath schedule are complete — or blocking gaps are flagged `[unverified]`.

## Output

Write to `<workspace>/runbooks/cutover-<name>.md`:

```markdown
---
type: Runbook
title: "Cutover Plan — Legacy Billing to Cloud Billing (Synthetic Example)"
description: "Phased EU-tranche cutover runbook with T-72h DNS TTL lowering, queue/cron freeze, sequence bump, PoNR, and abort gates."
tags: [cutover-plan, migration, runbook, go-live]
status: draft
generated:
  by: fde-skills/cutover-plan
  at: "2026-04-10T16:00:00Z"
sources:
  - id: dress-rehearsal
    resource: "etl:runs/dress-rehearsal-2026-04-08"
    title: "Timed Dress Rehearsal log (final delta 12m)"
  - id: tieout
    resource: "/data/reconciliation-erp-billing.md"
    title: "Pre-cutover reconciliation pack"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/billing-platform@c1d2e3f
x-fde-confidence: "Final delta timing & sequence guard [confirmed] in Dress Rehearsal; partner webhook IP allowlist [unverified]."
x-fde-owner: "team:release-engineering"
x-fde-skill: cutover-plan
---

# Cutover plan — Legacy Billing → Cloud Billing (Tranche 1: EU)

## Executive verdict
Tranche 1 (EU tenants, 4.8M invoices) cuts over via a **35-minute write-freeze window** on 2026-05-02 02:00 UTC, backed by a rehearsed 12-minute final delta and zero-variance tie-out `[confirmed]`[^dress-rehearsal]. Because reverse-CDC (`New -> Old`) is not implemented, **Step T+00:25 is a hard Point of No Return (fix-forward only)**; DNS TTLs drop to 60s at `T-72h` and all Kafka consumers/cron jobs pause before final delta.

```mermaid
flowchart LR
  P1["T-72h: Lower DNS TTL=60s"] --> P2["T-00:00: Freeze API + Pause Kafka/Cron"]
  P2 --> P3["T+00:05: Final Delta (12m) + Bump DB Seq"]
  P3 --> P4["T+00:18: Reconcile Tie-Out (Gate A2)"]
  P4 -->|PASS| PONR["T+00:25: POINT OF NO RETURN (Switch Routing + Flush Cache)"]
  P4 -->|FAIL| ABORT["A2 Abort: Unfreeze Old (Cheap)"]
  PONR --> LIVE["T+00:30: Unfreeze New + 48h Hypercare (Fix-Forward)"]
```

## War-room roles & T-minus countdown
| T-minus | Stage | Action & Verification | Owner Role | Abort Gate |
|---|---|---|---|---|
| `T-72h` | Pre-cutover | Lower `api.billing.example` DNS TTL `3600s -> 60s`; verify propagation | `team:infra-ops` | A1 (reschedule) |
| `T-24h` | Pre-cutover | Confirm Delta 2 reconciliation (`0` unexplained variance) & webhook sandbox off | `team:data-eng` | A1 (reschedule) |
| `T-00:00` | Freeze | Return `503 Retry-After: 1800` on write APIs; **pause Airflow DAGs, cron & drain Kafka `billing-events` lag to `0`** | `team:app-ops` | A1 (unfreeze) |
| `T+00:05` | Final delta | Run final delta (rehearsed `12m`); **advance Postgres `invoice_id_seq` to `MAX+1,000,000`** | `team:data-eng` | A2 (unfreeze old) |
| `T+00:18` | Tie-out | Run attested reconciliation script (counts + `SUM(ABS)` + hashes) | `team:finance-ops` | A2 (unfreeze old) |
| `T+00:25` | **POINT OF NO RETURN** | Switch gateway/DNS to Cloud Billing; flush Redis keyspace `v1:*` → `v2:*`; JWT signing key shared so sessions persist | `team:release-commander` | **A3 (Fix-forward)** |
| `T+00:30` | Live | Unfreeze writes, resume Kafka consumers on new cluster, run synthetic canary | `team:app-ops` | A3 (Fix-forward) |

## Point of no return & abort criteria
- **Point of no return (`T+00:25`):** No reverse-CDC exists (`New -> Old`). Crossing `T+00:25` commits to **fix-forward**. Reverting to Legacy Billing after `T+00:25` would require a manual export/reconciliation outage of ~6h and is NOT a clean rollback.
- **A1 (`T-72h` to `T-00:00`):** Any Delta 2 mismatch or unpaused consumer → Commander (`team:release-commander`) reschedules.
- **A2 (`T+00:05` to `T+00:24`):** Final delta > `20m` or any unexplained reconciliation variance → Decider (`team:vp-eng`) lifts freeze on Legacy Billing. Zero data loss.
- **A3 (`T+00:25+`):** Error rate > `2%` or payment failure sustained `5m` → Commander + App Lead execute **Fix-Forward Runbook** (toggle feature flags / hotfix / pause affected tenant queue).

## Aftermath & handoff
- **Hypercare:** 48h dedicated war room (`team:app-ops` + `team:data-eng`); daily reconciliation for 14 days.
- **DNS TTL restore:** Raise TTL back to `3600s` at `T+72h`.
- **Legacy retirement:** Old EU cluster enters Read-Only at `T+7d`; governed by `/runbooks/decommission-legacy-billing.md` (`decommission-plan`).

## Gaps and unknowns
- Partner webhook egress IP allowlist confirmation for two EU banks is `[unverified]` — owner: `team:partner-ops`, due `T-48h`.

## Related concepts
- Historical load & crosswalk: [/data/migration-erp-billing.md](/data/migration-erp-billing.md) (`historical-data-migration`, if `fde-data` installed)
- Reconciliation pack: [/data/reconciliation-erp-billing.md](/data/reconciliation-erp-billing.md) (`data-reconciliation`, if `fde-data` installed)
- Retirement runbook: [/runbooks/decommission-legacy-billing.md](/runbooks/decommission-legacy-billing.md) (`decommission-plan`)

[^dress-rehearsal]: `etl:runs/dress-rehearsal-2026-04-08`
[^tieout]: `/data/reconciliation-erp-billing.md`
```

## Common traps

- **Forgetting DNS TTL pre-lowering.** Switching DNS with a 24-hour TTL splits live writes across old and new systems for a full day.
- **Freezing HTTP APIs while leaving Kafka consumers, queues, and cron jobs running.** Background workers silently write into the legacy database mid-delta.
- **Skipping DB sequence/auto-increment resets.** The first new order crashes with a primary-key collision against migrated rows.
- **Promising "clean rollback" without tested reverse-CDC.** Honesty about fix-forward changes how rigorously teams gate the Point of No Return.
- **Unrehearsed final-delta timing.** The measured dress-rehearsal delta *is* your window; guesses fail at 2am.
- **No scheduled `decommission-plan`.** Leaves the old system running idle and costing money for years.
