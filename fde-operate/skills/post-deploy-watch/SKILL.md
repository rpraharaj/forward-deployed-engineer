---
name: post-deploy-watch
description: "Plan and execute the post-release observation window—canary-vs-baseline checks, bake-time gates, prod-safe synthetic smokes, business metrics, and pre-agreed rollback triggers—turning 'seems fine' into recorded verification. Use immediately after a non-routine deploy, during staged rollouts, or when shipping accepted residual risk. Not for active outage containment (incident-triage), adding missing telemetry (observability-gap), or pre-deploy sign-off (release-readiness)."
---

# Post-deploy watch

The verification work that starts the moment the pipeline turns green.

## Why this exists

Treating a green deploy pipeline as "done" causes two classic failures: nobody watches and a subtle defect surfaces days later when its link to the deploy is cold, or someone glances at a dashboard and declares it "fine"—a feeling indistinguishable from not looking.

This skill closes the loop opened by `release-readiness` *(if `fde-core` is installed)*: every accepted residual unknown becomes a concrete watch item with a baseline, a window, an owner, and a pre-agreed stop/rollback trigger.

## When this applies

- Immediately after any non-routine production deploy
- During a staged, canary, or percentage rollout
- When a change shipped with accepted residual risk or first-time production paths

## When it doesn't

- Something is already broken in production — use `incident-triage` *(if `fde-core` is installed)*
- Telemetry, alerts, or trace propagation are missing — use `observability-gap`
- Deciding whether a release is safe to ship before deploy — use `release-readiness` *(if `fde-core` is installed)*
- Routine low-risk deploys in a mature pipeline with automated canary gates

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

**Appended-artifact header rule:** If `<workspace>/runbooks/deploy-<change>.md` already exists, preserve all prior sections and unknown `x-*` keys, refresh `generated.at` and `sources`, and append `## Post-deploy watch` with its own UTC timestamp and revision. If no deploy runbook exists yet, create `<workspace>/runbooks/deploy-<change>.md` with full valid OKF v0.3 frontmatter (`type: Runbook`) before writing the watch record.

- `<workspace>/08-release-readiness.md` *(optional)* — residual unknowns become watch items
- `<workspace>/runbooks/deploy-<change>.md` *(optional)* — pre-agreed rollback triggers and decider
- `<workspace>/03b-nfrs.md` *(optional)* — SLO and latency targets

## Procedure

### 1. Derive the watch list from residual unknowns and downstream risks

Every residual unknown accepted before release becomes an explicit watch item: state what the pessimistic failure looks like and where it appears. Always watch four layers:
1. **Golden technical signals:** error rate, p95/p99 latency, throughput, saturation.
2. **Primary business KPI:** conversion, refund success rate, settlement match—healthy technical dashboards routinely hide halved business outcomes.
3. **Downstream & infrastructure health:** queue oldest-message age & **DLQ inflow**, **DB lock waits / replication lag / connection pools**, and **RUM / client-side error rates** (browser JS or mobile crash spikes).
4. **Accepted residual unknowns** from release sign-off.

### 2. Use canary-vs-baseline comparison and explicit bake-time gates

Capture pre-deploy normal + peak baselines, and during staged rollouts **compare canary cohort vs stable baseline simultaneously**—same-window cohort comparison eliminates diurnal/weekly traffic noise that makes single-line charts ambiguous.

Gate promotion with explicit bake times (adapt to traffic volume):
- **1% (canary)** → bake 15–30 min (immediate crashes, 5xx, smoke pass)
- **10%** → bake 30–60 min (tail latency, downstream lag, DB locks)
- **50%** → bake 1–2 h across a load peak (resource saturation, RUM, business KPI parity)
- **100%** → passive watch matched to slow failure modes (leaks, batch, reconciliation)

### 3. Run prod-safe synthetic smokes immediately

Verify real behavior within minutes of deploy—not just pod health. Use **prod-safe synthetic markers**: a dedicated test tenant, idempotent/self-reversing probe, or flagged dry-run header so smokes **never pollute financial ledgers, customer emails, analytics, or external partner feeds**. If the feature is dark-launched behind a 0% flag, smoke the *existing* path to prove shared code did not regress.

### 4. Match observation window to failure mode and name the handover

| Failure mode | Minimum window |
|---|---|
| Immediate errors / contract breaks | 15–30 minutes |
| Latency, DB locks, or saturation | 1–2 hours through a traffic peak |
| Memory / connection / handle leaks | 24–72 hours |
| Scheduled batch or reconciliation job | Until next run completes and ties out |

Assign a named role (`team:<role>`) per window. If the window crosses shift end, explicitly hand over triggers and runbook to on-call—an unhanded-over watch silently stops when you close your laptop.

### 5. Enforce pre-agreed triggers—and distinguish rollback vs fix-forward

Execute rollback triggers as pre-agreed; never renegotiate thresholds downward under pressure ("it looks like it's recovering").

**Rollback vs fix-forward escalation bridge:** Before rolling back, check whether any **non-reversible step** has already executed (destructive DB migration, external webhook/email emitted, incompatible state written). If reversible, execute the runbook rollback. If non-reversible, **freeze rollout promotion immediately, escalate to `incident-triage` *(if `fde-core` is installed)*, and coordinate fix-forward or compensating containment** with the designated release authority.

