---
name: deploy-runbook
description: "Write an executable, 2am-safe deployment and rehearsed rollback runbook with pinned artifact digests, pre-checks, comms milestones, numeric observation baselines, one-way doors, and rollback-failure fallbacks. Use before a first or risky production deploy, for CAB evidence, or when deploy steps live in one person's head. Not for major cutover windows (cutover-plan), extended monitoring (post-deploy-watch), or executing unauthorized live production commands."
---

# Deploy runbook

The procedure someone else can execute safely under pressure at 2am.

## Why this exists

Deployment steps trapped in one engineer's head fail the moment segregation of duties, on-call rotation, or leave puts someone else at the keyboard. Worse, **an unrehearsed rollback is a hypothesis** — staging rehearsal routinely exposes irreversible migrations, missing deployer permissions, or 40-minute restore times while fixing them is still cheap.

## When this applies / when it doesn't

**Applies:** First deploy of anything new or risky; CAB/audit requires an executable procedure; deploy steps are undocumented; changes involving migrations, feature flags, or multi-component ordering.
**Does not apply:** Routine deploys on a verified CD pipeline with automated rollback; throwaway local environments; multi-system cutover windows (`cutover-plan` *(fde-migration)*).
**Fast-path / Timeboxed mode (20 min):** For an urgent low-blast-radius hotfix on a familiar pipeline, record the pinned artifact digest/SHA, 3 pre-checks, exact deploy + smoke-check + comms steps, numeric rollback trigger, and rollback + `If rollback fails` command; explicitly mark rollback rehearsal `[unverified]`.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Detect build/deploy stack via `../_shared/stack-detection.md` and read `references/patterns-by-topology.md` for IaC/Terraform, GitOps/ArgoCD, Kubernetes/Helm, DB lock recovery, and dual-key secret rotation patterns.

- `<workspace>/06-blast-radius-*.md` — skew and consumer risks
- `<workspace>/07-verification.md` — proven checks and accepted gaps
- `<workspace>/01-environment.md` + CI/CD pipeline configs — the real deploy path
- `<workspace>/08b-change-control.md` — SoD deployer, freeze windows, CAB ref (if missing, offer `change-control-navigation`)

**Live-execution authorization guardrail:** Authoring this runbook does **not** authorize running production commands or sending release announcements. Execute live steps only after explicit user authorization, approved change ticket (`08b-change-control.md`), and execution by the designated SoD deployer.

## Procedure

### 1. Read the actual pipeline and apply topology patterns

Inspect CI/CD and infrastructure definitions first — a runbook contradicting the pipeline is dangerous. Confirm gates, component order, SoD deployer role, and topology specifics from `references/patterns-by-topology.md` (pinned `@sha256` digests, saved `tfplan`, GitOps `git revert`, DB `lock_timeout`, or dual-key secret order).

### 2. Write evaluable pre-checks

Every pre-check must return a clear pass/fail in under a minute: verification gaps accepted, CAB ref approved, no freeze active, upstream dependencies healthy, **exact artifact version + immutable SHA/digest** verified in registry (never `:latest`), rollback rehearsal recorded, dashboards open, and required roles present.

### 3. Write ordered steps with Comms rows and numeric observations

Write for a competent stranger at 2am: exact commands, explicit expected output, and exact branch if it fails. Order safely (additive schema first -> deploy dark behind flag -> smoke check -> staged ramp). Include explicit **Comms rows** (start, ramp, completion, or rollback notices to the release channel — drafted in advance, sent only when authorized). Every observation step needs a **metric name, target threshold, and current normal baseline**.

### 4. Define rollback triggers, one-way doors, and `If rollback fails`

Agree numeric rollback triggers + sustained observation windows + named decision-maker role *before* deploy day. Mark every **one-way door** (destructive DDL, external webhook/partner notification, Terraform force-replace). For every rollback step, specify **`If rollback fails`** (secondary recovery: lock-table repair, forward-fix hotfix, or backup restore with RTO) and explicitly state what happens to **records written in the new shape** between deploy and rollback.

### 5. Rehearse rollback in staging, define watch window, and stop

Rehearse the full rollback in non-prod and record actual duration (`status: rehearsed`). If rehearsal is impossible, tag `[unverified]` prominently (`release-readiness` flags this as a material gap). Delegate long post-deploy telemetry to `post-deploy-watch` *(fde-operate)* if installed; otherwise keep the watch window and stop criteria here.

**Stop** when pre-checks, pinned artifact digest, ordered steps (with Comms + numeric baselines), one-way doors, rollback triggers, rollback steps (with `If rollback fails` + new-shape data handling), rehearsal status, and watch ownership are recorded.

## Output template

Write to `<workspace>/runbooks/deploy-<service-or-change>.md`:

````markdown
---
type: Runbook
title: Deploy runbook — <change>
description: Executable production deploy, comms milestones, numeric observation baselines, and rehearsed rollback procedure.
tags: [runbook, deployment, rollback]
status: rehearsed
generated:
  by: fde-skills/deploy-runbook
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: ci-pipe
    resource: ".github/workflows/prod-deploy.yml"
    title: Production deployment pipeline
  - id: cc
    resource: /08b-change-control.md
    title: Change control and SoD record
  - id: verif
    resource: /07-verification.md
    title: Verification record
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Forward and rollback steps confirmed via staging rehearsal (4m10s); prod traffic baseline confirmed from APM"
x-fde-owner: "team:release-mgmt"
x-fde-skill: deploy-runbook
---

# Deploy runbook — <change>

