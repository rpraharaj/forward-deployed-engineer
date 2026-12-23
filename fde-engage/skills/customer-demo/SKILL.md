---
name: customer-demo
description: "Prepare, pre-flight, and rehearse a decision-focused customer demo of an existing build with timed scenes, 30s live-failure pivots, and an objection matrix. Use when walking a buyer, architect, or operator through a live build, scripting a 10–45m demo, or planning fallbacks. Not for building a missing slice (rapid-prototype), status briefs without product walkthrough (stakeholder-brief), or operator training (enablement-handoff)."
---

# Customer demo

**Maturity:** Stable procedure for decision-focused demonstrations. Verify audience authority, build version, and pre-flight checks in the target engagement.

## Why this exists

Unrehearsed demos fail in two ways: either an expired SSO token, dirty database state, or live LLM hiccup derails the meeting for ten awkward minutes, or the presenter clicks through twenty features without testing the one decision the audience came to make. Calibrating the flow to the audience, running T-24h and T-15m pre-flight hygiene, keeping a 30-second failure pivot ladder ready, and pre-building an evidenced objection matrix turn a demo from theater into an honest decision gate.

## When this applies / when it doesn't

Use when an existing prototype, staging build, or production feature must be demonstrated to secure a concrete decision (pilot approval, architecture sign-off, workflow feedback, or budget continuation).

- **Nothing runnable exists yet** → use `rapid-prototype` first to build a tested thin slice.
- **Written/verbal update without product walkthrough** → use `stakeholder-brief` *(fde-core)*.
- **Teaching operators to run the system independently** → use `enablement-handoff` *(fde-core)*.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Stakeholder Brief`, `title`, `description`, `tags`, `status` — `draft | rehearsed | live | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use synthetic demo fixtures only; never show real customer PII, live credentials, unrelated client tabs, or candid colleague remarks.
- **Authority & fallback:** Preparing a demo plan grants zero authority to invite attendees, record sessions, or trigger external side effects. Leave the decision status `pending` until the authorized owner actually decides. If other packs are absent, note missing upstream context in `x-fde-confidence` and proceed.

**Skill-specific inputs:** Decision sought, audience archetype and roles, exact time slot, candidate build revision/URL, permitted environment, recording policy, and available backup assets.

## Procedure

### 1. Calibrate to the audience archetype

Never run the same script for executives, architects, and operators. Choose one primary calibration (split sessions if audiences mix):

| Audience | Typical slot | Opening anchor | Must show | Cut immediately if pressed |
|---|---|---|---|---|
| **Executive / Sponsor** | 15 min (10m demo + 5m decision) | Business problem, baseline cost, target decision | 1 end-to-end outcome scene + 1 governed risk/control scene + clear next-gate ask | Deep config screens, schema plumbing, CLI logs |
| **Architect / Security** | 45 min (25m demo + 20m Q&A) | System boundaries, data flow, trust model | Real auth/tenancy boundary, exception/audit trace, failure handling, non-functional limits | Polished landing pages, marketing overview |
| **Operator / End User** | 30 min (20m workflow + 10m critique) | Today's manual pain on a familiar case | Realistic daily task, an ugly edge case, manual override/fallback, turnaround speed | Roadmap slides, abstract architecture |

### 2. Script timed scenes with explicit evidence modes

Structure the slot around 3–4 timed scenes: **Problem baseline** → **Core path** → **Exception & recovery** → **Decision question** (reserve ≥ 25% of the slot for Q&A and decision read-back). For every scene record:
- Operator action and exact synthetic fixture ID.
- Concrete claim being demonstrated (never cite unmeasured ROI savings as fact).
- **Evidence mode:** `Live` | `Simulated stub` | `Recorded (SHA disclosed)` | `Planned (not built)`. Disclose simulated boundaries and version differences *before* showing them.
- **Cut point:** what to skip cleanly if Q&A runs long without losing the decision scene.

### 3. Run the T-24h and T-15m Pre-Flight Hygiene Checklist

