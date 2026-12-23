---
name: use-case-selection
description: "Compare competing customer problems or candidate initiatives against hard constraints, data readiness, sponsorship, AI-vs-deterministic fit, and time to first value, recommending where to start (discovery/opportunities.md). Use when several opportunities compete and no problem is chosen. Not for code-level feasibility of a chosen spec (feasibility-probe), architecture trade-offs (solution-design), or task sequencing (delivery-plan)."
---

# Use case selection

Choose a problem worth solving — and prove why it beats both competing candidates and doing nothing.

## Why this exists

Forward-deployed engagements frequently open with a broad executive mandate ("find high-ROI automation across Finance") or five competing team wishlists — often including a pre-mandated executive pet project with no data access and no operational owner. Starting code on the loudest request wastes weeks before discovering the problem was blocked on governance or trivial to solve without software.

This skill filters candidates through hard constraints first, applies an honest **AI-vs-deterministic** lens, stress-tests pre-mandated projects diplomatically, and recommends a bounded first slice with a measurable exit signal.

## When this applies / when it doesn't

Use when facing a broad mandate, competing requests from multiple teams, or an unverified priority shortlist. A legitimate outcome is recommending a short discriminating investigation or deferring all candidates.

Skip once the problem is already selected and specified: use `feasibility-probe` to ground a chosen spec in code, `solution-design` to compare implementation architectures, and `delivery-plan` to sequence agreed work.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- Bounded candidate list, constraints, and decision authority from `<workspace>/00-engagement.md`
- `discovery/workflow-*.md` (`workflow-discovery`) *(optional)* — observed pain, volume, and exception rates
- Any existing operational metrics, governance rules, or `data-readiness` *(fde-data)* notes

Missing evidence becomes an explicit unknown to investigate — never invent precision to rank candidates.

## Procedure

### 1. Normalize every candidate into a problem (plus `Do nothing`)

Assign each candidate a stable ID, affected user role, observable pain, current workaround, and desired outcome. Strip pre-packaged technology solutions (*"build an AI copilot"*) back to the underlying user pain. Always include **`U0 — Do nothing / improve existing process`** as the baseline comparator.

### 2. Run the 3-tier hard-constraint gate before scoring

A high projected ROI never overrides a hard blocker. Place every candidate into one of three tiers first:

| Tier | Criteria | Disposition |
|---|---|---|
| **Ready** | Accountable operational owner exists; lawful data/access path confirmed or <=2w lead time; measurable baseline reachable; bounded first slice exists | Eligible for **Pursue** |
| **Investigate** | Promising impact, but 1–2 load-bearing unknowns (data quality, access lead time, true case volume) block sizing | Run bounded timeboxed probe (`data-readiness` *(fde-data)*, `workflow-discovery`, or `rapid-prototype` *(fde-engage)*) |
| **Blocked** | No lawful data route, no owner able to adopt the output, or prohibited by non-negotiable regulatory/security control | **Defer / Reject** until named blocker clears |

### 3. Apply the AI-vs-deterministic filter and the pre-mandated "pet project" test

- **AI-vs-deterministic filter:** Before selecting an LLM/agent candidate, check whether a deterministic rule, SQL query, API integration, or UI validation resolves >=80% of the pain cheaper, faster, and with zero hallucination risk. Only route genuinely unstructured/judgment-heavy candidates to `ai-workflow-design` *(fde-ai)*.
- **Pre-mandated "pet project" test:** When an executive already favors a specific candidate, do **not** dismiss it or rubber-stamp it. Score it on the exact same rubric, show explicitly which hard constraint or data gap puts it in **Investigate** or **Blocked**, and pair it with either (a) the exact de-risking prerequisite needed to unblock it, or (b) a smaller Ready first slice that builds credibility while prerequisites clear.

### 4. Compare robustly without hiding uncertainty in fake weights

Prefer transparent qualitative/ordinal comparison (impact & frequency, data/access readiness, sponsor & adoption, provisional feasibility/time, controls/risk, confidence) over opaque weighted totals. If stakeholders insist on numeric weights, record who set them and verify whether reasonable weight changes flip the winner. Distinguish **highest long-term value** from **best first slice**.

### 5. Recommend a first move and route downstream

Assign **Pursue**, **Investigate**, **Defer**, or **Reject** to every candidate (including `U0 — Do nothing`), with specific revisit conditions. For the winning candidate, define the bounded first slice, success signal, owner, and next skill: `outcome-measurement` (baseline), `requirements-to-spec` (spec), `data-readiness` *(fde-data)*, `rapid-prototype` *(fde-engage)*, or `ai-workflow-design` *(fde-ai)*. Draft the decision brief (`stakeholder-brief`); send only with explicit authorization.

**Stop** once every candidate (plus `Do nothing`) has a 3-tier readiness classification, AI-vs-deterministic check, clear disposition with revisit trigger, and checkable next action. Do not commit to delivery dates before `feasibility-probe` and `estimation`.

## Output template

Write `<workspace>/discovery/opportunities.md` (preserving prior decision records on revision):

