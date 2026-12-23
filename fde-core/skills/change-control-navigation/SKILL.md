---
name: change-control-navigation
description: "Map an organization's production change gates, automated compliance checks (SAST/SCA/SBOM, CMDB CI), submission deadlines, freeze windows, segregation of duties, and backwards release schedule. Use early when work will ship to production, when a CAB or freeze constrains delivery, or when completed code cannot deploy. Not for executing a live incident change (incident-triage), writing deploy steps (deploy-runbook), or final go/no-go evidence (release-readiness)."
---

# Change control navigation

The process between "it works" and "it's live."

## Why this exists

In enterprise organizations, "code complete" and "deployable" are separated by change advisory boards (CABs), automated compliance gates, release calendars, freeze windows, and segregation of duties (where the author cannot deploy). These gates have **hard lead times** that only work when discovered early: finishing on Monday for a fortnightly board requiring ten working days' notice misses the month. Spending one hour mapping the process upfront feeds real deadlines into `delivery-plan` and prevents self-inflicted launch slips.

## When this applies / when it doesn't

**Applies:** Any engagement reaching production; a CAB, stage gate, or release calendar constrains the plan; work is technically complete and blocked from shipping; feeding real deadlines into `delivery-plan`.
**Does not apply:** Nothing reaches production; a verified continuous-delivery pipeline with automated compliance gates (confirm rather than assume); active incident execution (follow the pre-recorded emergency path in `incident-triage` — discovering that path beforehand belongs here).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Read `../_shared/comms-register.md` before drafting submissions or escalation messages.

- `<workspace>/00-engagement.md` — target timeline and compliance regime
- `<workspace>/02b-ownership.md` — who holds each release and security gate
- Pair with `security-compliance-check` when regulatory, privacy, or security sign-offs gate the release.

## Procedure

### 1. Discover which gates apply (ask first, infer if blocked)

Ask a release manager or delivery lead directly (or use a `knowledge-interview` slot). If nobody is immediately available, **do not stall** — build an `[inferred]` first draft from the repo's CI deploy jobs, `CODEOWNERS`, branch protection rules, the last production release PR + linked change ticket, and ServiceNow/Jira templates, then verify.

Confirm specifically:
- Required gates, CAB cadence, and hard submission deadlines
- **Automated compliance gates:** SAST/SCA/secret scans, SBOM generation, signed artifacts, **CMDB Configuration Item (CI)** linkage, and **parent/child change tickets** for multi-team coordinated releases
- Upcoming freeze windows and fixed deployment slots
- **Segregation of duties (SoD):** whether the author may deploy, and who executes
- **Pre-approved standard-change path** (low-risk repeatable changes that skip CAB — almost nobody asks, and qualifying legitimately removes weeks)
- **Emergency change path:** criteria, authorizer, and retrospective CAB window

### 2. Collect the exact evidence format and a past winner

Gates consistently ask: what changes in plain language, blast radius, test/scan evidence, rehearsed rollback, residual risk, and technical/security sign-off (`release-readiness` + `security-compliance-check` supply this). Ask for a **recent approved change ticket** as a template so your submission matches house expectations on the first try.

### 3. Build the backwards schedule (with a 48h peer dry-run)

Work backwards from the target release window, subtracting every gate lead time and inserting a **48-hour pre-submission peer dry-run** with a release engineer or peer reviewer to catch missing CMDB CIs, broken links, or incomplete rollback evidence before the hard CAB cutoff.

The resulting **code-complete date** is often 2–3 weeks before launch; feed it directly into `delivery-plan`.

### 4. Map freeze windows and classify honestly

Check quarter/year-end, peak trading, holiday coverage, and major platform freezes; tag every gate and freeze date `[confirmed]` (verified with release manager/calendar), `[inferred]` (from past tickets), or `[unverified]`.

Use `blast-radius` evidence to argue legitimately for a standard/low-risk classification where earned. **Never understate risk to bypass a board** — it works once and destroys trust permanently.

### 5. Confirm SoD deployer availability and stop

If the author cannot deploy, confirm the named deployer role's availability for the target window and schedule a runbook walkthrough (`deploy-runbook`).

**Stop** when every gate (manual and automated), freeze window, backwards milestone (including the 48h peer dry-run), SoD deployer, standard-change eligibility, and emergency path are recorded with confidence tags and gaps flagged.

## Output template

Write to `<workspace>/08b-change-control.md`:

