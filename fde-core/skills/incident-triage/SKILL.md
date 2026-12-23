---
name: incident-triage
description: "Produce a structured incident triage record working backward from a production symptom to mitigation and cause under time pressure, prioritizing mitigation over root cause. Use when production is broken or alerting, customers report errors, a batch job fails, or starting a rescue engagement. Not for dev-only bugs, routine slowness (nfr-validation), or postmortems (post-incident-review)."
---

# Incident triage

Finding the cause fast, in a system you don't know.

> **Fast-path / Timeboxed (active Sev-1, <15 min):** Run Steps 1–3 and 7 only — establish impact + start time, verify deployed SHA/flag/config changes, state **MITIGATING**, execute an authorized rollback/flag kill, and verify the impact metric returns to baseline. Defer full evidence correlation and written record (Steps 4–6, 8) until impact stabilizes.

## Why this exists

An FDE gets pulled into incidents on systems they have known for days — without knowing what normal looks like, where the logs live, or which `payments-*` service handles refunds. Your advantages are **no stale assumptions** and willingness to ask "walk me through this" while others perform competence.

The main discipline: **mitigation and diagnosis are different jobs.** Stop the bleeding first, understand it after, and say aloud which mode you are in.

## When this applies / when it doesn't

Use when production is broken, degraded, or alerting; customers report errors; a batch job fails or emits wrong output; or at the start of a rescue engagement.

