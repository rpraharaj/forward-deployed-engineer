---
name: outcome-measurement
description: "Define business outcome metrics, capture an immutable pre-change baseline (or prospective baseline plan), and produce dated benefit readouts separating capacity freed from hard cash savings and confounders. Use when success has no agreed business measure, a sponsor asks if delivery created value, or projected ROI needs checking. Not for technical NFRs (nfr-validation), functional tests (verification-plan), or deploy health (post-deploy-watch)."
---

# Outcome measurement

Make the value claim testable — and keep realized business outcomes strictly separate from delivery status.

## Why this exists

Most enterprise software engagements declare victory at go-live, then fail a quiet sponsor review six months later because nobody baselined the before-state or distinguished "saved 400 hours of analyst time" from actual budget reduction. Equally damaging is retroactive goalpost-moving: quietly rewriting the baseline after an underwhelming first readout.

This skill establishes an **immutable baseline**, separates active handling time from queue wait, distinguishes capacity reallocation from cash savings, and pairs every quantitative readout with deterministic SQL/scripts (`Attested Computation`) so anyone can reproduce the numbers.

## When this applies / when it doesn't

Use before building when the business result is undefined or unbaselined, and after rollout when a benefit claim needs evidence. Start the baseline early even if post-release readouts will occur after handover.

Skip for acceptance-criteria proof (`verification-plan`), technical latency/load targets (`nfr-validation`), immediate post-release stability (`post-deploy-watch` *(fde-operate)*), or model accuracy evaluation (`ai-evaluation` *(fde-ai)* — cite its quality metrics as guardrails here rather than duplicating them). Use `stakeholder-brief` to communicate readouts to executives.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`. **Preserve earlier baselines and dated readouts** when updating `<workspace>/outcomes/<initiative>.md` — never overwrite the original baseline.

- Chosen problem and accountable business owner from `00-engagement.md` or `discovery/opportunities.md`
- `discovery/workflow-*.md` (`workflow-discovery`) *(recommended)* — observed active work vs waiting time, volume, and exception rates
- Approved aggregate operational data and definitions of the eligible population and observation window

## Procedure

### 1. Define a small set of actionable outcomes plus a harm guardrail

Pick 1–3 primary metrics the business owner can act on (active handling time per case, straight-through completion rate, rework/error rate, risk exposure, or service reach). For each define **numerator, denominator, unit, eligible population, source query/system, window, target, and owner**.

Always include a **quality or harm guardrail** (e.g., error/appeal rate, compliance defects, or `ai-evaluation` *(fde-ai)* faithfulness/precision thresholds) so a workflow cannot hit a speed target by dropping hard cases or shipping wrong outputs.

### 2. Capture the baseline — or build a prospective baseline plan

Record the historical baseline with source revision, window, sample size, exclusions, and confidence tag. Keep **active work separate from elapsed wait time**.

**Prospective-baseline rule:** If historical data is missing or unmeasured, do **not** reconstruct a baseline from stakeholder memory and call it measured. Instead, record a prospective baseline plan: (a) instrument or sample the current workflow for an agreed pre-rollout window (or hold out a comparable control cohort), (b) name the owner and minimum sample size, and (c) document the attribution limitation if rollout cannot wait.

**Deterministic backing (`Attested Computation`):** Place the exact repeatable SQL or Python query computing the baseline and readout metrics under `<workspace>/references/` (e.g., `<workspace>/references/outcome-refund-metrics.sql`) and record it as an `Attested Computation` concept (runtime, parameters, executor, attester) per `../_shared/okf-conventions.md` so later readouts run the exact same definition.

### 3. Apply the capacity-vs-cash conversion rubric

Never multiply queue wait time by an hourly rate and call it cash saved. Classify every benefit claim honestly:

| Benefit tier | What it actually means | Evidence required |
|---|---|---|
| **Hard cash / P&L** | Reduced vendor spend, avoided overtime/contractor hours, or direct fee recovery | Finance/ledger confirmation of reduced spend (`team:finops`) |
| **Capacity freed** | Active staff hours released for higher-value work or backlog reduction | Active handling-time delta × eligible volume + where capacity moved |
| **Service / risk quality** | Faster customer SLA, fewer errors/fines, higher compliance coverage | Elapsed SLA/defect rate delta + guardrail check |

Include ongoing run, LLM/infra, human-review, and change costs so net benefit is visible. Avoid double-counting the same gain across multiple metrics.

### 4. Enforce seasonality and observation-window rules

Compare like with like:
- Match observation windows to the process cycle (e.g., cover at least one full month-end or billing cycle for finance workflows; minimum 2–4 weeks post-stabilization for steady operational queues).
- Record **exposure** (% of eligible cases using the new workflow), case mix, staffing changes, and seasonal peaks (quarter-end, holidays) alongside totals and rates.
- Never annualize a short pilot window without explicitly tagging it `[inferred — extrapolation]` and stating the volume/seasonality assumptions.
- Cite `post-deploy-watch` *(fde-operate)* stability observations as context, never as proof of business benefit.

### 5. State the evidence verdict and next decision

Label each claim **supported**, **contradicted**, or **not yet measurable**, separating observed facts from projections. Recommend **continue, expand, adjust, investigate, or stop** with a named decision owner. Route low adoption to `adoption-plan` and carry open future readouts into `handover-pack`.

**Stop** once the immutable baseline (or prospective baseline plan), metric + guardrail definitions, capacity-vs-cash assumptions, deterministic query reference, latest dated readout (with confounders), and owner decision are recorded. Never fabricate precision to justify the engagement.

## Output template

Write `<workspace>/outcomes/<initiative>.md`:

```markdown
---
type: Stakeholder Brief
title: Outcome Measurement — Multi-Currency Refund Automation
description: Immutable baseline, capacity-vs-cash assumptions, and dated benefit readouts for refund automation.
tags: [outcomes, value, baseline, finops, payments]
status: reviewed
generated:
  by: fde-skills/outcome-measurement
  at: "2026-04-28T16:00:00Z"
