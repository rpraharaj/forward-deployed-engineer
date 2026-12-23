---
name: human-in-the-loop
description: "Design human-in-the-loop review queues, bursty capacity math, SLA load-shedding, automation-bias controls, and override feedback loops for AI decisions. Use when sizing reviewer staffing, building decision packets, expiring approvals, or auditing rubber-stamping. Not for formal release CAB approvals (change-control-navigation) or executor enforcement (agent-action-safety)."
---

# Human-in-the-loop review

Treat human review as an engineered operational queue with real capacity math, bias defenses, and a feedback loop — not a magic safety blanket.

**Maturity:** Experimental — verify staffing numbers, dwell-time baselines, and burst playbooks in the target engagement.

## Why this exists

"We'll put a human in the loop" fails silently in two predictable ways: under-sized queues collapse into multi-day backlogs whenever arrivals spike above 80% utilization, and overloaded reviewers start rubber-stamping AI suggestions in two seconds flat (automation bias) — giving the organization the *cost* of human oversight with none of the *safety*. This skill sizes qualified pools for bursty traffic, designs evidence-complete decision packets, builds rubber-stamp detection, enforces expiry clocks, and turns reviewer overrides into evaluation regressions.

## When this applies / when it doesn't

Use when an AI workflow routes uncertain, high-value, contested, or sampled decisions to human reviewers and needs queue sizing, shift/burst math, review-packet ergonomics, approval expiry, automation-bias controls, or override analytics.

Not for formal software release/CAB approvals (use core `change-control-navigation`), executor-side enforcement of cryptographic approval hashes (use `agent-action-safety`), or deciding which workflow steps belong to humans in the first place (use `ai-workflow-design`).

## Prerequisites

- Eligible case classes, accountable reviewer roles (and whether specialists are shared across queues), average + peak arrival rates, handling time per class, response SLA, fallback policy, and two distinct clocks: **review wait SLA** (how long a case may sit waiting) vs **issued approval lifetime** (how long a granted decision stays valid before re-verification).
- Unknown clocks allow a provisional queue design but block relying on approvals for automated execution.

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` on replacement — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only — never personal names, emails, customer PII, or performance remarks about individuals.
5. **Authorization:** Draft queue designs and operating procedures by default. Obtain explicit user authorization before modifying live routing queues, reviewer UIs, or SLA policies.
6. **Optional packs:** Core skills (`change-control-navigation`, `adoption-plan`, `outcome-measurement`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Define review triggers, clocks, and state transitions

Separate **mandatory pre-execution gates** (high-value, low-evidence, policy exceptions) from **post-hoc quality sampling** (auditing auto-approved outputs). Map each case class to the exact authorized role.

Define explicit lifecycle states (`queued`, `assigned`, `accepted`, `amended`, `rejected`, `returned_for_evidence`, `expired`, `escalated`, `appealed`). Bind every decision to the reviewed `(case_id, snapshot_version, payload_hash)`. If underlying data changes while queued, invalidate and reopen. **Expiry holds or routes to an approved fallback — a timeout never supplies consent.**

### 2. Size capacity for bursty arrivals, shifts, and SLA load-shedding

Compute net capacity **per qualified specialist pool** (never lump generalists and specialists together, and never count a shared lead as 100% available to two queues):
- Effective hourly throughput per reviewer = `(productive_minutes_per_hour) / (avg_handle_minutes_per_case)` (deduct breaks, meetings, and other duties — typically 40–48 productive min/hr).
- **> 80% utilization warning:** Queuing wait time grows nonlinearly above `rho = 0.80`. Size steady-state staffing so normal utilization stays <= 75% and model 2x–3x peak bursts across shift handoffs and weekends/holidays.
- **SLA load-shedding rules:** Define objective backlog triggers (for example oldest-case age > 50% of SLA or queue depth > 2 hours of capacity) that automatically prioritize high-severity classes, cross-pull trained backup reviewers, or throttle low-priority AI intake to a safe holding path.

### 3. Engineer decision-packet ergonomics

Design the reviewer screen so a qualified operator can verify the decision in one view without opening five separate systems:
- Include: `decision_id`, `snapshot_version`, **exact why-routed trigger**, highlighted source evidence spans (with deep links to source records), proposed action + alternatives, **concrete downstream consequence preview**, and inline editable fields with structured override reason codes.

### 4. Build automation-bias and rubber-stamp defenses

High AI accuracy (> 90%) paradoxically breeds complacency. Embed structural checks:
- **Dwell-time floors:** Flag or gently confirm submissions completed faster than the minimum human reading time for that case class (e.g., < 8 seconds on a multi-clause dispute).
- **Seeded honey-pot error checks:** Inject a small rate (1–3%) of synthetic/known-error calibration cases into normal queues; track detection rate by queue (for process health, never punitive surveillance) to catch systemic rubber-stamping.
- **Blind-first or dual-review tiers:** For high-consequence or anchoring-prone classes, collect an independent judgment before revealing the AI suggestion, or require dual-review (four-eyes) above defined monetary/risk ceilings.

### 5. Close the override-to-eval feedback loop and rehearse bursts

Capture structured override reason codes (`wrong_extraction`, `missing_context`, `outdated_policy`, `tone_issue`, `false_escalation`) on every amendment or rejection. Feed clustered overrides weekly into `ai-failure-analysis` and promote sanitized edge cases into `ai-evaluation` regression suites so human effort continuously reduces future escalations.

Walk through four operational failure drills: (a) 2.5x arrival burst, (b) specialist shift absence, (c) conflicting reviewer decisions / appeal, and (d) expired approval clock.

**Stop** when capacity math, burst/load-shedding plan, decision packet, anti-rubber-stamp controls, expiry rules, and override feedback loop are recorded (or staffing/authority gaps are escalated with an interim holding path).

## Output template

Write `<workspace>/ai/review-<name>.md`:

````markdown
---
type: AI Engineering Record
title: Human-in-the-loop review — <scope>
description: Queue sizing, bursty capacity math, SLA load-shedding, decision-packet ergonomics, automation-bias controls, and override feedback loop for <scope>.
tags: [ai, human-in-the-loop, operations, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./review-<name>-v2.md
generated:
  by: fde-skills/human-in-the-loop
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: wf
    resource: ./workflow-<name>.md
    title: Workflow step allocation
  - id: ops
    resource: /discovery/workflow-<name>.md
    title: Historical arrival and handle-time logs
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed historical handle time vs inferred peak burst multiplier>"
x-fde-owner: "team:<ops-queue-owner>"
x-fde-skill: human-in-the-loop
---

# Human-in-the-loop review — <scope>

## Executive Verdict

<2-4 sentences: queue feasibility (staffed / bottlenecked), peak utilization warning, key automation-bias control, and interim holding fallback if specialist staffing is short.>

## Review lifecycle and load-shedding flow

```mermaid
stateDiagram-v2
    [*] --> Queued: trigger_fired
    Queued --> LoadShedHold: backlog > 2h_capacity (low priority)
    Queued --> Assigned: reviewer_claim
    Assigned --> Accepted: valid_hash & dwell_ok
    Assigned --> Amended: edited_with_reason_code
    Assigned --> Rejected: denied_with_reason_code
    Assigned --> Expired: wait_sla_breached (no auto-approve)
    Amended --> EvalFeedback: weekly_failure_bucket
    Rejected --> EvalFeedback: weekly_failure_bucket
