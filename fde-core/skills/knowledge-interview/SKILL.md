---
name: knowledge-interview
description: "Prepare targeted questions for a short session with a system expert or long-tenured engineer and convert recollections into attributed, confidence-tagged workspace artifacts. Use before or after meeting an SME when code cannot explain why something exists, during handovers, or to close unverified technical gaps. Not for mapping human business processes (workflow-discovery) or formal scope/acceptance specs (requirements-to-spec)."
---

# Knowledge interview

Getting what isn't written down — without wasting an expert's forty minutes.

> **Fast-path — Already had the meeting?** Skip Steps 1–3 and jump directly to **Step 4** (tag observed vs designed/assumed), **Step 6** (propagate cited findings into target artifacts), and **Step 7** (draft read-back confirmation). Never leave raw call notes unattributed or unverified.

## Why this exists

The most valuable source in a legacy organization is a long-tenured engineer or system owner. They know why the retry count is three, which tenant a special branch serves, and which `payments-*` service actually settles funds. You will get forty minutes of their time, probably once.

Two failures dominate: opening with "can you walk me through the system?" (forty interesting minutes answering none of your blockers), and treating confident human recollection as confirmed fact when the system changed underneath their mental model two years ago.

## When this applies / when it doesn't

Use before or after meeting an SME, when repeated `[unverified]` gaps cannot be answered by code, during handover conversations, or for unwritten historical rationale and operational landmines.