Skip for development-only bugs (ordinary debugging), non-incident performance drift (`nfr-validation`), and post-incident write-ups or telemetry fixes (`post-incident-review` and `observability-gap`, both *fde-operate*).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md` when persisting the record.

**Incidents never wait for artifacts.** Use the resolver only to locate existing records (`02-system-map.md`, `runbooks/deploy-*.md`, traces); if none exists, do not run `fde-orient` or delay mitigation. Keep redacted working notes in the response and persist them once impact is stable.

## Procedure

### 1. Establish impact before cause

Answer **what is broken, for whom, since when, and whether it is worsening** before touching anything: observable symptom, affected users/tenants/regions, exact start timestamp (the single highest-value fact), and whether impact is ongoing, intermittent, or escalating.

### 2. Check what actually changed in production

Verify the **deployed artifact, container image digest, release tag, or running SHA** before running `git log` — `main` may be ahead of or behind what is actually running in production:

```bash
# Confirm deployed revision from runtime/CD first, then inspect that exact range
git log --oneline <previous-prod-sha>..<deployed-prod-sha>
git log --oneline --since="48 hours ago"
```

Check every non-code change surface for the same window and note any you cannot reach:

- CI/CD deploys, rollbacks, and canary weight shifts
- Feature-flag, runtime config, and secrets/key rotation audit logs
- **Database migrations, schema changes, or query-plan drift** (stale stats, new index, table bloat)
- **IAM, DNS, TLS certificate `Not After`, network/firewall, and Terraform/IaC applies**
- Scheduled/cron jobs whose start time matches the symptom onset
- Upstream/vendor status pages and third-party dependency health

### 3. Decide: mitigate or diagnose — and announce it

- **Mitigate first** when customers are actively impacted, impact is growing, or a safe rollback/flag kill exists. Rolling back without full root cause is correct here.
- **Diagnose first** when mitigation would destroy needed evidence, impact is already contained, or you do not know which change caused it.

State the mode explicitly in the incident channel. Send periodic updates using `stakeholder-brief` (every 15–30 minutes for active high-severity outages; draft first and send only when authorized).

### 4. Narrow systematically, not by intuition

Halve the search space and record what you rule out at every step: **which component** (first error in the call chain, not where it surfaces), **which instance** (one pod/host implies state/resource vs all implies code/config/dependency), **which requests** (tenant, region, payload shape), and **which layer** (app, DB, network, infra, vendor).

### 5. Read evidence in cheapest-first order

1. **The alert** — metric, threshold, evaluation window
2. **Error-rate and latency graphs** — step change vs ramp, exact onset
3. **Full stack trace** — including root causes and suppressed exceptions
4. **Correlation IDs** — trace one failing request across service boundaries
5. **Logs around the onset timestamp** — **read the first error, not the loudest** (later logs are cascade)
6. **Resource saturation** — CPU, memory, DB connections, thread pools, disk/IOPS
7. **Dependency health** — upstream timeouts, DNS, vendor errors

### 6. Form a falsifiable hypothesis

State it cleanly (*"Connection pool is exhausted because the 02:00 recon query holds connections >30s"*) and name the single check that would **prove it wrong**. If you cannot name a falsifying check, the hypothesis is too vague to act on.

### 7. Mitigate with the least risky authorized option

**Live-action authorization guardrail:** Never execute a production rollback, flag toggle, restart, failover, or config change unilaterally. Propose the exact command/action, blast radius, and rollback check, and obtain explicit authorization from the designated incident commander or release authority within team controls before acting (see `../_shared/workspace-conventions.md`).

Preference order: disable feature flag → roll back deploy → scale/shed load → restart → fail over → targeted config change → code fix (last resort).

**Data-corruption one-way-door warning:** Before rolling back a release that ran a schema migration, changed serialization/event formats, or mutated persisted state, verify whether the older binary can read data written during the incident. Rolling back blindly onto a new data shape can turn an availability outage into silent data corruption.

**Confirm mitigation:** Watch the impact-defining metric return to baseline. "Rolled back" is an action, not resolution.

### 8. Write the record and hand off

Capture the timeline, evidence, **what you ruled out**, and **what made diagnosis hard** while fresh. Route follow-ups cleanly: permanent code fixes via `safe-change`, blameless RCA/RFO via `post-incident-review` *(fde-operate)*, and telemetry/alerting gaps via `observability-gap` *(fde-operate)*.

**Stop** once production impact is stable, the mitigation metric is verified at baseline, the incident record (with ruled-out hypotheses and follow-up owners) is persisted, and post-incident handoffs are logged. Do not keep running deep root-cause analysis inside triage.

## Output template

Write to `<workspace>/incidents/<date>-<slug>.md`:

```markdown
---
type: Incident Record
title: Incident — Refund API 5xx Spike During Nightly Recon
description: Triage record for 2026-03-14 refund API outage mitigated by pausing nightly reconciliation.
tags: [incident, triage, payments, availability]
status: reviewed
generated:
  by: fde-skills/incident-triage
  at: "2026-03-14T03:20:00Z"
sources:
  - id: apm-err
    resource: "APM dashboard: payments-api error rate & DB pool (2026-03-14 01:55–03:15 UTC)"
    title: Payments API APM Metrics
  - id: deploy-log
    resource: "CD release log: payments-api@a3f9c1 (deployed 2026-03-12)"
    title: Production Deployment History
  - id: sys-map
    resource: /02-system-map.md
    title: System Map
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Mitigation and DB pool saturation [confirmed]; query-plan regression trigger [inferred]; upstream FX latency ruled out [confirmed]."
x-fde-owner: "team:payments-oncall"
x-fde-skill: incident-triage
---

# Incident — Refund API 5xx Spike

## Executive Verdict
Refund API 5xx error rate spiked from 0.1% to 42% at 02:04 UTC and was mitigated at 02:51 UTC (47 min duration) by disabling the `finops-recon` cron job under Incident Commander (`team:payments-oncall`) authorization `[confirmed]`[^apm-err]. No code rollback was required; deployed SHA `a3f9c1` had been running unchanged for 38 hours `[confirmed]`[^deploy-log]. Permanent query-plan fix and alerting gaps are queued for `safe-change` and `observability-gap` *(fde-operate)*.

