---
name: solution-design
description: "Generate genuinely distinct technical alternatives — including do-nothing and solve-outside-the-system — evaluate them on a 6-axis constraint matrix, recommend one, and record why others lost as an OKF Architecture Decision Record (adr/NNNN-<slug>.md). Use when a selected requirement has multiple plausible architectures or a pre-made design needs checking. Not for picking which problem to solve (use-case-selection) or trivial single-option edits."
---

# Solution design

Choosing an approach against *this* organization's constraints — and recording why the alternatives lost.

> **Fast-path / Timeboxed (reversible local decision, <25 min):** State the single question (Step 1), compare 2 real options + Do Nothing on the 6-axis matrix (Steps 2–3), record the recommendation, rejection reasons, and revisit trigger in the ADR (Steps 5–6). Reserve deep multi-team RFC circulation for one-way doors.

## Why this exists

FDEs face two design traps: **single-option design** (the first workable idea wins unexamined) and **imported defaults** (bringing a pattern that worked elsewhere without checking whether local constraints match).

Writing down genuinely distinct alternatives — and the specific, checkable reasons rejected options lost — prevents a future engineer from re-proposing a dead end a year after you leave.

## When this applies / when it doesn't

Use when a chosen requirement has multiple plausible approaches, a pre-packaged design arrived inside requirements, or a decision involves contracts, schemas, vendors, or hard-to-reverse boundaries.

Skip when choosing *which customer problem* to pursue (`use-case-selection`), for one obvious reversible implementation, or when an authorized owner already locked the decision (record as a constraint and move on).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/03-requirements.md` — functional requirements and pushed-down designs
- `<workspace>/04-feasibility.md` — code reality and spotted options
- `<workspace>/03b-nfrs.md`, `<workspace>/02b-ownership.md`, `<workspace>/06-blast-radius-*.md` *(when available)*

## Procedure

### 1. Frame the decision as one precise question

Write a single question (*"How should refund currency be stored and propagated to downstream consumers?"*, not *"Refund design"*). If you cannot state one question, split bundled decisions so good parts are not rejected with bad ones.

### 2. Generate genuinely different options (no strawmen)

Produce at least three options that differ in **approach**, not minor parameters. Always evaluate:
- **Do nothing** — what happens if we do not build this?
- **Solve outside this system** — config, scheduled query, manual runbook, or another team's existing service.
- **Technical alternatives** — bracket the recommendation (a cheaper/simpler option and a fuller/costlier option) so trade-offs are explicit.

### 3. Evaluate on the 6-axis constraint matrix

Score options against **real established constraints** (not textbook slogans):
1. **Feasibility & effort** (grounded in `04-feasibility.md` and `blast-radius`)
2. **NFR & security fit** (measured targets in `03b-nfrs.md`; route complex trust boundaries to `security-architecture-review`)
3. **Reversibility** (two-way door vs one-way door — published contracts, migrations, vendor lock-in)
4. **Team maintainability** (can *this* owning team operate and modify it after handover?)
5. **Coordination & calendar** (cross-team owners from `02b-ownership.md`, freeze windows, `delivery-plan`)
6. **Ops & failure mode** (what breaks at 02:00, blast radius, recovery mechanics)

### 4. Recommend one option and record checkable rejection reasons

Take a clear stance — never hand an undecided menu back to the reader. For each rejected option give a **checkable** reason (*"Requires 3-team contract migration during Q4 freeze"*, never *"Too complex"*). Capture any useful idea **grafted** from a losing option.

### 5. Number and write the ADR cleanly

**Check `<workspace>/adr/` before numbering** so sequential IDs never collide:

```bash
ls -1 <workspace>/adr/ 2>/dev/null | sort | tail -5
```

Never delete an old ADR; supersede it by setting `status: deprecated` and `superseded_by: ./NNNN-new-slug.md` on the old file and linking both. If the chosen design changes a published API or event schema, follow with `contract-design` *(fde-platform)*; feed sequencing and lead times into `delivery-plan` and `blast-radius`.

### 6. Draft circulation before building

Draft a review request for the deciders and consulted roles in `02b-ownership.md` (send only with explicit user authorization). An ADR reviewed before coding is a design discussion; after coding it is rationalization. If a consulted team does not respond, record who was asked and when, then proceed transparently.

**Stop** once the ADR is numbered without collision, includes the 6-axis constraint comparison matrix, states the recommendation, specific rejection reasons, consequences, and revisit trigger, and the review request draft is ready. Do not write production code inside design exploration.

## Output template

Write to `<workspace>/adr/NNNN-<slug>.md`:

```markdown
---
type: Decision Record
title: ADR-0004 — Persist Refund Currency Additively on Refunds Table & Existing Event
description: Architecture decision choosing additive nullable column and backward-compatible event field over a new Kafka topic.
tags: [adr, solution-design, payments, schema, events]
status: draft
generated:
  by: fde-skills/solution-design
  at: "2026-03-15T11:30:00Z"