## Executive verdict
Additive migration (`V219`) + dark deploy of `billing-service@sha256:9b4e...` behind `refund-currency` (default OFF) `[confirmed]`[^verif]. SoD applies: executed by On-Rota Release Engineer (`team:release-mgmt`), observed by `team:payments-eng`. Staging rollback rehearsed in **4m 10s** `[confirmed]`.

## Deploy & rollback flow

```mermaid
stateDiagram-v2
  [*] --> PreChecks
  PreChecks --> Migrate: all green
  Migrate --> DeployDark: V219 applied
  Migrate --> RollbackR2: lock timeout
  DeployDark --> Ramp5: smoke 200 OK
  DeployDark --> RollbackR1: rollout stall
  Ramp5 --> Ramp100: 15m healthy
  Ramp5 --> RollbackR3: trigger breached
  Ramp100 --> WatchWindow: 30m healthy
  Ramp100 --> RollbackR3: trigger breached
```

## Pre-checks
- [ ] `07-verification.md` complete; gaps accepted · CAB `CHG0042105` approved · No freeze active (`08b-change-control.md`)
- [ ] Artifact `billing-service:v2.4.0@sha256:9b4e1a...` present in registry; previous `v2.3.1@sha256:7c2d0f...` verified
- [ ] Rollback rehearsed in staging (2026-03-14, 4m 10s) · Dashboards open · `team:release-mgmt` + `team:payments-eng` on call

## Steps
| # | Kind | Action | Command / Channel | Expect | If not |
|---|---|---|---|---|---|
| 1 | Comms | Announce deploy start | `#prod-releases` (authorized template) | Notice posted with `CHG0042105` | Hold start |
| 2 | Prep | Record live digest | `kubectl -n pay get deploy billing -o jsonpath='{.spec.template.spec.containers[0].image}'` | `v2.3.1@sha256:7c2d0f...` | Stop — cannot verify rollback target |
| 3 | DB | Apply additive DDL | `PGOPTIONS='-c lock_timeout=3s' ./scripts/migrate.sh prod` | `V219 applied` in <5s | Lock timeout -> **R2** |
| 4 | App | Deploy dark (flag OFF) | `helm upgrade billing ./chart --set image.digest=sha256:9b4e1a... --wait --timeout 5m` | 4/4 pods Ready <3m | Stall -> **R1** |
| 5 | Verify | Smoke check | `curl -sf https://pay.internal/healthz` | `200`, `version: v2.4.0` | -> **R1** |
| 6 | Flag | Ramp 5% + **Observe 15m** | Flag console `refund-currency=5%` + APM | `refund_errors` <5/m (base 1/m); p95 <1.0s | -> **R3** |
| 7 | Flag | Ramp 100% + **Observe 30m** | Flag console `refund-currency=100%` + APM | Same thresholds; zero DLQ growth | -> **R3** |
| 8 | Comms | Announce completion | `#prod-releases` + close `CHG0042105` watch note | Stakeholders notified | Follow up |

## One-way doors
| After step | Irreversible effect | Verify before crossing |
|---|---|---|
| Step 6 (5% ramp) | External FX settlement webhooks include `currency` field `[confirmed]` | Confirm staging webhook receiver accepts additive field |

## Rollback triggers
| # | Condition | Sustained window | Decision-maker |
|---|---|---|---|
| 1 | `refund_errors` > 20/min (baseline 1/min) | 5 min | On-Call Engineer (`team:payments-eng`) — no escalation needed |
| 2 | p95 latency > 2.0s (baseline 0.4s) | 5 min | On-Call Engineer (`team:payments-eng`) |
| 3 | Any settlement ledger mismatch | Immediate | Halt + escalate to Eng Lead (`team:payments-eng`) & FinOps Lead (`team:finops`) |

## Rollback (Rehearsed: staging 2026-03-14, 4m 10s)
| # | Action | Command | Expect | If rollback fails |
|---|---|---|---|---|
| R3 | Disable flag | Flag console `refund-currency=0%` + post rollback notice in `#prod-releases` | Errors return to baseline <=2m | Redeploy previous artifact (**R1**) immediately |
| R1 | Revert app digest | `helm rollback billing <prev-rev> --wait --timeout 5m` | `v2.3.1@sha256:7c2d0f...` Ready | Apply GitOps `git revert` commit; escalate to Platform Lead (`team:platform`) |
| R2 | Migration recovery | None if `V219` clean (additive); if lock-table dirty, check `pg_stat_activity` first | Zero active migration PIDs; table unlocked | Follow DB lock recovery in `patterns-by-topology.md`; page DBA Lead (`team:dba`) |

**Records written in new shape:** Rows with `currency` populated remain valid; `v2.3.1` ignores the nullable column `[confirmed]`[^verif].

## Post-deploy watch & execution log
- **Watch owner:** On-Call Engineer (`team:payments-eng`) · **Duration:** 24h (includes first nightly ETL) · **Rollback-safe until:** `v2.3.1` retirement (+14d).
- **Execution log:** `| Date | Env | Executor role | Outcome | Notes |` (append on each run).

## Gaps and unknowns
- First nightly FinOps ETL run against populated `currency` rows is `[unverified]` in prod — monitored explicitly during the 24h watch window.

## Related concepts
- [Blast radius](/06-blast-radius-refund-currency.md)
- [Verification plan](/07-verification.md)
- [Change control](/08b-change-control.md)
````

## Common traps

- **Running live production steps without explicit authorization and SoD sign-off.**
- **Writing an unrehearsed rollback** or omitting `If rollback fails` when the first undo command breaks.
- **Deploying mutable tags (`:latest`)** or omitting numeric baselines on observation steps.
- **Forgetting records written in the new shape** or skipping start/rollback comms rows.