## Causal Chain
```mermaid
flowchart LR
  A["02:00 UTC: finops-recon starts"] --> B["Full table scan on refunds (plan drift)"]
  B --> C["Shared DB pool 100% saturated (02:04 UTC)"]
  C --> D["payments-api refund requests time out (503)"]
  E["02:51 UTC: Recon paused (authorized)"] -.-> C
```

## Impact & Deployed State
| Field | Value | Confidence |
|---|---|---|
| Symptom | `POST /api/refunds` returning HTTP 503 (`pool_acquire_timeout`) | `[confirmed]`[^apm-err] |
| Affected scope | All EU/US tenants (~1,420 failed refund attempts) | `[confirmed]`[^apm-err] |
| Start / Mitigated | 02:04 UTC → 02:51 UTC (47 min); baseline verified 03:05 UTC | `[confirmed]`[^apm-err] |
| Deployed revision | `payments-api@a3f9c1` (no deploy in last 38h) | `[confirmed]`[^deploy-log] |

## Timeline
| Time (UTC) | Mode | Event | Evidence |
|---|---|---|---|
| 02:04 | Alert | `refund_5xx_high` paged `team:payments-oncall` | `[confirmed]`[^apm-err] |
| 02:18 | Diagnose | Verified deployed SHA `a3f9c1` unchanged; ruled out recent deploy/IAM/DNS | `[confirmed]`[^deploy-log] |
| 02:31 | Diagnose | Correlated onset with 02:00 `finops-recon` cron and 100/100 DB connections | `[confirmed]`[^apm-err] |
| 02:51 | Mitigate | Incident Commander authorized pausing `finops-recon`; no one-way-door data risk | `[confirmed]` |
| 03:05 | Verify | Error rate 0.08%, pool utilization 18%, p95 0.62s | `[confirmed]`[^apm-err] |

## Evidence & Ruled Out
- **Observed evidence:** First error at `02:04:11Z` (`DbPoolExhausted` in `RefundRepository.java:88`, correlation ID `req-99a2f`); `pg_stat_activity` showed 94/100 connections held by `finops-recon` `[confirmed]`[^apm-err].
- **Ruled out:** Recent deploy (`a3f9c1` deployed 38h prior `[confirmed]`[^deploy-log]); FX vendor outage (FX health 200 OK, p95 140ms `[confirmed]`); TLS cert expiry (valid 112d `[confirmed]`).

## What Made Diagnosis Hard & Follow-ups
| # | Action | Route | Owner |
|---|---|---|---|
| 1 | Add DB pool saturation alert + recon job isolation | `observability-gap` *(fde-operate)* | `team:platform-sre` |
| 2 | Run blameless RCA on `refunds` query-plan drift | `post-incident-review` *(fde-operate)* | `team:payments-eng` |
| 3 | Add missing index and dedicated read-replica pool | `safe-change` | `team:payments-eng` |

## Gaps and unknowns
- Root cause of sudden query-plan flip on `refunds` (autovacuum stats vs row-count threshold) is `[unverified]` — owner `team:dba` to inspect `EXPLAIN` history during `post-incident-review`.

## Related concepts
- System map: [02-system-map.md](/02-system-map.md)
- Status updates during outage: `stakeholder-brief`

[^apm-err]: Payments API APM Metrics (2026-03-14 01:55–03:15 UTC).
[^deploy-log]: Production Deployment History (`payments-api@a3f9c1`).
```

## Common traps

- **Diagnosing while customers bleed, or failing to announce mode.** Say **MITIGATING** or **DIAGNOSING** aloud.
- **Checking `git log` without checking what is deployed.** Always diff against the live deployed SHA/tag first.
- **Rolling back blindly onto a one-way-door schema/data change.** Verify backward compatibility before reverting.
- **Executing live production mitigations without authorization.** Propose, get IC/authority sign-off, then act and verify metrics.
- **Reading the loudest cascade error instead of the first error at onset, or forgetting to record what you ruled out.**