sources:
  - id: wf-refund
    resource: /discovery/workflow-refund-exceptions.md
    title: Workflow Discovery — Refund Exceptions
  - id: metric-sql
    resource: /references/outcome-refund-metrics.sql
    title: Attested Outcome Metrics Query (Attested Computation)
  - id: pdw-04
    resource: "post-deploy-watch readout (2026-04-01 to 2026-04-14)"
    title: Post-Deploy Stability Watch
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@c92e14
x-fde-confidence: "30-day baseline and 28-day readout [confirmed] via attested SQL; annualized capacity figure [inferred — extrapolation]."
x-fde-owner: "team:finance-ops"
x-fde-skill: outcome-measurement
---

# Outcomes — Multi-Currency Refund Automation

## Executive Verdict
At Day 28 post-rollout (covering one full month-end cycle, 84% workflow exposure), active handling time for EUR/GBP refund exceptions dropped from **14.2 min to 4.8 min per case** (`-66%`) with rework flat at 1.9% `[confirmed]`[^metric-sql]. This frees **~185 analyst hours/month (Capacity Freed — not hard P&L cash)** `[confirmed]`[^metric-sql]; hard contractor reduction remains `[unverified]` until Q3 staffing review. Recommend **Continue & expand** to remaining 16% of volume (`team:finance-ops`).

## Measures & Guardrails
| ID | Metric | Formula / Population | Target & Owner | Guardrail |
|---|---|---|---|---|
| M1 | Active handling time | Median active minutes / eligible EUR+GBP refund case | <= 6.0 min (`team:finance-ops`) | Reconciliation error rate <= 2.5% |
| M2 | Straight-through rate | Auto-settled refunds / total eligible refunds | >= 75% (`team:payments-product`) | Zero unapproved FX overrides; `ai-evaluation` *(fde-ai)* n/a |

## Immutable Baseline & Measurement Plan
| Metric | Original Baseline (Locked) | Source / Window / Sample | Exclusions | Post-Change Window | Reviewer |
|---|---|---|---|---|---|
| M1 | 14.2 min active (31h elapsed wait) | `/references/outcome-refund-metrics.sql`, Feb 2026 (n=1,180) | Bulk merchant reversals | 28 days incl. month-end | `team:finops` |
| M2 | 12% straight-through | Same query, Feb 2026 (n=1,180) | Disputes > \$25k | 28 days incl. month-end | `team:finance-ops` |

## Capacity-vs-Cash & Cost Assumptions
| Claim | Tier | Calculation & Units | Ongoing Costs | Status |
|---|---|---|---|---|
| 185 hrs/mo released | **Capacity freed** | 9.4 min × 1,180 cases/mo ÷ 60 (reallocated to dispute backlog) | \$420/mo FX API + 2h/mo SRE ops | `[confirmed]` (28d); annualized `[inferred]` |
| \$0 contractor cut yet | **Hard cash** | No headcount or vendor contract reduced in Q2 | — | `[unverified]` — check Q3 budget |

## Dated Readouts (Append-Only)
| Date / Rev | Exposure & Case Mix | Result vs Baseline | Confounders & Limits | Position |
|---|---|---|---|---|
| 2026-04-28 (`c92e14`) | 84% eligible (n=1,240); standard mix | M1: 4.8 min (`-66%`); M2: 78%; rework 1.9% | Includes Easter holiday dip; stability confirmed via `post-deploy-watch` *(fde-operate)*[^pdw-04] | **Supported** (association; no randomized control) |

## Gaps and unknowns
- Long-term seasonal spike (Q4 holiday volume, 2.4× normal) is `[unverified]` — owner `team:finance-ops` to append Q4 readout using the same attested SQL.
- Remaining 16% unexposed cases involve legacy manual accounts (`adoption-plan` owner `team:finance-ops`).

## Related concepts
- Workflow discovery: [workflow-refund-exceptions.md](/discovery/workflow-refund-exceptions.md)
- Attested query: `/references/outcome-refund-metrics.sql` (`type: Attested Computation`)

[^metric-sql]: Deterministic warehouse SQL run by `team:finops` on 2026-04-28 (SHA256 verified).
[^pdw-04]: Post-deploy watch stability confirmation (zero Sev-1/Sev-2 incidents during rollout).
```

## Common traps

- **Calling a shipped release a realized benefit** or confusing `post-deploy-watch` uptime with business value.
- **Converting queue wait time into cash savings** instead of applying the capacity-vs-cash rubric.
- **Overwriting the original baseline** after an inconvenient readout, or annualizing a 5-day pilot without labeling it an extrapolation.
- **Reporting totals without an eligible-population denominator, case-mix check, or quality guardrail.**
