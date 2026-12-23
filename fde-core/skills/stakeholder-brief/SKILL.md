---
name: stakeholder-brief
description: "Draft a concise, one-screen (~90-second) executive or delivery-lead brief translating technical artifacts into what changed, business impact, residual risk, one clear ask, and a default action if undecided. Use at phase boundaries, for sponsor updates, or to deliver bad news early. Not for peer engineering specs, formal CAB submissions (release-readiness), or full plan resets (escalation-and-renegotiation)."
---

# Stakeholder brief

Making technical facts actionable in ninety seconds for readers who will not open the underlying artifacts.

## Why this exists

Workspace artifacts are long and cited for engineers; sponsors and delivery leads need to know *what changed* and *what decision they need to make*. Because an FDE arrives with no prior track record, stakeholders calibrate trust on how cleanly and honestly you communicate long before they inspect your code.

## When this applies / when it doesn't

Use at phase boundaries (after recon, feasibility, verification, or rollout readouts), when a sponsor or delivery lead needs an update or decision, during incident comms cadence, or when delivering bad news early.

Skip for engineering peers (send the artifact directly), when nothing changed and no decision is needed, or for formal CAB submissions (`release-readiness`). If the plan is no longer achievable, run `escalation-and-renegotiation` first and use this skill as the communication vehicle.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md`, and read `../_shared/okf-conventions.md` (minimal frontmatter + one-screen body rule for `Stakeholder Brief`) and `../_shared/comms-register.md` (the four reader profiles, inverted pyramid, quantify-or-label discipline, and bad-news structure — follow them directly rather than duplicating their rules here).

## Procedure

### 1. Pick one target reader and what they can actually act on

Match the framing to the specific reader profile in `../_shared/comms-register.md` (Tech Lead, Delivery Lead/EM, or Executive Sponsor). Write toward the exact decision or blocker this person controls. If two audiences need different actions from the same facts, write two separate one-screen briefs rather than one merged wall of text.

### 2. Apply the inverted pyramid and lead with the delta

Follow `../_shared/comms-register.md`: put the **Recommendation first** (assuming the reader stops after paragraph one), then open `## What changed` with what moved since the last update. If a date slipped, state it in the very first sentence.

### 3. Quantify or label uncertainty in plain language

Translate artifact confidence tags into plain speech (*"confirmed in code"*, *"estimated — not yet load-tested"*, *"unknown until Team D replies"*) and state what closes each uncertainty (`../_shared/comms-register.md`). Never hide residual risk — experienced sponsors trust briefs that name it plainly.

### 4. Deliver bad news early using the four-part frame

Never wait for a perfect fix while burning someone else's calendar options. Use the structure in `../_shared/comms-register.md`: **what changed → what it means → what I recommend → what I need from you**.

### 5. Ask for exactly one thing — with a default if undecided

Name **one** blocking ask (who, what, by when) and include **`Default if undecided by <date>`** so silence does not stall delivery (e.g., *"If undecided by Friday 17:00 UTC, we will proceed with scoping reporting out of v1 so engineering can lock the Q2 build."*). Multiple unranked asks typically yield zero replies.

### 6. Keep the body to one screen (~250–350 words) and run the 5-point Stop check

Link underlying workspace artifacts for depth instead of pasting tables. Prepare as a **draft**; send only with explicit user authorization for the action and recipients.

**Stop** only when all 5 self-check criteria pass:
1. Recommendation is complete in the first two sentences.
2. What changed (and any schedule impact) appears immediately after, with no preamble.
3. Every risk or metric is quantified or explicitly labeled as uncertain.
4. Exactly one ask is named with owner, deadline, and **`Default if undecided by <date>`**.
5. The body fits one screen (~250–350 words) and links source artifacts.

## Output template & worked example

Write a draft to `<workspace>/briefs/<date>-<topic>.md` with minimal OKF v0.3 frontmatter and a concise one-screen body:

```markdown
---
type: Stakeholder Brief
title: Multi-Currency Refunds — Feasibility Brief (2026-03-26)
description: One-screen feasibility brief recommending scoping daily finance reporting out of Release 1.
tags: [brief, feasibility, scope-decision, payments]
status: draft
generated:
  by: fde-skills/stakeholder-brief
  at: "2026-03-26T09:00:00Z"
sources:
  - id: feas
    resource: /04-feasibility.md
    title: Feasibility Assessment
  - id: blast
    resource: /06-blast-radius-refund-currency.md
    title: Blast Radius Analysis
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Code feasibility and missing historical currency [confirmed]; Team D consumer compatibility [unverified]."
x-fde-owner: "team:delivery"
x-fde-skill: stakeholder-brief
---

# Multi-Currency Refunds — Feasibility Update (2026-03-26)

**For:** Delivery Lead (`team:delivery`) · **From:** FDE · **Read time:** ~90 seconds

## Recommendation
Proceed with three of the four requirements in Release 1, and move the fourth (daily finance report history) to Phase 2. The reporting gap is missing historical data, not an engineering delay, and keeping it in scope puts the Q2 date at risk.

## What changed
We grounded the spec in `payments-api@a3f9c1` `[confirmed]`[^feas]. Three requirements land cleanly in 5 well-tested files; the reporting requirement cannot be fulfilled as assumed.

## Why it matters
- **No historical data:** Currency was never stored on prior refunds and cannot be backfilled from existing records `[confirmed]`[^feas].
- **Clean core path:** The remaining three requirements have strong unit coverage and stay inside `team:payments-eng` `[confirmed]`[^feas].

## What I need from you
- **Decision:** Confirm moving daily finance report history to Phase 2 (`team:delivery` + `team:finance-ops`) by **Friday 2026-03-27 17:00 UTC**.
- **Default if undecided by 2026-03-27:** We will freeze Release 1 scope on R1–R3 to hold the Q2 DBA review slot; keeping reporting in scope shifts delivery by >= 3 weeks.

## Residual Risk
One downstream consumer (`team:consumer-d`) has not replied since 2026-03-12 `[unverified]`[^blast]. The event field is optional and backward-compatible `[inferred]`, but a strict parser would need a coordinated deploy. Escalating this week.

## Related concepts
- Feasibility: [04-feasibility.md](/04-feasibility.md) · Blast radius: [06-blast-radius-refund-currency.md](/06-blast-radius-refund-currency.md)

[^feas]: Feasibility Assessment (`/04-feasibility.md`, `payments-api@a3f9c1`).
[^blast]: Blast Radius Analysis (`/06-blast-radius-refund-currency.md`).
```

## Common traps

- **Exceeding one screen**, pasting raw artifacts with a summary bolted on top, or repeating `../_shared/comms-register.md` rules as prose inside the brief.
- **Omitting `Default if undecided by <date>`** or bundling four competing requests.
- **Sending without explicit authorization** or briefing when nothing changed.
