---
name: pilot-design-and-graduation
description: "Design a bounded 30/60/90-day customer pilot charter with cohort exclusions, quantitative and qualitative graduation gates, customer SLAs, abort triggers, and a Go/Expand/Pivot/Retire rubric. Use when structuring a customer pilot, defining pilot exit criteria, or running a graduation review. Not for auditing code shortcuts (prototype-to-production), tracking ongoing KPIs (outcome-measurement), or release sign-off (release-readiness)."
---

# Pilot design and graduation

**Maturity:** Stable procedure for structuring bounded customer pilots and graduation gates. Verify cohort scope, customer commitments, and decision authority in the target engagement.

## Why this exists

Unbounded pilots turn into "perpetual beta": scope quietly expands to unvetted teams, customer champions never supply data or review time, support falls permanently on the FDE at 2am, and nobody agrees on whether the pilot succeeded or failed when day 60 arrives. A written **30/60/90-day Pilot Charter & Graduation Gate** agreed *before* pilot traffic starts caps blast radius, locks mutual commitments, sets objective abort triggers, and forces a clean **Go / Expand / Pivot / Retire** decision at graduation.

## When this applies / when it doesn't

Use after a prototype or candidate capability is validated and before turning on real user or workflow traffic for a bounded customer cohort — or when running the scheduled graduation review to close a pilot.

- **Auditing demo shortcuts into an engineering backlog** → use `prototype-to-production` first to identify `Pilot-Required` hardening.
- **Establishing business baseline and dated ROI readouts** → pair with `outcome-measurement` *(fde-core)* for metric definitions and verified readouts.
- **Operationalizing end-user rollout and enablement** → pair with `adoption-plan` *(fde-core)* for user onboarding and sustained usage tracking.
- **Judging technical go-live of a specific release artifact** → use `release-readiness` *(fde-core)* before enabling production traffic.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Feasibility Assessment`, `title`, `description`, `tags`, `status` — `draft | reviewed | stable | approved | deprecated` with `superseded_by` when deprecated, `stale_after` set to the pilot end date, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use roles (`team:<role>`) and approved reviewer IDs (`human:<id>`); never store customer PII, secrets, credentials, or candid colleague remarks.
- **Authority & fallback:** Preparing a pilot charter does **not** authorize live rollout or customer commitments; both customer sponsor and delivery owner must explicitly approve before pilot Day 1. If `outcome-measurement`, `adoption-plan`, or `prototype-to-production` artifacts are absent, note the gap in `x-fde-confidence` and define minimal baseline/fallback checks inline.

**Skill-specific inputs:** Pilot horizon (30 / 60 / 90 days), candidate scope and `Pilot-Required` prerequisites, proposed user/site cohort, baseline metrics (if known), support coverage hours, and named graduation authority.

## Procedure

### 1. Define bounded cohort selection and explicit exclusions

Choose the smallest cohort that exercises the real operating risk while containing blast radius:
- **Include:** Representative workflow volume, at least one real exception path, motivated local champion, and measurable baseline.
- **Explicitly exclude:** High-liability segments, unverified integrations, unstaffed shifts/timezones, or parallel business units until graduation. Record exclusions in writing so mid-pilot scope creep is visible immediately.
- Anchor the horizon (**30d** for narrow single-team workflow proof, **60d** for multi-team/integration validation, **90d** for seasonal/monthly-close cycles) with dated Day-15 / Day-30 / Graduation checkpoints.

### 2. Lock mutually agreed quantitative and qualitative graduation gates

Define objective pass thresholds *before* Day 1 so success is not negotiated backward at Day 60:
- **Quantitative gates** (link `outcome-measurement` *(fde-core)* when installed): Business outcome metric vs recorded baseline, reliability/latency SLO, error/rework ceiling, and AI accuracy/abstention floor (when AI is in scope). State the exact data source and measurement formula.
- **Qualitative gates** (link `adoption-plan` *(fde-core)* when installed): Operator active-use rate without FDE hand-holding, exception-handling confidence, verified runbook execution by customer staff, and zero unresolved Sev-1/Sev-2 blockers.
- Distinguish **Must-Pass Graduation Gates** from **Diagnostic Signals** (observed for learning, non-blocking).

### 3. Secure bilateral customer-side commitments

A pilot fails as often from missing customer inputs as from software bugs. List explicit, dated obligations for both sides:
- **Customer champion time:** Named role (`team:<role>`) committing explicit hours/week for operator coaching, weekly review, and issue triage.
- **Data, access, and environment SLAs:** Turnaround SLA (e.g., <= 2 business days) for test/pilot accounts, schema clarifications, and sample exception approvals — with explicit **clock-pause rule** if access blocks slip.
- **Weekly review & decision cadence:** Fixed 30-minute weekly scorecard review with named sponsor authority to clear blockers or exercise pause/abort rights.

### 4. Establish support posture, fallback, and hard pause/abort triggers

- **Support & fallback posture:** Specify exact coverage hours (e.g., Mon–Fri 08:00–18:00 local — explicitly **not** 24/7 unless funded), first-response SLA, triage channel, and a tested **manual fallback path** that lets operations continue cleanly if the pilot is turned off.
- **Hard pause / abort triggers:** Define quantitative and safety red lines that halt pilot traffic **immediately** without waiting for a steering committee (e.g., cross-tenant leak, duplicate financial/fulfillment write, error rate > X% over 1 hour, AI unsafe action or spend cap breach, or operator fallback rate > Y% for 3 consecutive days). Name who holds unilateral kill-switch authority.

### 5. Pre-commit the Go / Expand / Pivot / Retire graduation decision rubric

Before the pilot starts, align the authorized sponsor on the four possible end-of-pilot outcomes and what each triggers so the pilot *always* ends cleanly:
- **Go (Production Rollout):** All Must-Pass gates met + customer ops owner ready → route to `delivery-plan`, `adoption-plan`, and `deployment-replication` (for additional sites).
- **Expand (Bounded Phase 2):** Core value proven, 1–2 non-safety gaps need larger/longer cohort → issue a new timeboxed charter with explicit `superseded_by` link (never infinite extension).
- **Pivot (Re-scope / Re-architect):** Operational pain real, current workflow/architecture missed the mark → route to `discovery-workshop` / `prototype-to-production` with concrete failure evidence.
- **Retire (Clean Sunset):** Value hypothesis disproven or unit economics/adoption untenable → execute fallback restoration, decommission pilot infra, archive lessons learned (`field-to-product` if shared product gap).

**Stop** when the charter defines cohort bounds, exclusions, quantitative + qualitative gates, customer commitments, support/fallback posture, hard abort triggers, and the 4-way graduation rubric — with sign-off status explicitly `pending` until authorized owners approve.

## Output template

Write `<workspace>/engage/pilot-<name>.md` (example populated with synthetic data):

```markdown
---
type: Feasibility Assessment
title: Pilot charter & graduation gate — Warehouse North dispatch cutoff (30-day)
description: Bounded 30-day pilot charter defining Warehouse North cohort, quantitative/qualitative exit gates, customer SLAs, abort triggers, and Go/Expand/Pivot/Retire rubric.
tags: [engage, pilot, graduation-gate, dispatch-cutoff]
status: draft
stale_after: "2026-07-31T00:00:00Z"
generated:
  by: fde-skills/pilot-design-and-graduation
  at: "2026-06-14T14:00:00Z"
