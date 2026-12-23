---
name: post-incident-review
description: "Produce a blameless 48-hour post-incident review and redacted customer-facing Reason for Outage (RFO) draft with an exact UTC timeline, quantified impact, systemic contributing factors, and owned CAPA items. Use after a production incident is resolved or stabilized to capture lessons and customer comms. Not for active outage containment (incident-triage), implementing telemetry fixes (observability-gap), or CI build failures (ci-forensics)."
---

# Post-incident review

Turning a resolved outage into systemic resilience and an honest, redacted customer RFO within 48 hours.

## Why this exists

Memory decays fast after an outage. Without a disciplined review within 48 hours, teams settle for "human error," miss why detection and rollback took so long, and ship vague customer apologies that erode trust or leak internal details.

This skill produces a **dual-register artifact**: a candid internal technical postmortem for engineering and a strictly redacted customer-facing Reason for Outage (RFO) draft held for explicit approval before sending.

## When this applies

- Within 48 hours after any customer-impacting, SLA-relevant, or high-severity incident is resolved
- A customer, sponsor, or leadership requests a formal Reason for Outage (RFO) or RCA
- A near-miss revealed dangerous detection, containment, or guardrail gaps

## When it doesn't

- The incident is still active — stabilize first with `incident-triage` *(if `fde-core` is installed)*
- Implementing the missing alerts, traces, or logs — use `observability-gap`
- Diagnosing a flaky or broken build pipeline — use `ci-forensics`

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/incidents/<date>-<slug>.md` *(optional)* — triage notes from `incident-triage` *(if `fde-core` is installed)*
- Primary evidence: UTC alert/paging logs, deploy/config audit logs, metric snapshots, and incident ticket/channel timestamps

## Procedure

### 1. Reconstruct an exact UTC timeline from primary evidence

Freeze ephemeral evidence within the first few hours (short-retention logs, pod crash dumps, alert snapshots, deploy diffs, and incident channel exports) before retention windows roll off. Convert every timestamp to **ISO-8601 UTC** (`YYYY-MM-DDTHH:MM:SSZ`). Anchor on machine-generated logs (deploy SHA, alert fire, traffic drop, rollback start, metric recovery) rather than chat recollection. Reconcile clock skew explicitly and tag unconfirmed times `[inferred]` or `[unverified]`.

### 2. Quantify customer and SLA impact

Measure—never eyeball—five numbers:
- **Blast radius:** affected tenants, users, regions, or workflows (count and % of total)
- **Transaction impact:** failed, delayed, or duplicated operations—and whether any data was lost or needs backfill
- **Durations:** Time to Detect (**TTD**), Time to Mitigate (**TTM**), Time to Full Recovery (**TTR**)
- **SLO / SLA impact:** error budget consumed and whether contractual SLA credits or notification clauses triggered

### 3. Analyze systemic contributing factors (blameless)

Reject "human error" or "engineer forgot X" as a root cause—ask *how the system made the failure easy and slow to catch*. Analyze across three independent axes:
- **Detection:** Why did TTD take N minutes? (Missing SLI burn alert, silent DLQ, no synthetic check?)
- **Mitigation:** What slowed rollback or containment? (Missing feature flag, unclear decider, slow deploy, unverified runbook?)
- **Prevention:** Why could the bad state reach production? (Missing CI/schema gate, coupled blast radius, untested failure mode, unvalidated config?)

### 4. Produce dual-register output (Internal Postmortem + Redacted Customer RFO Draft)

Keep both registers clearly separated in the same artifact so facts stay reconciled while external exposure is strictly controlled:
- **Internal Technical Postmortem:** exact commits, services, config keys, dashboards, and team-role owners (`team:<role>`). Still no individual blame or personal PII.
- **Customer-Facing RFO Draft:** plain-language summary, exact UTC impact window, verified customer impact, sanitized mechanism, concrete customer-visible preventive commitments, and support contact. **Mark explicitly as `DRAFT — DO NOT SEND WITHOUT EXPLICIT AUTHORIZATION`.**

| Never include in Customer RFO | Replace with |
|---|---|
| Internal hostnames, IPs, cluster/repo names, stack traces | Generic subsystem name ("asynchronous refund processor") |
| Individual employee names, Slack quotes, or blame | Role/team accountability ("our engineering team") |
| Unverified theories or unapproved third-party/vendor blame | Confirmed mechanism only, or "under joint investigation" |
| Aspirational promises without dates | Owned, dated preventive commitments tied to CAPA IDs |

### 5. Create owned, dated, verifiable CAPA items

Every contributing factor needs a Corrective and Preventive Action (**CAPA**) with priority (`P0`/`P1`/`P2`), owner (`team:<role>`), due date, and a concrete verification criterion ("alert fired in staging," "CI check blocks bad config"). Route detection CAPAs to `observability-gap` and code/guardrail CAPAs to `safe-change` *(if `fde-core` is installed)*.

**Stop** when the UTC timeline, quantified impact, three-axis systemic analysis, owned/verifiable CAPA table, and clearly separated redacted RFO draft are written to `<workspace>/incidents/<date>-<slug>-postmortem.md`. Never transmit the RFO or file external tickets without explicit user authorization.

## Output

Write `<workspace>/incidents/<date>-<slug>-postmortem.md` (`type: Incident Record`):

````markdown
---
type: Incident Record
title: Post-Incident Review & RFO — Refund Worker Stall (2026-04-10)
description: Blameless 48-hour postmortem, systemic contributing factors, owned CAPAs, and redacted customer RFO draft for the refund stall.
tags: [incident, postmortem, rfo, capa]
status: draft
generated:
  by: fde-skills/post-incident-review
  at: "2026-04-11T16:00:00Z"
sources:
  - id: pager
    resource: "alerts://prod/inc-2026-04-10-refund"
    title: "Alerting & paging UTC log"
  - id: deploy-log
    resource: "ci://payments-deploy/run-8821"
    title: "Production deploy & rollback audit trail"
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-svc@c81a4f0
x-fde-confidence: "UTC timeline and 1,420 affected refunds [confirmed] from logs; SLA credit eligibility [unverified] pending Legal review."
x-fde-owner: "team:payments-sre"
x-fde-skill: post-incident-review
---

# Post-Incident Review — Refund Worker Stall (2026-04-10)

**Executive verdict:** On 2026-04-10, a strict currency enum parser in release `c81a4f0` caused **1,420 EUR refunds across 18 tenants** to stall in a dead-letter queue for **64 minutes** (TTD 38m, TTM 14m, TTR 64m) `[confirmed]`[^deploy-log]. Zero funds were lost; all queued refunds replayed cleanly after rollback, and four owned CAPAs close the schema-validation and DLQ-detection gaps.

```mermaid
flowchart LR
  T0["13:02Z Deploy c81a4f0"] --> T1["13:04Z EUR msgs hit DLQ"] --> T2["13:40Z Customer ticket (TTD 38m)"] --> T3["13:54Z Rollback done (TTM 14m)"] --> T4["14:06Z DLQ replayed (TTR 64m)"]
