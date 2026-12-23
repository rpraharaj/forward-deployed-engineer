---
name: nfr-baseline
description: "Establish measured current baselines and testable non-functional requirements covering latency, scale, availability, data sensitivity, compliance, observability, and extended categories before build starts. Use before designing or building user-facing, load-bearing, or regulated changes when the spec lacks performance, security, or operability targets. Not for measuring post-build compliance (nfr-validation) or pre-build threat modeling (security-architecture-review)."
---

# NFR baseline

Making unwritten requirements measurable before they become launch blockers.

## Why this exists

Non-functional requirements follow a predictable failure pattern: nobody states them, everyone assumes them, and they surface two days before go-live — a three-week security review, an unmeasured latency target, or an audit trail the schema cannot produce.

Two rules prevent this: **measure today's baseline first** (a target without a baseline is guesswork), and **write every NFR as a testable condition** ("Refund p95 < 1.0s at 50 req/s", never "should be fast").

## When this applies / when it doesn't

Use before building anything user-facing, load-bearing, or touching personal data, money, auth, or an audit trail; or when a design decision depends on scale, cost, or compliance.

Skip for throwaway spikes, trivial internal tooling with no load/sensitivity/availability need, or changes whose existing NFRs are documented and unaffected.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/03-requirements.md` — functional scope
- `<workspace>/02-system-map.md` — components, stores, and exposure
- Monitoring/APM/warehouse access where available for current baselines

## Procedure

### 1. Measure the current baseline first

Collect today's numbers cheapest-first: APM dashboards, log-derived timings, database query stats, or a bounded measurement you run yourself. Record value, source, and observation window.

If nothing is measurable, record the missing baseline as an `[unverified]` gap — never invent today's number. Propose how to instrument it: use `observability-gap` *(fde-operate)* in pre-release mode if installed, or log the instrumentation owner here.

### 2. Sweep core and extended NFR categories

Review every core category below, then check `references/nfr-categories.md` (accessibility/WCAG, i18n/l10n, FinOps & LLM unit economics, OSS license/SBOM/CVE SLAs, DR/BCP/backup-restore, eventual-consistency budgets). Spend five minutes confirming non-applicable categories so none hide as late blockers:

- **Performance:** percentile latency (p95/p99, never mean) at stated peak load; batch completion deadlines.
- **Scale & growth:** current volume, projected horizon, and where the design breaks.
- **Availability & DR:** written SLA, graceful degradation when each dependency fails, RPO/RTO.
- **Data sensitivity:** field classification (personal/financial/health), transit/rest encryption, retention/erasure, cross-border residency.
- **Audit & compliance:** who/what/when/before-after logging, retention, tamper-evidence, existing regulatory scope (SOX/PCI/HIPAA/GDPR).
- **Observability:** failure metric, alert destination, and **silent-failure analysis** (what breaks without paging anyone).
- **Operability:** owning on-call team, manual override/kill-switch, runtime config/feature flags.

### 3. Write each NFR as a testable statement

Every applicable NFR needs a **metric, target, and condition**:

| Unusable | Testable |
|---|---|
| "Should be fast" | "Refund p95 < 1.0s at 50 req/s sustained over 30 min" |
| "Must be secure" | "Zero PII fields in app logs; verified by automated log scan" |
| "Degrade gracefully" | "With FX service down, original-currency refunds still return 200" |

Apply the check: **could another engineer test this and get the same pass/fail answer?**

### 4. Identify requirement holders and long lead times

Sponsors rarely own NFRs — security owns classification, compliance owns retention, SRE/DBA owns availability and schema review. Use `ownership-map` to name the role holding each NFR and capture **review lead times now**, feeding them directly into `change-control-navigation` and `delivery-plan`.

### 5. Separate Must from Should

For each row, ask: **what happens if we miss this at go-live?** Mark **must** (release blocker / regulatory control) vs **should** (preference / tradable), and name the decision-maker.

### 6. Hand off to downstream gates

Route these targets explicitly: pre-build threat/ARB review (`security-architecture-review`), test-data volume/masking needs (`test-data-strategy`), runtime verification (`nfr-validation`), pre-release data-handling check (`security-compliance-check`), and governance scheduling (`change-control-navigation`, `delivery-plan`).

**Stop** when every core and applicable extended category has either a testable requirement row (with holder, must/should, and baseline or baseline gap) or a one-line "Not applicable" rationale, and all long-lead reviews are logged. Do not write essays on excluded categories.

## Output template

Write to `<workspace>/03b-nfrs.md`:

```markdown
---
type: Specification
title: Non-Functional Requirements — Multi-Currency Refunds
description: Measured baselines, testable NFRs, silent-failure analysis, and review lead times for multi-currency refunds.
tags: [nfr, baseline, performance, compliance, observability]
status: draft
generated:
  by: fde-skills/nfr-baseline
  at: "2026-03-14T11:00:00Z"
