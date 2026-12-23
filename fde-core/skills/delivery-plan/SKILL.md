---
name: delivery-plan
description: "Produce a risk-ordered delivery sequence with a zero-behavior-change Slice 0 pipeline probe, vertical independently shippable slices, parallel/gate dependencies, pause-safe states, week-1 long-lead actions, and plan-invalidation triggers. Use after feasibility and estimation when sequencing work or replanning after a slip. Not for effort sizing (estimation) or code feasibility (feasibility-probe)."
---

# Delivery plan

The order of work, and what would change it.

## Why this exists

Plans sequenced by convenience ("easiest first") defer the moment you discover the plan is broken until week six, when every option has expired. Sequencing by **risk** puts the highest-uncertainty items, cross-team dependencies, and first production deploy upfront — while re-planning is cheap and trust is earned through predictability.

## When this applies / when it doesn't

**Applies:** Feasibility and estimation exist and someone needs a work order or schedule; replanning after a slip or changed fact; work spans multiple teams, gates, or release windows.
**Does not apply:** Single isolated change with no sequencing choice; feasibility has not run yet (run `feasibility-probe` first); sizing effort/elapsed ranges (`estimation`).
**Fast-path / Timeboxed mode (20 min):** For urgent replans or 2–3 slice scopes, produce Slice 0, the risk-ordered slices with pause-safe states, week-1 long-lead actions, and 2–3 invalidation triggers; tag unconfirmed calendar dates `[unverified]`.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`.

- `<workspace>/04-feasibility.md` — change shapes, sites, deceptive costs
- `<workspace>/05b-estimate.md` — effort/elapsed ranges (if present)
- `<workspace>/06-blast-radius-*.md` — consumer coordination needs
- `<workspace>/00b-access.md` — pending access lead times
- `<workspace>/08b-change-control.md` — real CAB cutoffs and freezes; if missing, offer `change-control-navigation` (never invent CAB dates — mark every unconfirmed window `[unverified]`)
- `<workspace>/engage/transition-*.md` — optional upstream prototype-to-production transition constraints (if `fde-engage` ran)

## Procedure

### 1. Rank by plan-invalidation risk (and protect Slice 0)

Ask for every item: **if this goes badly, how much of the rest changes?** Front-load `[unverified]` feasibility items, cross-team dependencies, published contracts/shared data, and long-lead requests.

**Zero-behavior-change Slice 0 guard:** Put the first end-to-end deploy through CI, review, CAB, and prod early as **Slice 0** to measure real release overhead — **but keep Slice 0 strictly zero-behavior-change** (e.g., an inert health/metric label, no-op config key, or disabled scaffold). Never bundle customer-facing logic, contract edits, or table-locking DDL into Slice 0; mixing pipeline discovery with business risk hides which one broke.

### 2. Slice vertically with explicit pause-safe states and gates

Every slice must be **vertical** (thin path across all layers, behind a flag if needed) and independently shippable — never horizontal ("all DB migrations first"). For each slice record:
- **Parallel / Gate:** whether work can run in parallel with another slice or is hard-gated on an approval/access/slice.
- **Pause-safe state:** the exact safe, clean state production remains in if the engagement pauses or reprioritizes immediately after that slice ships.

If a requirement cannot be sliced vertically, call that out explicitly as a risk.

### 3. Pull long-lead dependencies into Week 1

For every cross-team or access dependency, record what is needed, owner role, assumed lead time (with confidence tag), and the backwards request date. Any request with a multi-day lead time becomes a **Week 1 action**, regardless of which slice consumes it.

### 4. Anchor against the real calendar with confidence tags

Map slices onto release windows, CAB submission cutoffs (code-complete is typically 2–3 weeks before launch), freeze windows, and key-person availability. Tag every calendar constraint `[confirmed]` (from `08b-change-control.md`), `[inferred]`, or `[unverified]`.

### 5. Write explicit plan-invalidation triggers & re-plan horizon

State the concrete conditions that invalidate the sequence and their exact impact (e.g., *"If `finops-batch` parses positionally -> R2 shifts to coordinated v2 contract, +2w + CAB"*). Plan **3–5 slices deep** only; sketch anything further and state the exact next re-plan checkpoint (e.g., after Slice 0 ships).

**Stop** when Slice 0 (zero-behavior-change), 3–5 vertical slices (each with Parallel/Gate + Pause-safe state), Week-1 long-lead actions, confidence-tagged calendar constraints, invalidation triggers, and the next re-plan trigger are recorded.

## Output template

Write to `<workspace>/05-delivery-plan.md`:

````markdown
---
type: Feasibility Assessment
title: Delivery plan — <scope>
description: Risk-ordered vertical slice sequence, zero-behavior-change Slice 0, parallel/gate map, pause-safe states, and re-plan triggers.
tags: [delivery-plan, sequencing, risk-management]
status: draft
generated:
  by: fde-skills/delivery-plan
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: feas
    resource: ./04-feasibility.md
    title: Feasibility probe
  - id: est
    resource: ./05b-estimate.md
    title: Effort and elapsed estimate
  - id: cc
    resource: ./08b-change-control.md
    title: Change control schedule
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Slice order confirmed from feasibility; Q2 freeze window unverified pending release calendar"
x-fde-owner: "team:fde-delivery"
x-fde-skill: delivery-plan
---

# Delivery plan — <scope>

## Executive verdict
Front-load deploy-path discovery via a **zero-behavior-change Slice 0** and fire Week-1 requests for `team:finops-data` and `team:checkout` while Slice 1 builds in parallel `[confirmed]`[^feas][^cc]. Hard CAB cutoff on **2026-03-31** gates Slice 1; re-plan immediately after Slice 0 completes.

## Slice dependency & gate flow

```mermaid
flowchart LR
  A0["Week-1: Access + CAB + Team D ping"] --> S0["Slice 0: Zero-behavior-change probe"]
  S0 -->|"proves real deploy overhead"| S1["Slice 1: R1 single-currency (flag OFF)"]
  A0 -->|"parallel prep"| S1
  S1 --> G1{"Gate: FinOps ETL check"}
  G1 --> S2["Slice 2: R2 contract v2"]
  G1 --> S3["Slice 3: R3 reporting (sketched)"]