### 6. Record the outcome and close or carry forward unknowns

Document observed metrics with numbers, close resolved residual unknowns as `[confirmed]`, and carry any long-horizon open items (e.g., month-end recon) into `handover-pack` *(if `fde-core` is installed)*. After stability holds, hand business impact attribution to `outcome-measurement` and usage tracking to `adoption-plan` *(if `fde-core` is installed)*.

**Stop** when the active rollout window closes (all rings promoted or rolled back/escalated), observed metrics and smoke checks are logged, and every residual unknown is either closed or explicitly handed over with an owner and date.

## Output

Append to (or initialize with OKF v0.3 frontmatter) `<workspace>/runbooks/deploy-<change>.md` (`type: Runbook`):

````markdown
---
type: Runbook
title: Deploy & Post-Deploy Watch — Multi-Currency Refunds
description: Staged rollout gates, canary-vs-baseline verification, prod-safe smokes, and rollback triggers for multi-currency refunds.
tags: [deployment, post-deploy-watch, canary, runbook]
status: rehearsed
generated:
  by: fde-skills/post-deploy-watch
  at: "2026-04-12T18:30:00Z"
sources:
  - id: readiness
    resource: "/08-release-readiness.md"
    title: "Release readiness & accepted residual risks"
  - id: telemetry
    resource: "metrics://prod/refunds/2026-04-12T14:00Z-18:00Z"
    title: "Production canary vs baseline telemetry snapshot"
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-svc@e4b91a2
x-fde-confidence: "1%→100% canary parity and smokes [confirmed]; month-end settlement recon [unverified] until 2026-04-30."
x-fde-owner: "team:payments-sre"
x-fde-skill: post-deploy-watch
---

## Post-deploy watch

**Executive verdict:** Multi-currency refund rollout progressed `1% → 10% → 50% → 100%` across 4 hours with zero rollback triggers tripped `[confirmed]`[^telemetry]. Canary matched baseline across error rate, p95 latency, DB locks, DLQ, and RUM; one long-horizon residual unknown (month-end recon) remains open under `team:finance-ops` until 2026-04-30.

```mermaid
flowchart LR
  G1["1% Canary (20m)"] --> G2["10% (45m)"] --> G3["50% Peak (90m)"] --> G4["100% + Passive"]
  G1 & G2 & G3 -- "Trigger Tripped" --> Rev{"Reversible?"}
  Rev -- Yes --> RB["Execute Runbook Rollback"]
  Rev -- No --> Esc["Freeze Promotion → incident-triage (Fix-Forward)"]
```

### Canary vs baseline & downstream signals (50% peak window, 15:30–17:00 UTC)
| Signal | Baseline Cohort | Canary Cohort | Target / Trigger | Verdict |
|---|---|---|---|---|
| 5xx error rate | 0.08% | 0.09% | < 0.5% `[confirmed]`[^telemetry] | ✅ Pass |
| Refund p95 latency | 0.72s | 0.76s | < 1.0s `[confirmed]`[^telemetry] | ✅ Pass |
| Refund success rate (KPI) | 99.4% | 99.4% | ≥ 99.0% `[confirmed]`[^telemetry] | ✅ Pass |
| DLQ inflow / DB lock wait | 0 / 12ms | 0 / 14ms | 0 / < 100ms `[confirmed]`[^telemetry] | ✅ Pass |
| RUM checkout JS errors | 0.02% | 0.02% | < 0.1% `[confirmed]`[^telemetry] | ✅ Pass |

### Prod-safe synthetic smoke checks
| # | Check | Isolation Marker | Expected | Result (UTC) |
|---|---|---|---|---|
| 1 | EUR refund end to end | `tenant=synth-canary` (excluded from ledger/email) | Currency stored, reversed cleanly | ✅ 14:12 |
| 2 | Legacy GBP refund path | `tenant=synth-canary` | Unchanged behavior | ✅ 14:15 |

### Residual unknowns disposition
| # | Residual Unknown | Watch Target | Outcome / Owner |
|---|---|---|---|
| 1 | Peak-load DB contention | DB lock wait & p95 at 16:00 UTC peak | Resolved `[confirmed]`[^telemetry] |
| 2 | Month-end FX settlement | Settlement batch tie-out | ⏳ Open until 2026-04-30 (`team:finance-ops`) |

## Gaps and unknowns
- Month-end FX settlement job has not yet run on EUR records `[unverified]`[^readiness] — owner: `team:finance-ops`, due 2026-04-30.

## Related concepts
- [Release readiness](/08-release-readiness.md)
- [Observability gaps](/07c-observability.md)
- [Handover pack](/09-handover.md)
````

## Common traps

- **Comparing post-deploy metrics only to "earlier today" without a concurrent baseline cohort.** Diurnal dips look like regressions and spikes hide real bugs.
- **Running live production smokes without synthetic isolation.** Pollutes accounting ledgers, sends real customer emails, and corrupts KPIs.
- **Blindly rolling back after a non-reversible step.** Escalate to `incident-triage` and fix forward when schema or external side effects cannot rewind safely.
- **Watching only backend 5xx/latency.** Missed DLQ spikes, DB lock waits, RUM client crashes, and halved business KPIs happen behind green backend dashboards.
- **Ending the watch when you log off.** Explicitly hand over multi-hour and multi-day windows to on-call with written triggers.