Skip when the code already answers the question (grep first), when mapping an end-to-end human business process (`workflow-discovery`), or when writing formal acceptance specifications with a sponsor (`requirements-to-spec`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md`, and follow `../_shared/okf-conventions.md` and `../_shared/evidence-discipline.md`.

- `<workspace>/02-system-map.md` and `[unverified]` gaps from existing artifacts — these *are* your question list
- `<workspace>/02b-ownership.md` — so you ask the right role and respect team etiquette

## Procedure

### 1. Exhaust the code first

Never spend an expert's goodwill on something you could have grepped. Show preparation in the question itself: *"I traced refunds to the event publish at `OrderService.java:132` and found no in-repo consumer — which service subscribes to `OrderPlaced`?"*

### 2. Rank questions into Must / Should / Nice

Assume you get through one-third of your list. Put the 2–3 **Must** questions (blocking, answerable only by this role) first — meetings overrun and experts get paged away. Keep **Should** (derivable at cost) and **Nice** (context) below them.

### 3. Ask questions that force specifics

| Weak | Better |
|---|---|
| "How does payments work?" | "What happens when an authorization times out mid-flight?" |
| "Anything I should know?" | "What's broken here that everyone has learned to work around?" |
| "Is this code still used?" | "When did you last see this path run in production?" |
| "Who owns this?" | "If this breaks at 02:00, whose on-call rotation gets paged?" |

Four high-yield closing questions:
1. *"What would you tell someone about to modify this?"* (landmines)
2. *"What is here for a reason nobody remembers?"* (Chesterton's Fences)
3. *"What did the last person who touched this get wrong?"* (rescue context)
4. *"What are you worried about that nobody is asking you about?"* (often the best answer)

### 4. Separate knowledge from assumption, live

People state three things in the same confident tone: what they **observed recently**, what they **believe**, and what they **designed years ago and assume still holds**. Probe gently as diligence: *"Have you seen that run since last year's migration, or is that how it was originally built?"*

Tag honestly per `../_shared/evidence-discipline.md`: recent observation is `[inferred]` until checked against code or runtime; older design memory is `[unverified]`. Human recollection is **never** `[confirmed]`.

### 5. Capture live and read back before ending

Take structured notes during the call, then spend the last ninety seconds reading back the 2–3 highest-stakes points (*"So changing the event field order breaks `finops-batch` because it parses positionally — did I capture that accurately?"*).

### 6. Propagate into artifacts with role attribution

Findings belong in the artifacts they unblock (`02-system-map.md`, `traces/*.md`, `04-feasibility.md`, `02b-ownership.md`), not stranded in an interview file. Attribute with role alias + date — never personal emails or unapproved PII, and never opinions about colleagues:

- Recent observation: `[inferred: per Platform Lead (team:platform), 2026-03-14]`
- Older design memory: `[unverified: per Platform Lead (team:platform), 2026-03-14 — check current code]`

Then verify load-bearing claims against code/history to upgrade them to `[confirmed]`.

### 7. Draft the read-back loop

Draft a concise read-back summary (*"Here is what I recorded — please correct anything inaccurate"*). Send only with explicit user authorization for the action and recipients.

**Stop** once the session record is written with confidence-tagged answers, load-bearing claims are queued for code verification, target workspace artifacts are updated, and the read-back draft is ready. Do not schedule extra interviews to polish low-impact `[Nice]` items.

## Output template

Write the session record to `<workspace>/interviews/<date>-<role-or-topic>.md` and update affected artifacts:

```markdown
---
type: Discovery Record
title: Knowledge Interview — Platform Lead on Refund Event Consumers
description: Structured SME interview resolving OrderPlaced consumers, retry rationale, and batch landmines.
tags: [interview, sme, payments, landmines]
status: draft
generated:
  by: fde-skills/knowledge-interview
  at: "2026-03-14T15:30:00Z"
sources:
  - id: sme-plat
    resource: "Interview session: Platform Lead (team:platform), 2026-03-14 (35 min)"
    title: Platform Lead SME Interview
  - id: sys-map
    resource: /02-system-map.md
    title: System Map
  - id: commit-retry
    resource: "git:payments-api@8b21f0"
    title: Retry Count Historical Commit
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Retry rationale upgraded to [confirmed] via git commit; positional consumer parsing remains [inferred] pending finops-batch access."
x-fde-owner: "team:fde-delivery"
x-fde-skill: knowledge-interview
---

# Knowledge Interview — Platform Lead (`team:platform`)

## Executive Verdict
A 35-minute session with Platform Lead (`team:platform`, system maintainer) closed two blocking gaps: `OrderPlaced` is consumed by `finops-batch` using positional CSV parsing `[inferred]`[^sme-plat], and the retry count of `3` originated from a 2021 downstream flapping incident `[confirmed]`[^commit-retry]. One unprompted landmine surfaced: `finops-batch` has no Friday-night failure alerting `[inferred]`[^sme-plat].

## Must-Answer Questions
| # | Question | Answer | Confidence | Code Verification |
|---|---|---|---|---|
| 1 | Who consumes `OrderPlaced` (`OrderService.java:132`)? | `finops-batch` nightly job; parses payload fields positionally | `[inferred: per Platform Lead (team:platform), 2026-03-14]`[^sme-plat] | Pending `finops-batch` repo access |
| 2 | Why is `MAX_RETRIES = 3` (`FxClient.java:19`)? | 2021 FX gateway flapping incident; empirical cap | `[confirmed]`[^commit-retry] | Verified in commit `8b21f0` |
| 3 | Is `LegacyRefundAdapter` still live? | Believed retired after 2023 migration | `[unverified: per Platform Lead (team:platform), 2026-03-14]`[^sme-plat] | Must check prod telemetry & routing |

## Volunteered Risks & Landmines
| What | Where | Why It Matters | Confidence |
|---|---|---|---|
| No failure alert on nightly recon | `finops-batch` scheduler | Friday failures go unnoticed until Monday morning | `[inferred]`[^sme-plat] |
| Shared DB connection pool | `payments-db` primary | Batch recon shares pool with live refund API | `[inferred]`[^sme-plat] |

## Artifacts Updated & Read-Back
- Updated `/02-system-map.md` (added `finops-batch` consumer, tagged `[inferred]`) and `/traces/customer-places-order.md` (hop 8).
- **Read-back status:** Draft prepared for `team:platform` (awaiting user authorization to send); live read-back on positional parsing confirmed in call.

## Gaps and unknowns
- Positional parser assumption in `finops-batch` is `[inferred]` — owner `team:fde-delivery` to inspect once access ticket #14 clears (`00b-access.md`).
- Retirement status of `LegacyRefundAdapter` is `[unverified]` — owner `team:payments-sre` to check 30-day invocation metrics.

## Related concepts
- System map: [02-system-map.md](/02-system-map.md)
- Ownership map: [02b-ownership.md](/02b-ownership.md)

[^sme-plat]: Platform Lead (`team:platform`), 35-min interview, 2026-03-14.
[^commit-retry]: `git show 8b21f0` in `payments-api` confirming 2021 FX flapping fix.
```

## Common traps

- **Asking what grep answers** or opening with "walk me through the system."
- **Tagging human memory as `[confirmed]`** — recollection is `[inferred]` or `[unverified]` until verified in code or runtime.
- **Recording personal names/emails or candid colleague opinions** — use role aliases and stick strictly to system facts and decision rights.
- **Leaving notes stranded** instead of updating target artifacts and closing the read-back loop.
