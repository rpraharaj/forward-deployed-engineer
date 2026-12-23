---
name: adoption-plan
description: "Produce a structured end-user adoption plan covering affected roles, a 4-category barrier rubric, shadow-Excel fallback detection, bounded pilot design, business fallback, and eligible-denominator usage readouts. Use when a live tool is underused, users stick to spreadsheets or old workarounds, or rollout changes daily work. Not for technical team ops training (enablement-handoff), code deployment (deploy-runbook), or active outages (incident-triage)."
---

# Adoption plan

Make the new workflow usable in the work people actually do.

## Why this exists

Shipping working software does not change daily business work. A technically sound tool frequently sits unused because end users lack a permission, face double-entry into a legacy ERP, are measured on a KPI that penalizes the new flow, or silently export CSVs into a **shadow Excel workbook** they trust more than the new screen. Labeling those failures a "training problem" wastes weeks on workshops that never fix the barrier. This skill observes real tasks, classifies barriers accurately, runs a bounded pilot with a safe business fallback, and measures completed eligible work — never raw logins.

## When this applies / when it doesn't

**Applies:** End-user transition to a changed business workflow; rollout with unclear process ownership; evidence that intended users avoid a delivered solution or keep an old workaround alive.
**Does not apply:** Technical team capability transfer to operate/extend the system (`enablement-handoff`); code deployment procedures (`deploy-runbook`); post-release system telemetry (`post-deploy-watch`); active production defects harming users (`incident-triage`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Follow their privacy rules (role aliases, no unapproved PII).

- `<workspace>/discovery/workflow-*.md` — current-state human tasks and handoffs (if present)
- `<workspace>/03-requirements.md` — agreed target behavior and user roles
- `<workspace>/outcomes/<initiative>.md` — baseline business metrics and target outcomes (if present)
- `<workspace>/07-verification.md` — technical readiness and known functional limitations

Missing usage data or user access is a gap to investigate (`[unverified]`). Never infer user resistance from low login counts alone.

## Procedure

### 1. Map who must do what differently

Segment user groups by task, access rights, support needs, and operational constraints (including upstream/downstream roles affected indirectly via handoffs). Record old action, new action, concrete benefit to *that* role, and the accountable **process owner**. Confirm who can authorize process changes versus compliance/control owners; adoption planning never bypasses mandatory controls or removes a required fallback.

### 2. Observe real tasks and classify barriers (4-category rubric)

Have representative users attempt a real task with approved synthetic or permitted examples while you watch. Explicitly check for **shadow-Excel / side-channel fallbacks** (CSV exports, private spreadsheets, email trackers, or copy-paste into legacy tools) — these signal missing fields, broken reconciliation, or distrust in outputs.

Classify every observed friction into one of four categories before proposing an action:

| Category | Signals | Right response |
|---|---|---|
| **Product defect** | Crashes, wrong calculations, missing required fields, unusable latency/UX | Route to engineering delivery (`safe-change` / backlog); never train around bugs |
| **Access / data** | Missing RBAC role, stale reference data, unlinked tenant/account records | Route to `access-and-onboarding` or data fix before widening pilot |
| **Process / incentive** | Duplicate entry in legacy system, KPI penalizes new path, unapproved SOP | Resolve with process owner or escalate via `escalation-and-renegotiation` |
| **Knowledge** | Working, accessible workflow; user simply unaware of steps or edge rules | Targeted role-specific job aid or 15-minute live walkthrough |

Tag every barrier `[confirmed]` (directly observed in a task), `[inferred]` (deduced from support tickets/exports), or `[unverified]` (reported secondhand, not yet observed).

### 3. Design a bounded pilot and business fallback

Define: eligible user cohort and task scope, start/end dates, process owner, support contact, **entry criteria** (blocking product/access barriers cleared), **success thresholds** (completion + quality), and **stop/fallback triggers**. Account for double-work during parallel run and define how results reconcile before widening.

**Old-workflow retirement:** Never retire a legacy workflow merely because training ran. Record who authorizes retirement, what objective evidence they need, and how users execute **business fallback** (distinct from software rollback) if the new path fails.

### 4. Make support and communication concrete

Prepare concise role-specific task guides, known limitations, escalation contacts, and support capacity for the pilot window. Link authoritative runbooks rather than duplicating them. Draft announcements and invitations only — send only after explicit user authorization. Run `enablement-handoff` in parallel if the technical support team also needs capability transfer.

### 5. Measure successful use with an eligible denominator

Track aggregate workflow metrics (never covert individual surveillance): **eligible tasks**, **attempted**, **completed without rework**, **exceptions**, and **fallback / shadow-Excel usage**. Pair usage with quality and business outcomes (`outcomes/<initiative>.md`). Keep observed readouts separate from targets.

**Stop** when role mapping, 4-category barriers (with confidence tags), pilot entry/exit/fallback terms, support plan, eligible-denominator measures, and the next review date are written. If no pilot has run yet, leave readouts pending — never report planned adoption as achieved.

## Output template

Write to `<workspace>/adoption/<initiative>.md`:

````markdown
---
type: Stakeholder Brief
title: Adoption plan — <initiative>
description: End-user transition plan, observed barriers, bounded pilot, business fallback, and adoption readouts.
tags: [adoption, rollout, pilot]
status: draft
generated:
  by: fde-skills/adoption-plan
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: workflow
    resource: /discovery/workflow-refunds.md
    title: Current-state refund workflow observation
  - id: reqs
    resource: /03-requirements.md
    title: Requirements specification
  - id: outcomes
    resource: /outcomes/multi-currency-refunds.md
    title: Outcome measurement baseline
  - id: verif
    resource: /07-verification.md
    title: Verification record
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "2 barriers confirmed via live task observation; shadow-Excel frequency inferred from weekly export counts; pilot metrics pending"
x-fde-owner: "team:operations-lead"
x-fde-skill: adoption-plan
---

# Adoption plan — <initiative>

## Executive verdict
Pilot readiness is **conditional** `[confirmed]`[^verif]: core refund workflow passes technical checks, but live observation with `team:billing-ops` exposed one access barrier and a shadow-Excel FX check used on ~35% of cases `[inferred]`[^workflow]. Do not retire the legacy spreadsheet until the FX rate source is surfaced in the UI and two clean pilot weeks complete.

## People and process
| User group | Task | Old action -> New action | Process owner | Constraint |
|---|---|---|---|---|
| Billing Ops (`team:billing-ops`) | Multi-currency refund | Email FX desk + Excel calc -> In-app refund form | Operations Lead (`team:operations-lead`) | Peak close days (last 2 biz days/month) |
| FinOps Reconciliation (`team:finops`) | Daily ledger tie-out | Manual CSV merge -> Automated settlement export | FinOps Lead (`team:finops`) | SOX sign-off required to retire old macro |

## Barriers (4-category rubric)
| Source / Window | Observed barrier | Category | Confidence | Action | Owner |
|---|---|---|---|---|---|
| 2026-03-10 live task | 3 of 5 specialists lacked `refund:fx-approve` RBAC role | Access / data | `[confirmed]`[^workflow] | Grant via `00b-access.md` before pilot day 1 | Platform Lead (`team:platform`) |
| 2026-03-10 live task | Specialists export to shadow Excel to verify FX rounding | Product defect | `[confirmed]`[^workflow] | Display applied FX rate + timestamp on confirmation modal | Eng Lead (`team:payments-eng`) |
| 2026-03-11 ops review | Monthly SLA counts "manual overrides" negatively | Process / incentive | `[inferred]` | Update SLA rubric for pilot cohort | Operations Lead (`team:operations-lead`) |
| 2026-03-11 ops review | New partial-refund split flow unfamiliar to night shift | Knowledge | `[unverified]` | 1-page job aid + 15m live walkthrough | FDE + Shift Lead (`team:billing-ops`) |

## Bounded pilot & business fallback
- **Cohort & window:** 6 specialists in EMEA `team:billing-ops`, EUR/GBP refunds < \$5,000; 2026-03-18 to 2026-04-01.
- **Entry criteria:** `refund:fx-approve` RBAC granted and verified; FX rate display shipped (`07-verification.md`).
- **Success criteria:** >= 85% of eligible tasks completed in-app without rework; shadow-Excel fallback <= 5%; ledger tie-out variance = 0 (`outcomes/multi-currency-refunds.md`).
- **Stop / business fallback:** If settlement variance > 0 or > 20% exceptions in 48h, Operations Lead (`team:operations-lead`) pauses pilot and reverts cohort to legacy ticket + FX desk queue; FinOps reconciles open batch before resuming.
- **Old-workflow retirement:** Authorized jointly by Operations Lead (`team:operations-lead`) and FinOps Lead (`team:finops`) after 2 consecutive clean pilot weeks.

## Support and communication
| Need | Guidance / Contact | Capacity | Owner | State |
|---|---|---|---|---|
| Pilot office hours | `#refunds-pilot` + 1-page task card | 2h/day during week 1 | FDE + `team:payments-eng` | Drafted (send pending auth) |
| Escalation path | P1/data mismatch -> On-call (`team:payments-eng`) | 30m response SLA | Eng Lead (`team:payments-eng`) | Confirmed |

## Adoption readouts
| Window | Eligible / Attempted / Completed | Rework / Exceptions / Shadow-Excel | Limits | Decision & Owner |
|---|---|---|---|---|
| 2026-03-18 – 2026-04-01 | *Pending pilot execution* | *Pending* | Cohort excludes > \$5k | Review 2026-04-02 (`team:operations-lead`) |

## Gaps and unknowns
- Night-shift workflow edge cases are `[unverified]` until observed on 2026-03-16 — owner: Shift Lead (`team:billing-ops`).
- Exact count of legacy Excel macros downstream of `team:finops` is `[unverified]` — owner: FinOps Lead (`team:finops`).

## Related concepts
- [Requirements specification](/03-requirements.md)
- [Verification record](/07-verification.md)
- [Outcome baseline](/outcomes/multi-currency-refunds.md)
- [Enablement handoff](/09b-enablement.md)
````

## Common traps

- **Calling logins or training attendance adoption** instead of measuring completed eligible tasks and rework.
- **Missing shadow-Excel fallbacks** — users smiling in a demo while keeping their real work in a side spreadsheet.
- **Training users to work around a product defect or missing permission** instead of fixing the barrier first.
- **Retiring the old workflow without exit criteria or a business fallback owner.**
