---
name: workflow-discovery
description: "Map how people actually execute a business process by walking real cases — capturing step volume, frequency, exception rate (%), active vs waiting time, workarounds, and documented-vs-observed gaps (discovery/workflow-<name>.md). Use when a process is disputed, spreadsheet-heavy, or unclear before scoping changes. Not for targeted SME system interviews (knowledge-interview), code traces (trace-the-flow), or writing specs (requirements-to-spec)."
---

# Workflow discovery

Observe the actual human work — and its exceptions and volumes — before designing any software change.

## Why this exists

Official SOP diagrams describe how a process was supposed to work four years ago. Everyday reality lives in shared inboxes, undocumented spreadsheets, manual re-keying, and quiet workarounds that protect real downstream constraints. Building software against the official diagram automates the wrong steps and breaks hidden safeguards.

This skill observes real completed cases with the people doing the work, separates active labor from waiting queues, measures case volume and exception rates, and compares documented theory against observed reality so `use-case-selection`, `outcome-measurement`, and `adoption-plan` rest on evidence.

## When this applies / when it doesn't

Use when the current business process is unclear or disputed, teams rely heavily on email/spreadsheets/manual handoffs, or nobody agrees where delay or rework originates.

Skip for targeted technical rationale from a system SME (`knowledge-interview`), software control flow (`trace-the-flow`), or specifying an already-clear change (`requirements-to-spec`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`. Preserve earlier observations when updating.

- `<workspace>/00-engagement.md` *(optional)* — bounds the process and engagement goal
- Access to process participants or approved, sanitized completed case records
- Any official SOP/process diagrams — treated strictly as hypotheses to test

Never copy customer PII, credentials, or raw screenshots with personal data into the workspace; reference approved locations and use synthetic case aliases.

## Procedure

### 1. Bound one concrete process

Define **trigger, end condition, unit of work** (e.g., one EUR/GBP refund exception from ticket arrival to ledger settlement), **process owner (role)**, and **excluded variants**. Mapping an entire department produces useless boxes and arrows.

### 2. Shadow real cases (with concrete prompts and sampling-bias guards)

Walk at least one ordinary completed case **and** one exception/rework case end to end with the people doing the work. Use five concrete shadowing prompts that surface reality instead of textbook answers:
1. *"Show me the last real case you finished today — click by click, including any spreadsheets or emails."*
2. *"Where do you copy data from one screen into another, and why?"*
3. *"What happens when a required field is missing or disagrees with the upstream system?"*
4. *"Who do you message when you're not sure — and what happens if they are out?"*
5. *"Which step would break downstream if we removed it tomorrow?"*

**Sampling-bias warning:** Explicitly check and record **who** and **when** you observed — a **star veteran** hides pain a **novice** hits daily, and a **quiet Tuesday** looks nothing like **month-end peak**. Never extrapolate one smooth observation into the population norm; tag single-case observations `[inferred]` and name the sampling limit.

### 3. Quantify volume, frequency, exception rate (%), and active vs wait time

For every step capture:
- **Case volume & frequency** (cases/day or cases/month, plus seasonal peaks)
- **Exception / rework rate (%)** (what share of cases leave the happy path or bounce back)
- **Active handling time** vs **elapsed waiting / queue time** (a 2-day approval wait is not 2 person-days of labor)
- Source, observation window, and sample size (mark participant estimates `[inferred]`; never fabricate timings)

### 4. Map decisions, mandatory controls, and documented-vs-observed drift

Record who approves, rejects, or overrides, what evidence they check, and which workarounds protect real compliance/regulatory controls (never mark a slow control removable before confirming its mandate). Contrast official SOP claims side by side against observed steps.

### 5. Read back and route opportunities downstream

Draft a concise read-back for the process owner and observed roles to verify accuracy (send only with explicit user authorization). Route competing pain points to `use-case-selection`, baseline/benefit design to `outcome-measurement`, rollout/change barriers to `adoption-plan`, and a chosen change to `requirements-to-spec`.

**Stop** once the bounded process, observed vs documented Mermaid flowchart, case volume/frequency/exception rate (%), active vs wait timings, sampling-bias notes, mandatory controls, and ranked opportunities are recorded. Do not keep interviewing to make every box look 100% certain.

## Output template

Write `<workspace>/discovery/workflow-<name>.md`:

```markdown
---
type: Discovery Record
title: Workflow Discovery — Multi-Currency Refund Exceptions
description: Observed vs documented workflow, case volumes, exception rates, active/wait timings, and opportunities for EUR/GBP refunds.
tags: [discovery, workflow, operations, finance, payments]
status: draft
generated:
  by: fde-skills/workflow-discovery
  at: "2026-03-11T15:00:00Z"
sources:
  - id: shadow-0311
    resource: "Shadowing sessions with Finance Ops Analyst (team:finance-ops), 2026-03-10 to 03-11 (n=6 cases)"
    title: Finance Ops Shadowing Sessions
  - id: sop-v2
    resource: "SOP-FIN-19 Refund Handling v2.1 (internal wiki)"
    title: Official Refund SOP v2.1
  - id: agg-vol
    resource: "Approved aggregate ticket count export (Feb 2026, n=1,180)"
    title: Monthly Refund Exception Volume
x-fde-engagement: finance-ops-modernization
x-fde-source-revision: "no repository yet"
x-fde-confidence: "Case volume and 6 shadowed cases [confirmed]; population active-time median [inferred] (observed mid-month only — month-end peak unsampled)."
x-fde-owner: "team:finance-ops"
x-fde-skill: workflow-discovery
---

# Workflow Discovery — Multi-Currency Refund Exceptions

## Executive Verdict
Although `SOP-FIN-19` portrays multi-currency refunds as automated, **38% of EUR/GBP refunds (`1,180 cases/month`) drop into a manual spreadsheet workaround** because `payments-api` stores refunds in default USD `[confirmed]`[^shadow-0311][^agg-vol]. Active analyst work averages **14.2 min/case** (vs **31h elapsed wait** across approval queues), representing ~185h/month of capacity tied up in avoidable re-keying (`outcome-measurement`).

## Boundary & Sampling Profile
- **Trigger:** EUR/GBP refund ticket arrives in `#finops-queue` · **End:** Ledger adjustment posted · **Unit:** One refund case · **Owner:** `team:finance-ops` · **Excluded:** Chargebacks > \$25k.
- **Sampling bias note:** Shadowed 1 senior + 1 novice analyst across 6 cases on mid-month weekdays; **month-end peak (last 3 business days)** not yet observed (`[unverified]`).

## Documented vs Observed Flow
```mermaid
flowchart LR
  subgraph Documented["Documented SOP (SOP-FIN-19)"]
    D1["Refund API"] --> D2["Auto-posts EUR/GBP to Ledger"]
  end
  subgraph Observed["Observed Reality (38% Exception Path)"]
    O1["Refund API writes USD"] --> O2["Recon flags mismatch (02:00)"]
    O2 --> O3["Analyst copies to fx_fix.xlsx (9m active)"]
    O3 --> O4["Supervisor email approval (28h wait)"]
    O4 --> O5["Manual ERP journal entry (5.2m active)"]
    O5 -.->|"12% rework (FX rate typo)"| O3
  end
```

## Volume, Timing & Rework Profile
| Step | Role | Volume / Freq | Exception / Rework % | Active Time | Wait Time | Confidence |
|---|---|---|---|---|---|---|
| 1. Mismatch triage & lookup | `team:finance-ops` | 1,180/mo (~54/day) | 38% of all EU refunds | 9.0 min | 3.0 h | `[inferred]`[^shadow-0311] |
| 2. Dual-control approval | `team:finance-lead` | 1,180/mo | 0% (mandatory SOX control) | 1.5 min | 28.0 h | `[inferred]`[^shadow-0311] |
| 3. Manual ERP journal post | `team:finance-ops` | 1,180/mo | **12% rework** (rate/sign typos) | 3.7 min | 0 h | `[confirmed]`[^agg-vol] |

## Documented vs Observed Gaps & Mandatory Controls
| Claim (`SOP-FIN-19`) | Observed Reality | Consequence / Control Check |
|---|---|---|
| Refunds settle in original currency | API drops currency → forces USD default | Creates 1,180 manual fixes/month |
| Supervisor sign-off optional < \$500 | **Mandatory SOX control** on all manual ERP edits | Cannot remove manual approval; automating API source removes need for manual ERP edit |

## Opportunities (Routed Downstream)
| Step | Pain Evidence | Candidate Improvement | Downstream Route |
|---|---|---|---|
| Step 1–3 | 1,180 cases/mo, 14.2m active, 12% rework | Persist original order currency in `payments-api` | `use-case-selection` → `requirements-to-spec` → `outcome-measurement` |
| Step 3 | 16% legacy accounts still need manual handling | Guided transition & support fallback | `adoption-plan` |

## Gaps and unknowns
- Month-end spike volume and wait times are `[unverified]` — owner `team:finance-ops` to sample 5 cases during March close.

## Related concepts
- Charter: [00-engagement.md](/00-engagement.md)
- Next: `use-case-selection`, `outcome-measurement`, `adoption-plan`, `requirements-to-spec`

[^shadow-0311]: Direct case shadowing of 6 synthetic-aliased refund cases with `team:finance-ops` (2026-03-10 to 03-11).
[^agg-vol]: Approved Feb 2026 aggregate queue export (`n=1,180` cases, 12% rework tag rate).
```

## Common traps

- **Observing only one star performer on a quiet day** and mistaking it for the team average.
- **Multiplying 28h approval wait time by hourly wages** instead of separating active time, volume, and exception rate.
- **Recommending removal of a slow workaround** before confirming whether it enforces a mandatory SOX/compliance control.