sources:
  - id: trans-plan
    resource: /engage/transition-dispatch-cutoff.md
    title: Prototype-to-production transition backlog
  - id: baseline-doc
    resource: /outcomes/dispatch-cutoff.md
    title: Dispatch cutoff baseline metrics
x-fde-engagement: acme-fulfillment
x-fde-source-revision: fulfillment-svc@b4d5e6f
x-fde-confidence: "Pilot prerequisites [confirmed] in transition backlog; Warehouse North baseline volume [inferred] pending 30-day export."
x-fde-owner: "team:fde-delivery"
x-fde-skill: pilot-design-and-graduation
---

# Pilot charter & graduation gate — Warehouse North dispatch cutoff (30-day)

**Executive Verdict:** Propose a **30-day bounded pilot** (`2026-07-01` to `2026-07-31`) at **Warehouse North (Day Shift only, standard domestic parcels)** after all 4 `Pilot-Required` hardening items pass verification [confirmed][^trans-plan]. Graduation requires >=30% reduction in post-pick cancel rework, zero duplicate shipments, and >=80% unassisted operator adoption. Sign-off is `pending` from `team:vp-ops` and `team:fde-delivery`.

## Cohort selection and explicit exclusions

- **Included cohort:** Warehouse North, Day Shift (`08:00–17:00 UTC`), ~400 domestic orders/day (`team:wms-north-ops`, 12 operators).
- **Explicitly excluded:** Night shift (unstaffed support), hazmat/cold-chain SKUs, international customs orders, and Warehouse South/West.
- **Entry prerequisites:** Items 1–4 of `/engage/transition-dispatch-cutoff.md` verified + `release-readiness` sign-off.