```markdown
---
type: Discovery Record
title: Use Case Selection — Finance Operations Automation Shortlist
description: Constraint-gated comparison of three Finance candidates plus Do Nothing, recommending deterministic refund automation first.
tags: [discovery, prioritization, use-case-selection, finance]
status: draft
generated:
  by: fde-skills/use-case-selection
  at: "2026-03-12T16:00:00Z"
sources:
  - id: charter
    resource: /00-engagement.md
    title: Engagement Charter
  - id: wf-refund
    resource: /discovery/workflow-refund-exceptions.md
    title: Workflow Discovery — Refund Exceptions
x-fde-engagement: finance-ops-modernization
x-fde-source-revision: "no repository yet"
x-fde-confidence: "U1 pain, volume, and data path [confirmed] via workflow discovery; U2/U3 data readiness [unverified]."
x-fde-owner: "team:finance-sponsor"
x-fde-skill: use-case-selection
---

# Opportunity Selection — Finance Operations Shortlist

## Executive Verdict
**Recommendation: Pursue U1 (Deterministic EUR/GBP Refund Currency Automation) as First Slice**, place executive-favored **U2 (AI Dispute Resolution Agent)** in **Investigate** pending a 5-day `data-readiness` *(fde-data)* & `rapid-prototype` *(fde-engage)* check, and **Defer U3**. U1 resolves 80%+ of measured monthly rework without LLM risk `[confirmed]`[^wf-refund] and reaches production inside Q2.

## Candidates & AI-vs-Deterministic Filter
| ID | User & Problem | Desired Outcome | AI vs Deterministic | Readiness Tier |
|---|---|---|---|---|
| **U0** | Baseline: Do nothing (keep manual spreadsheet recon) | Zero build cost; 185h/mo manual toil persists | Deterministic (manual) | Baseline |
| **U1** | Finance Ops manually fixes EUR/GBP refund currency mismatches (1,180/mo) | Persist & propagate original order currency | **Deterministic** (DB + API rule covers 95%) | **Ready** |
| **U2** | *(Pre-mandated)* Analysts draft responses to complex merchant chargebacks | Cut drafting time by 50% | **AI-suitable** (unstructured evidence PDFs → `ai-workflow-design` *(fde-ai)*) | **Investigate** |
| **U3** | Treasury forecasts daily multi-bank liquidity | Automated daily cash forecast | Deterministic / ML | **Blocked** (no bank feed API access for 6mo) |

## Constraint-Gated Comparison
| ID | Impact / Freq | Data & Access | Sponsor & Adoption | Provisional Time | Risk & Controls | Confidence |
|---|---|---|---|---|---|---|
| U0 | -185h/mo ongoing | Existing | Default | 0w | Silent month-end drift | `[confirmed]`[^wf-refund] |
| U1 | High (1,180/mo) | In-house DB ready | Strong (`team:finance-ops`) | ~4–6w *(provisional)* | Low (additive schema) | `[confirmed]`[^wf-refund] |
| U2 | Medium (140/mo) | Unclear PDF quality & PII rules | Exec sponsor; ops skeptical | Unknown | High (PCI/PII in LLM + action safety) | `[unverified]` |
| U3 | High | **Hard blocker:** vendor contract Q4 | Treasury Lead | >6mo | Medium | `[inferred]` |

## Dispositions & Revisit Conditions
| ID | Disposition | Rationale | Revisit Condition |
|---|---|---|---|
| **U0** | **Reject** | Uncontrolled manual rework scales with EU growth | If EU volume freezes |
| **U1** | **Pursue** | Only **Ready** candidate; deterministic, measurable, strong ops owner | Re-check if `feasibility-probe` reveals hidden rewrite |
| **U2** | **Investigate** | Pre-mandated pet project lacks confirmed clean corpus & PII sign-off | After 5-day `data-readiness` *(fde-data)* + `security-architecture-review` |
| **U3** | **Defer** | Hard external bank-API dependency | Once bank feed contract signed |

## Recommended First Slice (U1)
- **Owner:** `team:finance-ops` · **Decider:** `team:finance-sponsor` (target decision: 2026-03-16)
- **First slice:** Persist original order currency on EUR/GBP full refunds; target >=75% straight-through rate.
- **Next steps:** `outcome-measurement` (lock baseline) → `requirements-to-spec` → `feasibility-probe` (before committing dates).

## Gaps and unknowns
- Chargeback PDF redaction and ground-truth label availability for U2 are `[unverified]` — owner `team:data-eng` to run 5-day `data-readiness` *(fde-data)* spike.

## Related concepts
- Charter: [00-engagement.md](/00-engagement.md)
- Workflow evidence: [workflow-refund-exceptions.md](/discovery/workflow-refund-exceptions.md)
- Next: `outcome-measurement`, `requirements-to-spec`, `data-readiness` *(fde-data)*, `rapid-prototype` *(fde-engage)*, `ai-workflow-design` *(fde-ai)*

[^wf-refund]: Workflow discovery observations for refund exceptions (`/discovery/workflow-refund-exceptions.md`).
```

## Common traps

- **Rubber-stamping a pre-mandated pet project** or rejecting it without showing the exact blocking constraint.
- **Forcing an LLM/agent onto a deterministic problem** where a schema/API rule is cheaper, safer, and faster.
- **Omitting `Do nothing`**, letting weighted scores hide a hard data/control blocker, or committing delivery dates before `feasibility-probe`.