Mark every check `passed` or `pending` — never claim a rehearsal occurred if it did not:
- **T-24h:** (a) Verify build SHA matches script and backup recording; (b) dry-run the deterministic **reset script** end-to-end to prove repeatable clean state; (c) confirm all demo fixtures are synthetic (zero PII); (d) verify fallback clip/slides open offline.
- **T-15m:** (a) Refresh SSO / IdP / API tokens and verify session TTL exceeds slot + 30 min; (b) run 1 warm-up call for cold-start services or LLMs/vector indexes; (c) enable Do Not Disturb, close unrelated browser tabs/Slack/email, hide bookmarks bar, verify zoom readability (125–150%); (d) open backup asset in an adjacent muted tab ready for instant switch.

### 4. Enforce the 30-Second Live-Failure Pivot Ladder

Never burn 5 minutes debugging live in front of a customer. Pre-commit to an automatic 3-step pivot:
1. **Level 0 — Live (0–30s):** Execute the scripted step. If an error, spinner, or auth timeout persists past **30 seconds** (or fails twice), stop troubleshooting immediately.
2. **Level 1 — Local replay / verified video (at 30s):** Switch cleanly to the local replay or pre-recorded clip, stating the exact build SHA and any differences from live (*"Staging hit a timeout — switching to our rehearsal recording from commit `a1b2c3d` taken yesterday"*).
3. **Level 2 — Annotated walkthrough + replay follow-up:** If no faithful recording matches the exact feature (e.g., recording predates the feature), skip the unproven claim honestly, walk the annotated diagram/output, and log a follow-up replay slot. Never present an older build as current behavior.

### 5. Prepare the Objection Matrix and capture reactions cleanly

Pre-build answers for the five predictable customer objections — **Accuracy**, **Security**, **Scale**, **Cost**, and **Timeline** — pairing each with confirmed evidence, honest boundary limits, and a follow-up owner. During/after the session, separate **observed customer quotes/reactions** from **presenter interpretation**, ask explicitly *"What missing behavior would block moving to the next gate?"*, and record a decision only when confirmed by the authorized owner.

**Stop** when the script fits the slot, pre-flight checks are logged (marking unrun steps `pending`), every claim has an evidence mode and 30s pivot path, and the decision remains `pending` until actually made.

## Output template

Write `<workspace>/engage/demo-<name>.md` (example populated with synthetic data):

```markdown
---
type: Stakeholder Brief
title: Customer demo — Dispatch cutoff & exception queue (Exec 15m)
description: Rehearsed 15-minute executive demo script, T-24h/T-15m hygiene checklist, 30s failure pivot ladder, and objection matrix.
tags: [engage, demo, dispatch-cutoff]
status: rehearsed
generated:
  by: fde-skills/customer-demo
  at: "2026-06-12T10:00:00Z"
sources:
  - id: staging-build
    resource: "staging-demo@b4d5e6f"
    title: Staging candidate build
  - id: proto-rec
    resource: /engage/prototype-dispatch-cutoff.md
    title: Dispatch cutoff prototype brief
x-fde-engagement: acme-fulfillment
x-fde-source-revision: fulfillment-svc@b4d5e6f
x-fde-confidence: "Core cutoff and fallback scenes [confirmed] in T-24h dry run; T-15m warm-up [unverified: pending live slot]."
x-fde-owner: "team:fde-delivery"
x-fde-skill: customer-demo
---

# Customer demo — Dispatch cutoff & exception queue (Exec 15m)

**Executive Verdict:** Ready for 15-minute Executive Sponsor review (`team:vp-ops`) on build `b4d5e6f` to decide whether to charter a 30-day pilot at Warehouse-North [confirmed: T-24h dry run passed][^staging-build]. ERP fulfillment write-back remains simulated in this environment and is explicitly disclosed before Scene 2.

## Audience calibration and timed script

- **Audience:** Executive (`team:vp-ops`, `team:ops-director`) · **Slot:** 15m · **Decision sought:** Approve 30-day bounded pilot charter (`pilot-design-and-graduation`).

| Min | Scene & operator action | Claim & synthetic fixture | Evidence mode | Cut / 30s pivot |
|---|---|---|---|---|
| 0–2 | Baseline pain (`ORD-SYN-101`) | Current post-pick cancel requires 3 manual calls [inferred: workflow notes] | Slide / summary | Keep fixed |
| 2–6 | Normal cutoff (`ORD-SYN-102`, `16:59Z` vs `17:00Z`) | Deterministic gate splits same-day vs next-day accurately [confirmed][^staging-build] | Live (ERP stubbed) | At 30s → `clip-s2-b4d5e6f.mp4` |
| 6–9 | Exception fallback (`ORD-SYN-105`, ambiguous TZ) | Uncertain AI note routes to `human_review`, never auto-ships [confirmed][^staging-build] | Live | At 30s → annotated screenshot |
| 9–15 | Decision Q&A & next gate | Ask: *"What blocker prevents a 30-day Warehouse-North pilot?"* | Discussion | Never cut below 4 min |

```mermaid
flowchart LR
  L0["Level 0: Live Staging (0–30s)"] -->|"Error or stall >30s"| L1["Level 1: Disclosed Replay (SHA b4d5e6f)"]
  L1 -->|"Feature not in recording"| L2["Level 2: Annotated Walkthrough + Log Replay Slot"]