```mermaid
flowchart LR
  Entry["Entry Gates (Hardening + Sign-off)"] --> Run["30-Day Bounded Pilot (Day-15 Check)"]
  Run -->|"Red-Line Hit"| Abort["Immediate Kill-Switch + Manual Fallback"]
  Run -->|"Day-30 Review"| Gate{"Graduation Gate"}
  Gate --> Go["Go: Full Rollout / Replication"]
  Gate --> Expand["Expand: New Bounded Charter"]
  Gate --> Pivot["Pivot: Re-scope Workflow"]
  Gate --> Retire["Retire: Clean Sunset"]
```

## Graduation gates (quantitative + qualitative)

| Gate | Class | Baseline | Graduation target | Source / verification |
|---|---|---|---|---|
| Post-pick cancel rework time | Quant (Must-Pass) | 18 min/exception `[inferred]` | <= 12 min/exception (>=33% drop) | `outcome-measurement` query |
| Duplicate or dropped shipments | Quant (Must-Pass) | 0 permitted `[confirmed]` | **0** across 30 days | ERP reconciliation log |
| AI abstention & routing accuracy | Quant (Must-Pass) | N/A (new) | >=95% accuracy; 0 unsafe auto-releases | Sampled weekly review (n=50) |
| Unassisted operator adoption | Qual (Must-Pass) | 0% | >=80% eligible cases handled without FDE | `adoption-plan` weekly log |
| Customer runbook readiness | Qual (Must-Pass) | None | `team:wms-north-ops` executes 1 drill solo | Observed drill log |

## Customer commitments and support posture

| Commitment / control | Owner | SLA / boundary | Slip / breach rule |
|---|---|---|---|
| Local champion coaching & weekly review | `team:wms-north-lead` | 4 hrs/wk + Thu 30m review | Missing 2 reviews escalates to `team:vp-ops` |
| Sandbox/pilot access & exception labels | `team:it-ops` | <= 2 business days | Pilot clock pauses day-for-day |
| Support coverage & fallback | `team:fde-delivery` + `team:wms-north-ops` | Mon–Fri `08:00–17:00 UTC`, 30m Sev-1 response; kill-switch restores manual phone hold | Unfunded after-hours excluded |

## Pause and abort triggers (unilateral kill-switch: `team:wms-north-lead` or `team:fde-delivery`)

1. **Any** confirmed cross-tenant leakage or duplicate physical dispatch → **immediate halt**.
2. ERP sync failure rate > 2% over 60 minutes or DLQ depth > 25 unprocessed orders → **pause & fallback**.
3. AI unsafe auto-release on any ambiguous order or daily model spend > 150% budget → **disable AI gate (deterministic-only fallback)**.

## Graduation decision rubric (Day 30 review — Authority: `team:vp-ops`)

| Outcome | Trigger condition | Immediate next action & handoff |
|---|---|---|
| **Go** | All 5 Must-Pass gates met; ops owner funded | Route to `delivery-plan`, `adoption-plan`, and `deployment-replication` (Warehouse South) |
| **Expand** | Core metric met; 1 non-safety gap needs night-shift test | Close this charter (`status: deprecated` + `superseded_by`) and issue bounded Phase-2 charter |
| **Pivot** | Rework drop < 15% or workflow friction high | Pause pilot; run `discovery-workshop` on observed failure modes |
| **Retire** | Value disproven or unit economics negative | Restore manual flow, tear down pilot infra, log lessons via `field-to-product` if relevant |

## Gaps and unknowns

- Exact 30-day historical post-pick rework baseline is `[unverified]` — `team:wms-north-lead` to verify before Day 1.

## Related concepts

- [Prototype-to-Production Transition](/engage/transition-dispatch-cutoff.md)
- [Outcome Measurement](/outcomes/dispatch-cutoff.md) *(baseline & KPI readouts)*
- [Adoption Plan](/adoption/dispatch-cutoff.md) *(operator enablement & usage)*
```

## Common traps

- **Launching an open-ended pilot:** Omitting an explicit end date and 4-way graduation rubric creates a zombie pilot that consumes FDE bandwidth forever.
- **Negotiating success criteria at Day 60:** Waiting until the end to define "good" lets confirmation bias or shifting politics rewrite the verdict.
- **Unspoken customer obligations:** Failing to lock champion hours, data/access SLAs, and clock-pause rules makes delivery teams eat customer-side delays silently.
- **Gold-plating the cohort or hiding exclusions:** Including unstaffed night shifts or high-liability edge segments in Pilot 1 blows up blast radius before core mechanics are proven.
- **Implicit 24/7 FDE support:** Launching without explicit coverage hours and a tested manual fallback turns the FDE into an unfunded pager rotation.
- **Missing hard abort triggers:** Without pre-agreed red lines and unilateral kill-switch authority, teams debate in Slack while bad writes accumulate.
- **Extending instead of graduating:** Rolling a pilot "just 30 more days" repeatedly without superseding the charter and fixing the root blocker hides a Pivot or Retire decision.