````markdown
---
type: Verification Record
title: Change control — <engagement>
description: Production change gates, automated compliance checks, freezes, SoD, and backwards release schedule.
tags: [change-control, cab, compliance, release]
status: draft
generated:
  by: fde-skills/change-control-navigation
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: rm-sync
    resource: "Release Manager interview (2026-03-05) + ServiceNow CHG0041892"
    title: Approved reference change ticket and cadence notes
  - id: ci-cfg
    resource: ".github/workflows/prod-deploy.yml"
    title: Production deploy workflow
  - id: sec-chk
    resource: ./07-verification.md
    title: Verification and compliance evidence
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "CAB cadence and CI gates confirmed via CHG0041892 and workflow; Q2 freeze dates unverified pending calendar export"
x-fde-owner: "team:release-mgmt"
x-fde-skill: change-control-navigation
---

# Change control — <engagement>

## Executive verdict
Target release **2026-04-16** requires **code complete by 2026-03-27** `[confirmed]`[^rm-sync] because fortnightly CAB requires submission 10 working days ahead and SoD prohibits author self-deploy. Pursuing standard-change reclassification after Slice 0 could reduce lead time from 10d to 2d `[inferred]`.

## Backwards gate flow

```mermaid
flowchart RL
  Rel["Target release: Thu 04-16"] --> CAB["CAB approval: Tue 04-14"]
  CAB --> Sub["Hard CAB cutoff: Tue 03-31 (10 biz days)"]
  Sub --> Dry["48h peer dry-run: Fri 03-27"]
  Dry --> Auto["Auto gates: SAST/SCA/SBOM + CMDB CI"]
  Auto --> Code["Code complete: Thu 03-26"]
```

## Gates (automated & manual)
| Gate | Type | Owner / Tool | Cadence / Lead time | Confidence | Required evidence |
|---|---|---|---|---|---|
| SAST / SCA / SBOM | Automated | CI (`prod-deploy.yml`) | Per build | `[confirmed]`[^ci-cfg] | Zero critical CVEs; CycloneDX SBOM attached |
| CMDB CI & Parent/Child | Automated | ServiceNow (`CI-PAY-014`) | At ticket open | `[confirmed]`[^rm-sync] | Linked CI + child ticket for `team:finops-data` |
| Technical & Security | Manual | Eng Lead + `security-compliance-check` | 5–15 biz days | `[inferred]` | PR sign-off + data-classification record |
| CAB review | Manual | Change Board (`team:cab`) | Fortnightly Tue (10d cutoff) | `[confirmed]`[^rm-sync] | `08-release-readiness.md` + rehearsed runbook |

## Backwards schedule
| Milestone | Date | Status / Note |
|---|---|---|
| Target release | 2026-04-16 | Fixed Thu 06:00 UTC window `[confirmed]`[^rm-sync] |
| CAB approval | 2026-04-14 | Attend 15m Q&A slot |
| **Hard CAB submission** | **2026-03-31** | Miss this -> next board is +14 days |
| **48h peer dry-run** | **2026-03-27** | Release Engineer (`team:release-mgmt`) audits ticket + CI links |
| **Code complete** | **2026-03-26** | Real engineering deadline for `05-delivery-plan.md` |

## Freeze windows
| Period | Dates | Effect | Confidence |
|---|---|---|---|
| Quarter-end financial close | 2026-03-30 – 2026-04-02 | No non-emergency prod deploys | `[confirmed]`[^rm-sync] |
| Mid-Q2 platform upgrade | TBD (late May) | Possible 48h deploy freeze | `[unverified]` |

## Segregation of duties & classification
- **Author may deploy:** No `[confirmed]`[^ci-cfg]. **Deployer:** On-rota Release Engineer (`team:release-mgmt`). Walkthrough scheduled 24h before window.
- **Classification:** Normal change (citing `06-blast-radius-*.md` additive scope to request Standard Change template for future slices).
- **Emergency path:** P1 outage only; authorized by On-Call Director (`team:ops-director`); retrospective CAB within 48h `[confirmed]`[^rm-sync].
- **Reference ticket:** `CHG0041892` (approved standard template structure).

## Gaps and unknowns
- Mid-Q2 platform freeze dates are `[unverified]` — owner: Release Manager (`team:release-mgmt`).
- Whether child ticket approval from `team:finops-data` must close *before* CAB submission or before deploy is `[unverified]` — verify during 48h dry-run.

## Related concepts
- [Engagement charter](./00-engagement.md)
- [Delivery plan](./05-delivery-plan.md)
- [Release readiness](./08-release-readiness.md)
````

## Common traps

- **Treating the release date as code-complete** instead of working backwards from the CAB submission cutoff.
- **Skipping the 48h peer dry-run** and getting bounced at CAB for a missing CMDB CI, SBOM artifact, or unlinked child ticket.
- **Forgetting segregation of duties** until release day, when the only authorized deployer is on leave.
- **Not asking about the pre-approved standard-change path** or misrepresenting risk to qualify for it.