sources:
  - id: reqs
    resource: /03-requirements.md
    title: Requirements Specification
  - id: sys-map
    resource: /02-system-map.md
    title: System Map
  - id: apm-30d
    resource: "APM dashboard: payments-api (30-day rolling window)"
    title: Payments API 30-Day Baseline
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Latency and volume baselines [confirmed] via APM/warehouse; FX degradation target and security classification [unverified] pending holder sign-off."
x-fde-owner: "team:payments-sre"
x-fde-skill: nfr-baseline
---

# Non-Functional Requirements — Multi-Currency Refunds

## Executive Verdict
Current refund latency (p95 0.70s at 3k/h peak) leaves 300ms of headroom under the 1.0s target `[confirmed]`[^apm-30d]. Two long-lead gates drive the schedule: a 3-week Security classification review and a 10-day DBA schema review (feed immediately into `delivery-plan` and `change-control-navigation`). The highest operational risk is silent currency mismatch, currently undetectable until month-end reconciliation.

## Measured Baselines
| Aspect | Current Value | Source | Window | Confidence |
|---|---|---|---|---|
| Refund p95 / p99 | 0.70s / 1.45s | APM dashboard | 30 days | `[confirmed]`[^apm-30d] |
| Refund volume | 40k/day (peak 3k/h) | Warehouse `agg_refunds_90d` | 90 days | `[confirmed]` |
| PII in app logs | 0 matches on field regex | Redacted 7-day log sample | 7 days | `[inferred]` |

## Requirements
| ID | Category | Testable Requirement | Priority | Holder | Status |
|---|---|---|---|---|---|
| N1 | Performance | Refund p95 < 1.0s at 50 req/s sustained (30 min) | Must | `team:platform-sre` | Confirmed 2026-03-14 |
| N2 | Data sensitivity | `currency` classified non-PII; no residency expansion | Must | `team:security-arch` | Pending review |
| N3 | Audit | Every refund logs actor, timestamp, before/after amount; 7y retention | Must | `team:compliance` | Existing control |
| N4 | Observability | Refund currency errors page `team:payments-oncall` within 5 min | Should | `team:payments-sre` | Draft |
| N5 | Degradation | FX service down → original-currency refunds still return HTTP 200 | Must | `team:product-payments` | Pending confirmation |
| N6 | Supply chain | Zero Critical/High CVEs and approved OSS licenses on release digest | Must | `team:appsec` | CI gate |

## Long-Lead Involvement & Downstream Handoffs
| Holder | Gate / Review | Lead Time | Requested | Downstream Skill |
|---|---|---|---|---|
| `team:security-arch` | Data classification & ARB | 3 weeks | 2026-03-12 | `security-architecture-review`, `security-compliance-check` |
| `team:dba` | Additive migration & `EXPLAIN` review | 2–10 days | Not yet | `change-control-navigation`, `delivery-plan` |
| `team:platform-sre` | Staging load & fault-injection slot | 5 days | Not yet | `nfr-validation` |

## Silent-Failure Analysis
- **Wrong refund currency persisted:** Currently no schema constraint or real-time metric compares `refund.currency` to `order.currency`; corruption would go undetected until month-end finance recon (up to 30 days) `[confirmed: RefundService.java:88]`.

## Not Applicable (Swept)
- **WCAG/a11y:** Backend API change only; no UI surfaces modified.
- **LLM unit economics:** No model inference in refund path.

## Gaps and unknowns
- Current production FX gateway p99 latency and timeout budget are `[unverified]` — owner `team:platform-sre` to pull 30-day FX APM stats before `nfr-validation`.
- DR restore time (RTO) for `payments-db` last tested >14 months ago `[unverified]` — owner `team:dba` to confirm current rehearsal record.

## Related concepts
- Requirements: [03-requirements.md](/03-requirements.md)
- System map: [02-system-map.md](/02-system-map.md)
- Downstream: `security-architecture-review`, `nfr-validation`, `security-compliance-check`, `change-control-navigation`, `delivery-plan`

[^apm-30d]: Payments API APM 30-day rolling dashboard (2026-02-12 to 2026-03-14).
```

## Common traps

- **Setting targets without measuring today's baseline** or using averages instead of p95/p99 percentiles.
- **Skipping extended categories (`references/nfr-categories.md`)** and discovering an OSS license, FinOps cap, or WCAG blocker at go-live.
- **Missing review lead times** — a 3-week security review discovered at release is a 3-week slip.
- **Omitting silent-failure analysis** or failing to pass NFR rows into `nfr-validation` and `07-verification.md`.