```

## Part A — Internal Technical Postmortem

### Quantified impact
| Metric | Value | Evidence |
|---|---|---|
| Impact window (UTC) | `2026-04-10T13:04:00Z` – `14:06:00Z` (62m) | `[confirmed]`[^deploy-log] |
| Blast radius | 18 of 240 tenants (7.5%); 1,420 delayed EUR refunds | `[confirmed]`[^pager] |
| Data integrity / SLA | Zero data loss; 30d SLO budget burned: 18% (no SLA breach) | `[inferred]` |

### UTC timeline
| UTC Time | Event | Source |
|---|---|---|
| `13:02:11Z` | Deploy `c81a4f0` promoted to 100% (skipped EUR smoke) | `[confirmed]`[^deploy-log] |
| `13:04:05Z` | First EUR refund fails strict enum check → routed to DLQ | `[confirmed]`[^pager] |
| `13:40:00Z` | Support escalates customer ticket; incident declared | `[confirmed]`[^pager] |
| `13:54:20Z` | Rollback to `9c4e12b` completes; new EUR refunds succeed | `[confirmed]`[^deploy-log] |
| `14:06:10Z` | Backfill replay of 1,420 DLQ messages finishes and reconciles | `[confirmed]`[^deploy-log] |

### Systemic contributing factors (blameless)
- **Detection:** No alert on `refund_dlq_messages_total` or `oldest_msg_age_seconds`; HTTP 200 intake masked worker failure `[confirmed]`[^pager].
- **Mitigation:** Replay script required manual flag editing and lacked a rehearsed runbook `[confirmed]`.
- **Prevention:** Canary smoke tested GBP only; CI lacked contract fixture covering EUR payloads `[confirmed]`.

### CAPA register
| ID | Priority | Action | Route | Owner | Due | Verification Criterion |
|---|---|---|---|---|---|---|
| CAPA-1 | P0 | Add DLQ non-zero & oldest-age alerts | `observability-gap` | `team:payments-sre` | 2026-04-15 | Alert fires on synthetic staging poison msg |
| CAPA-2 | P0 | Handle unknown/EUR currency safely + fixture | `safe-change` | `team:payments-core` | 2026-04-16 | CI contract suite passes EUR + unknown enum |
| CAPA-3 | P1 | Add multi-currency synthetic smoke to deploy watch | `post-deploy-watch` | `team:payments-sre` | 2026-04-18 | Smoke verified in next staging rollout |

## Part B — Customer-Facing RFO Draft

> **STATUS: DRAFT — DO NOT SEND WITHOUT EXPLICIT AUTHORIZATION** (requires release/account lead review).

- **Summary:** Between `13:04 UTC` and `14:06 UTC` on April 10, 2026, EUR refund processing was delayed for 18 enterprise accounts following a software update. All delayed refunds were automatically reprocessed upon restoration with no data loss or duplicate charges.
- **Root mechanism:** A validation update rejected valid EUR settlement messages in an asynchronous processing queue; once identified, we rolled back the update within 14 minutes and replayed all queued transactions.
- **Preventive commitments:** (1) Automated alerting on asynchronous processing delays and dead-letter queues (by April 15); (2) expanded automated multi-currency release validation (by April 16); (3) automated multi-currency canary verification before full rollout (by April 18).

## Gaps and unknowns
- Contractual SLA credit notice requirement for >60m partial degradation is `[unverified]` — owner: `team:legal-ops`.

## Related concepts
- [Observability gaps](/07c-observability.md)
- [Post-deploy watch](/runbooks/deploy-refunds.md)
````

## Common traps

- **Stopping at "human error."** Blaming an operator hides the missing alert, guardrail, or rehearsal that guarantees recurrence.
- **Leaking internal details in the customer RFO.** Never expose internal hostnames, stack traces, employee names, or unverified vendor blame in Part B.
- **Sending the RFO without explicit authorization.** Always keep Part B clearly marked as a draft until approved.
- **Unverifiable CAPAs.** "Be more careful" or "improve monitoring" never closes; every CAPA requires a team owner, date, and testable proof of completion.