```

## Pre-flight hygiene checklist

| Gate | Check | Status | Owner |
|---|---|---|---|
| T-24h | Build SHA matches clip; reset script `./scripts/reset_demo.sh` verified; synthetic fixtures only | `[confirmed]` Pass | `team:fde-delivery` |
| T-15m | SSO token refreshed (TTL >60m); 1 LLM warm-up call; DND on; tabs/PII cleared; backup tab open | `[unverified]` Pending | `team:fde-delivery` |

## Objection matrix

| Dimension | Likely objection | Evidenced response & honest limit | Follow-up owner |
|---|---|---|---|
| **Accuracy** | "Will AI auto-release bad orders?" | Ambiguous inputs abstain to `human_review` [confirmed]; full 200-case eval pending pilot. | `team:fde-ai` |
| **Security** | "Is real customer PII in the demo?" | Zero PII; synthetic fixtures only [confirmed]. SSO/RBAC scoped in transition plan. | `team:sec-arch` |
| **Scale** | "Does this handle Q4 peak?" | Not load-tested yet [unverified]; bounded to 1 warehouse cohort for pilot. | `team:platform` |
| **Cost** | "What does LLM usage cost?" | Deterministic gate handles ~85% of orders at zero LLM cost [inferred]; quota cap required pre-pilot. | `team:fde-delivery` |
| **Timeline** | "Can we go live next Monday?" | Pilot hardening requires ERP integration + DB locking (~2–3 wks) [inferred]; see transition plan. | `team:fde-delivery` |

## Feedback and decision capture *(populate after session)*

- **Observed reactions:** `pending` · **Blocking gaps named:** `pending` · **Authorized decision:** `pending` (`team:vp-ops`).

## Gaps and unknowns

- Live ERP write-back latency and error behavior are `[unverified]` (stubbed in staging) and must be disclosed before Scene 2.

## Related concepts

- [Rapid Prototype — Dispatch Cutoff](/engage/prototype-dispatch-cutoff.md)
- [Prototype-to-Production Transition](/engage/transition-dispatch-cutoff.md)
- [Pilot Charter — Warehouse North](/engage/pilot-warehouse-north.md)
```

## Common traps

- **Debugging live past 30 seconds:** Watching a presenter inspect console logs destroys stakeholder confidence; trigger the 30-second pivot ladder automatically.
- **Showing an old recording without disclosing version delta:** Passing off an outdated clip as live current behavior turns an outage recovery into a misleading product claim.
- **Wrong altitude for the audience:** Showing raw JSON logs to a VP or marketing slides to a Principal Architect guarantees a stalled decision.
- **Skipping T-15m hygiene:** An expired SSO token, cold LLM timeout, or incoming Slack notification containing another customer's name can ruin an otherwise solid build.
- **Confusing enthusiasm with approval:** "Looks great!" is not sign-off; ask explicitly what would block the next gate and record authorization only from the named decision maker.
- **Hiding simulated boundaries:** Failing to label stubbed integrations or synthetic fixtures invites immediate distrust when engineering inspects the build later.
- **Skipping the exception scene:** Showing only a golden happy path triggers skepticism; demonstrating safe failure and human fallback builds far more credibility.
