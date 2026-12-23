---
name: escalation-and-renegotiation
description: "Draft an evidence-backed, one-screen escalation or scope-renegotiation decision brief with Option 0 (status quo), concrete trade-off options, a recommendation, a decision deadline, and default action if unanswered. Use at first suspicion that a plan is slipping, a blocker passes its date, or scope/safety is at risk. Not for routine status updates (stakeholder-brief), local technical ADRs, or sending unauthorized external messages."
---

# Escalation and renegotiation

Saying the difficult thing early, with evidence and options, in a way that gets acted on.

## Why this exists

Engagements are rarely judged on code quality alone — they are judged on whether decision-makers felt informed while options still existed. Two failures ruin trust: **waiting until certainty** (spending options that belonged to the sponsor until they expire) and **escalating without evidence or options** (transferring homework upward). Raising a clearly labelled early signal with grounded facts and a recommended choice preserves options and builds credibility.

## When this applies / when it doesn't

**Applies:** Plan is no longer achievable; a blocker or dependency passed its expected date; a requirement is unbuildable or wrong; asked to commit to an undeliverable date; a mandatory quality/safety control is being deprioritized — **at first suspicion, not certainty**.
**Does not apply:** Normal variance absorbed without visible impact; technical decisions within your own remit (write an ADR); routine status updates with no decision needed (`stakeholder-brief`); escalating before spending an hour verifying facts.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Read `../_shared/comms-register.md` before writing for anyone above tech lead.

- `<workspace>/00-engagement.md` — who holds authority over scope, dates, or cross-team blockers
- The evidence artifact (`04-feasibility.md`, `05b-estimate.md`, `00b-access.md`, `06-blast-radius-*.md`, etc.) — if missing, gather 1 hour of grounded evidence first; never escalate from an empty workspace.

**Draft-only / explicit send-authorization guardrail:** Always produce the escalation brief as a **draft** first. Never send emails, chat escalations, ticket reassignments, or scope-change notices without explicit user authorization of the exact action, wording, and recipients.

## Procedure

### 1. Ground the facts in one hour

Verify what is blocked or changed, what dates/scope/risks it moves, what you already tried, and exact artifact citations. Label honestly whether the signal is **`suspicion` (`[inferred]`)** or **`confirmed` (`[confirmed]`)**.

### 2. Pitch to the real decision-maker, about the work

Route to whoever controls the lever: delivery lead moves dates; sponsor cuts scope; functional head unblocks another team; control owner decides compliance exceptions. Frame strictly around facts and dates — never blame people. Use inverted pyramid (`../_shared/comms-register.md`): verdict/recommendation first, facts second, detail last.

### 3. Present Option 0 (Status Quo) + concrete levers + one recommendation

Always include **Option 0 (Status Quo / Do Nothing)** so the cost of inaction is explicit, plus 2–3 real options using standard levers (reduce scope — usually strongest, move date, change approach, remove blocker, or defer *non-mandatory* work with named risk owner). Pick **one recommended option** — never hand back an unranked menu.

### 4. Set `Decision needed by` + default action if unanswered

State an exact deadline tied to the real cliff (e.g., CAB submission cutoff) and the **default action you will take if no reply arrives by that deadline** so silence cannot silently derail the schedule.

### 5. Respect control boundaries and record the outcome

If overridden on a delivery trade-off by an authorized owner, record the decision factually (never defensively) and execute cleanly. For **safety, legal, security, or data-protection controls**, delivery authority cannot override them — pause the affected action and escalate to the control owner; proceed only on resolution or a documented policy-permitted exception with scope and expiry.

**Stop** when the concise 1-screen draft brief (with citations, Option 0 + active options, recommendation, `Decision needed by`, default action, and gaps) is saved for user review — **do not send until explicitly authorized**.

## Output template

Keep the body **one screen (~250–350 words)**. Write to `<workspace>/briefs/<YYYY-MM-DD>-escalation-<topic>.md` (and link from `00-engagement.md`):

````markdown
---
type: Stakeholder Brief
title: Escalation — <topic>
description: Early decision brief on <issue> with Option 0, trade-off options, recommendation, and decision deadline.
tags: [escalation, renegotiation, decision]
status: draft
generated:
  by: fde-skills/escalation-and-renegotiation
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: blast
    resource: /06-blast-radius-refund-currency.md
    title: Blast radius assessment
  - id: cc
    resource: /08b-change-control.md
    title: Change control schedule
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "CAB cutoff and chase dates confirmed; Team D parser impact unverified"
x-fde-owner: "team:fde-delivery"
x-fde-skill: escalation-and-renegotiation
---

# Escalation — <topic> *(DRAFT — pending send authorization)*

**To:** Delivery Sponsor (`team:sponsor`), Eng Lead (`team:payments-eng`) · **Signal:** `confirmed` blocker (`[confirmed]`[^cc])
**Decision needed by:** **2026-03-26 16:00 UTC** (48h before CAB peer dry-run)
**Default if unanswered:** Hold R2 out of the 2026-03-31 CAB pack and proceed with Option 1 (R1 only) to protect the April 16 release window.

## Recommendation
**Approve Option 1:** Ship R1 (EUR refunds) on **2026-04-16** and move R2 (contract v2) to the **2026-04-30** window so unconfirmed cross-team contract risk cannot block core delivery.

## Facts
- R2 modifies `RefundResponse`, whose cross-repo consumers remain `[unverified]` (`06-blast-radius-refund-currency.md`)[^blast].
- `team:checkout` was contacted on 2026-03-12 and 2026-03-18 with no parser confirmation yet `[confirmed]`.
- Hard CAB cutoff is **2026-03-31**; missing it slips the entire release by 14 days `[confirmed]`[^cc].

## Options
| # | Option | Consequence | Rec |
|---|---|---|---|
| 0 | **Status quo (wait for reply)** | High risk of missing 03-31 CAB; whole release slips to 04-30 | |
| 1 | **Descope R2 to next window; ship R1 now** | Core EUR refunds ship on time; R2 lands +14d after confirmation | **Yes** |
| 2 | **Executive unblock of `team:checkout` by 03-25** | Keeps full scope on 04-16 only if parser is confirmed non-strict | |

## Decision log *(complete after response)*
- **Decided:** *pending* · **By:** *pending* · **Accepted risk:** *pending*

## Gaps and unknowns
- Whether `team:checkout` enforces strict JSON deserialization on `RefundResponse` is `[unverified]`.

## Related concepts
- [Blast radius](/06-blast-radius-refund-currency.md)
- [Change control](/08b-change-control.md)
````

## Common traps

- **Sending an escalation draft without explicit user authorization** of action and recipients.
- **Omitting Option 0 (Status Quo)** or **omitting `Decision needed by` + default action**, letting indecision silently break the schedule.
- **Waiting for 100% certainty** or **writing a 3-page essay** instead of a 1-screen decision brief.
- **Letting delivery authority override a mandatory security, legal, or safety control.**