sources:
  - id: reqs
    resource: /03-requirements.md
    title: Requirements Specification
  - id: feas
    resource: /04-feasibility.md
    title: Feasibility Assessment
  - id: nfrs
    resource: /03b-nfrs.md
    title: NFR Baseline
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Code landing zone and additive schema impact [confirmed]; Team D strict-parser risk [unverified]."
x-fde-owner: "team:payments-eng"
x-fde-skill: solution-design
---

# ADR-0004 — Persist Refund Currency Additively on `refunds` and `refund.processed`

## Executive Verdict
**Recommendation: Option A (Additive column + optional event field behind feature flag).** It satisfies R1/R2 within a single team's codebase, stays fully reversible during rollout, and avoids the 6-week multi-team consumer migration required by Option B (new Kafka topic) `[confirmed]`[^feas]. Revisit if `team:consumer-d` proves unable to tolerate optional JSON fields.

## Question & Context
**Question:** How should refund currency be persisted and propagated to downstream finance reconciliation?
**Context:** Ticket PAY-418 suggested a new Kafka topic, but `03-requirements.md` establishes the real need is carrying original order currency without breaking 4 existing consumers or missing the Q2 freeze window (`03b-nfrs.md`, `04-feasibility.md`)[^reqs][^feas].

## Constraint Comparison Matrix (6 Axes)
| Axis | Option A: Additive Column + Optional Field *(Recommended)* | Option B: New `refund.v2` Kafka Topic | Option C: Do Nothing (Manual Recon) |
|---|---|---|---|
| **Feasibility & effort** | 5 files, 1 team, ~3d `[confirmed]`[^feas] | New topic + 4 consumer migrations (~6w) | 0 eng effort |
| **NFR & security fit** | Meets p95 <1s & N3 audit; no new PII | Meets NFRs; duplicates PII retention surface | Fails finance reconciliation SLA |
| **Reversibility** | **Two-way door** (flag OFF + nullable col) | **One-way door** (dual-topic cutover) | Reversible |
| **Team maintainability** | Matches existing Flyway + Spring idiom | Splits refund logic across 2 topics | High manual ops toil (185h/mo) |
| **Coordination & calendar** | 1 DBA ticket + consumer notice (`delivery-plan`) | 4 teams + CAB + misses Q2 freeze | None |
| **Ops & failure mode** | Low risk; worst case strict consumer parser rejects optional field | Dual-write drift between v1/v2 topics at 02:00 | Silent currency drift at month-end |

## Decision & Rejection Reasons
- **Chosen — Option A:** Additive nullable `currency` column (`V219`), optional JSON field on `refund.processed` (`contract-design` *(fde-platform)*), gated by `refund-currency` flag.
- **Rejected — Option B (New Kafka topic):** Requires 4 downstream teams to migrate before Q2 freeze and introduces dual-write topic drift with zero functional benefit over an optional field.
- **Rejected — Option C (Do nothing):** Leaves 185h/mo of manual exception handling growing with EU expansion.
- **Grafted from Option B:** Added explicit schema-version header `schema_version: "1.1"` on `refund.processed` for future evolution.

## Consequences & Revisit Trigger
- **Accepted:** Pre-migration rows remain `NULL` (defaulting to `USD` per AC-3).
- **Follow-on:** Run `blast-radius`, `contract-design` *(fde-platform)*, `security-architecture-review`, and schedule DBA gate in `delivery-plan`.
- **Revisit if:** `team:consumer-d` confirms a strict schema parser that breaks on additive optional fields.

## Gaps and unknowns
- Decider sign-off from `team:payments-eng` Lead and `team:platform` Architect is `[unverified]` — review draft queued 2026-03-15.

## Related concepts
- Requirements: [03-requirements.md](/03-requirements.md)
- Feasibility: [04-feasibility.md](/04-feasibility.md)
- NFRs: [03b-nfrs.md](/03b-nfrs.md)
- Next: `blast-radius`, `contract-design` *(fde-platform)*, `security-architecture-review`, `delivery-plan`

[^reqs]: Requirements Specification (`/03-requirements.md`).
[^feas]: Feasibility Assessment (`/04-feasibility.md`) against `payments-api@a3f9c1`.
```

## Common traps

- **Manufacturing strawmen** or forgetting **Do nothing** and **Solve outside this system**.
- **Using "too complex" as a rejection reason** instead of a specific, checkable constraint.
- **Under-weighting ops/failure mode and post-handover maintainability** by the customer's owning team.
- **Writing the ADR after coding** or skipping the `<workspace>/adr/` numbering check.