```

## Sequence (3–5 slices)
| # | Slice | Delivers | Parallel / Gate | Est. elapsed | Pause-safe state |
|---|---|---|---|---|---|
| 0 | **Pipeline probe (zero behavior change)** | Inert metric label through CI -> CAB -> prod; proves real lead time | Gate: staging PAM (`00b-access.md`) | 3–7d `[inferred]`[^est] | Prod unchanged; pipeline & SoD verified |
| 1 | R1 — EUR refund vertical slice | End-to-end flow behind `refund-currency` flag OFF | Parallel build with S0; Gate: CAB 03-31 | 4–8d `[confirmed]`[^est] | Deployed dark; zero user/data impact if paused |
| 2 | R2 — Contract v2 + consumer sync | Additive `RefundResponse` v2 + cache prefix `v2` | Gate: Org search + `team:checkout` sign-off | 8–15d `[inferred]`[^est] | v1 & v2 dual-served cleanly; old clients intact |
| 3 | R3 — Multi-currency reporting | Settlement export (sketched; detail after S1) | Gate: Prod DB RO (`DBA-441`) | 5–10d `[unverified]` | R1+R2 live; FinOps keeps existing CSV macro |

## Actions needed in Week 1
| Action | Unblocks | Lead time | Owner |
|---|---|---|---|
| Complete Privacy PRV-101 + file `DBA-441` | Slice 3 | ~10d `[inferred]` | FDE + DBA Lead (`team:dba`) |
| Confirm `RefundResponse` parser strictness with `team:checkout` | Slice 2 | Unknown `[unverified]` | Eng Lead (`team:payments-eng`) |
| Book 48h CAB peer dry-run for Slice 0 | Slice 0 | 10 biz days `[confirmed]`[^cc] | Release Lead (`team:release-mgmt`) |

## Calendar constraints
| Constraint | Window | Effect | Confidence |
|---|---|---|---|
| Production deploy window | Thursdays 06:00 UTC | Up to 5 biz days wait per slice | `[confirmed]`[^cc] |
| Quarter-end financial close | 2026-03-30 – 2026-04-02 | No non-emergency prod deploys | `[confirmed]`[^cc] |
| Mid-Q2 platform upgrade | Late May (TBD) | Potential 48h freeze affecting Slice 3 | `[unverified]` |

## What would change this plan
| # | Trigger condition | Impact & branch |
|---|---|---|
| 1 | `finops-batch` parses `refunds` positionally | Slice 2 requires coordinated ETL release; +2w + parent/child CAB |
| 2 | Slice 0 deploy path exceeds 7 biz days | Re-estimate all slices immediately via `escalation-and-renegotiation` |
| 3 | `DBA-441` denied | Descope Slice 3 or switch to staging-verified batch export |

## Not planned yet & next re-plan
- Slice 3 implementation details and Slice 4 flag cleanup stay sketched until **post-Slice-0 checkpoint (2026-03-20)**.

## Gaps and unknowns
- Mid-Q2 freeze dates are `[unverified]` — owner: Release Manager (`team:release-mgmt`).
- Prototype transition requirements (`engage/transition-*.md`) not applicable for this brownfield scope.

## Related concepts
- [Feasibility probe](./04-feasibility.md)
- [Estimate](./05b-estimate.md)
- [Change control](./08b-change-control.md)
````

## Common traps

- **Stuffing real business logic or schema locks into Slice 0** — keep Slice 0 strictly zero-behavior-change.
- **Horizontal slicing** ("all migrations, then all backend") that leaves no pause-safe state.
- **Unverified calendar dates presented as facts** or **planning 12 slices deep** without a re-plan trigger.