```

## Qualified pool capacity and burst math

*Assumptions: 45 productive min/hr per reviewer; utilization warning threshold `rho > 0.80` `[confirmed]`[^ops].*

| Case class | Qualified role | Avg / peak arrivals (per hr) | Handle time | Pool size (cap/hr) | Avg / peak `rho` | Wait SLA / Approval TTL | Load-shedding & fallback |
|---|---|---|---|---|---|---|---|
| Standard exception | `team:claims-l1` | 18 / 32 | 4 min | 3 reviewers (33.7/hr) | 53% / **95%** | 2 hr / 24 hr | > 80% pulls 1 cross-trained backup; > 2h backlog defers sampling `[inferred]`[^ops] |
| High-value (> \$500) | `team:claims-lead` | 4 / 9 | 6 min | 1 lead (7.5/hr) | 53% / **120%** | 4 hr / 12 hr | **Bottleneck:** requires 2nd certified lead or narrower intake `[confirmed]`[^wf] |

## Decision packet and automation-bias controls

- **Packet fields:** `case_id`, `snapshot_hash`, routing trigger, highlighted source document excerpts with links, AI proposal + top alternative, financial impact preview, inline edit + required reason code.
- **Anti-rubber-stamp controls:** Dwell-time soft check (< 10s prompts confirmation), 2% seeded honey-pot calibration cases (target >= 85% catch rate at queue level), blind-first decision entry on High-value class (> \$500), dual-review above \$2,500.
- **Override-to-eval loop:** Structured override reason codes exported weekly to `ai-failure-analysis`; top recurring clusters added to `ai-evaluation` regression suite (`team:ai-eng`).

## Operational drill results

- **Burst (2.5x):** Standard queue absorbs with backup pull; High-value queue breaches 4h SLA without 2nd lead `[inferred]`[^ops].
- **Approval expiry:** Simulated expired decision transitions to `expired` holding state; zero auto-executions `[confirmed]`[^wf].

## Gaps and unknowns

- Weekend shift coverage for `team:claims-lead` unconfirmed `[unverified]` — Owner: `team:ops-director`.

## Related concepts

- [AI workflow design](./workflow-<name>.md)
- [Agent action safety](./action-safety-<workflow>.md)
- [AI failure analysis](./failure-<name>.md)
````

## Common traps

- **Sizing for mean arrivals instead of bursty peaks:** Operating at 90% average utilization guarantees runaway queue delays on normal Monday mornings or post-outage spikes; keep steady-state utilization <= 75% and test 2x–3x bursts.
- **Counting aggregate headcount across specialist bottlenecks:** Ten L1 reviewers cannot clear a queue gated on one overloaded compliance lead; size every qualified role separately.
- **Treating low override rates as high AI quality:** A 1% override rate often signals fatigued reviewers clicking "Approve" in two seconds; measure dwell time and seeded honey-pot catch rates.
- **Letting approval timeouts default to execution:** An unreviewed case expiring into auto-approval turns a staffing outage into an unguarded production mutation; expiry must hold or fall back safely.
- **Anchoring reviewers on high-risk judgments:** Showing the model's recommendation before the evidence biases humans toward agreement; use blind-first entry on high-consequence tiers.
- **Shipping evidence-free review screens:** Forcing reviewers to search three other tabs to check a model claim destroys productivity and encourages blind acceptance.
- **Discarding override telemetry:** Failing to tag why humans amended or rejected AI outputs wastes the highest-signal training and regression data in production.
