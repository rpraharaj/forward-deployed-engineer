---
name: estimation
description: "Produce grounded effort and elapsed-time ranges (Optimistic/Likely/Pessimistic) from feasibility shapes, separating serial vs parallelizable organizational overheads, applying PERT/RSS aggregation, and stating falsifiable assumptions and range-narrowing actions. Use when asked how long work will take or sizing a delivery plan. Not for pre-feasibility guesses (feasibility-probe), exploratory spikes (timebox), or work sequencing (delivery-plan)."
---

# Estimation

Putting a grounded range on the work without lying.

## Why this exists

Estimates fail for two reasons: **ungrounded sizing** before anyone inspected the code (`feasibility-probe` fixes that) and **estimating coding while being held to delivery** — four days of coding routinely take three weeks elapsed after PR review latency, DBA tickets, test-data prep, CI flakes, and release windows. Separating effort from elapsed time, measuring real org overheads, and showing what narrows the spread keeps commitments honest.

## When this applies / when it doesn't

**Applies:** "How long will this take?"; sizing a `delivery-plan`; a date is being committed to; communicating uncertainty when stakeholders ask for a single number.
**Does not apply:** `04-feasibility.md` does not exist yet (run `feasibility-probe` first); exploratory spikes (give a timebox, not an estimate); choosing *whether* to build (`solution-design`).
**Fast-path / Timeboxed mode (20 min):** Before a planning meeting, size each feasibility requirement as O/L/P effort, list the top 2–3 serial elapsed overheads with confidence tags, and state the #1 action that narrows the range; still refuse a single-point number.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`.

- `<workspace>/04-feasibility.md` — **required.** Shapes, sites, and deceptive costs drive effort.
- `<workspace>/06-blast-radius-*.md` — cross-team coordination cost
- `<workspace>/00b-access.md` — pending access lead times
- `<workspace>/02b-ownership.md` — review and approval paths
- `<workspace>/08b-change-control.md` — CAB deadlines, freezes, and release windows
- `<workspace>/03c-test-data.md` — test data synthesis/masking effort
- `<workspace>/01-environment.md` — local build/test baseline and pre-existing suite runtime

## Procedure

### 1. Size effort per requirement from feasibility shapes

Translate each `04-feasibility.md` shape and deceptive cost into three effort numbers (**O**ptimistic / **L**ikely / **P**essimistic person-days):
- **Configuration:** small effort, potentially high queue wait if environment is unreachable
- **Extend existing:** small–medium, predictable
- **New component:** medium, cleanest to bound
- **Modify shared / Cross-cutting:** cost scales with callers, ripple sites, and consumers — never size by lines of core logic alone

### 2. Measure real overheads and separate Serial vs Parallelizable

Organizational overheads routinely consume 35–60% of calendar time: PR review latency, characterization/test writing, test-data prep (`03c-test-data.md`), CI flake/runtime (`01-environment.md`), schema/security/CAB approvals (`08b-change-control.md`), shared staging contention, rework, and consumer coordination.

Measure PR review latency from the host CLI (filtering out automated bots and noting that long-lived **draft PRs** inflate `createdAt -> mergedAt`):

```bash
# Sample recent merged human PRs (exclude bots; inspect isDraft/title for long-lived drafts)
gh pr list --state merged --limit 40 --json number,author,createdAt,mergedAt,isDraft,title \
  --jq '[.[] | select(.author.login | test("bot|dependabot|renovate"; "i") | not)] | .[0:20]' 2>/dev/null
```

If host CLI data is unavailable (no `gh`, GitLab/ADO without CLI), ask an active maintainer or tag review latency `[unverified]`. **Never fabricate PR review latency from `git log --merges`** — git commits do not record when a PR was opened, and squash-merge repos lack merge commits.

Mark every overhead explicitly as **Serial** (adds directly to critical-path elapsed time) or **Parallelizable** (runs concurrently with coding/other approvals once started in Week 1).

### 3. Aggregate ranges honestly (PERT / RSS vs correlated risk)

Do not present naive sums of all Optimistic and all Pessimistic numbers as the realistic bound for independent tasks — every task simultaneously hitting worst-case is artificially wide. Instead:
- For **independent task uncertainties**, compute PERT expected effort $E_i = (O_i + 4L_i + P_i) / 6$ and combine standard deviations $\sigma_i = (P_i - O_i) / 6$ via root-sum-of-squares ($\sigma_{\text{total}} = \sqrt{\sum \sigma_i^2}$), giving a realistic range around $\sum E_i \pm 1.5\sigma_{\text{total}}$.
- For **correlated / shared risks** (e.g., a single CAB cycle, a shared freeze, or one blocked DBA team), add their elapsed impact **linearly** — they do not diversify away.

### 4. Separate Effort vs Elapsed, write falsifiable assumptions, and name narrowing actions

State both **Effort (person-days)** and **Elapsed (working days)** prominently. Phrase assumptions as testable conditions with exact delta (*"Assumes DBA review <= 5d; each day past 5 adds +1d elapsed"*). Close with 1–3 concrete actions (access grant, 2h spike, owner answer) showing exactly how much spread each removes.

**Stop** when every feasibility requirement has O/L/P effort, overheads are classified Serial vs Parallelizable with confidence tags, PERT/RSS + correlated elapsed ranges are calculated, assumptions are falsifiable, exclusions are explicit, and range-narrowing actions are listed.

## Output template

Write to `<workspace>/05b-estimate.md`:

````markdown
---
type: Feasibility Assessment
title: Estimate — <scope>
description: Grounded effort and elapsed-time ranges, serial vs parallel overheads, falsifiable assumptions, and narrowing actions.
tags: [estimation, sizing, uncertainty]
status: draft
generated:
  by: fde-skills/estimation
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: feas
    resource: ./04-feasibility.md
    title: Feasibility probe
  - id: cc
    resource: ./08b-change-control.md
    title: Change control schedule
  - id: gh-pr
    resource: "gh pr list --state merged (20 human PRs, median 2.8d)"
    title: Measured PR review latency
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Coding effort grounded in 04-feasibility.md; PR latency confirmed via gh; Team D coordination unverified"
x-fde-owner: "team:fde-delivery"
x-fde-skill: estimation
---

# Estimate — <scope>

## Executive verdict
**Effort:** **8–14 person-days** (PERT expected 10.7d, $\sigma$ = 1.6d) · **Elapsed:** **16–31 working days** `[inferred]`[^feas][^cc]. Serial CAB cutoff, DBA review, and unconfirmed `team:checkout` contract compatibility drive >60% of the calendar spread; a 2h spike + access grant cuts elapsed spread in half.

## Effort by requirement
| Req | Shape | Effort (O / L / P d) | PERT $E$ / $\sigma$ | Confidence | Notes |
|---|---|---|---|---|---|
| R1 | Extend existing (3 sites) | 1 / 2 / 3 | 2.0 / 0.33 | `[confirmed]`[^feas] | Well understood; unit tests exist |
| R2 | Cross-cutting (11 sites) | 3 / 5 / 10 | 5.5 / 1.17 | `[inferred]`[^feas] | Shared DTO + cache key bump |
| R3 | New component (2 sites) | 2 / 3 / 5 | 3.2 / 0.50 | `[unverified]` | Gated on reporting schema access |
| **Total** | **Independent RSS** | Raw 6 / 10 / 18 | **10.7 ± 2.0d** | | Independent tasks combined via PERT/RSS |

## Overheads (Serial vs Parallelizable)
| Item | Elapsed | Serial / Parallel | Confidence | Basis |
|---|---|---|---|---|
| PR review latency (3 PRs) | 2–5d | Serial | `[confirmed]`[^gh-pr] | Median 2.8d across 20 human PRs (drafts checked) |
| Schema approval (`DBA-441`) | 2–11d | Parallelizable (if filed W1) | `[inferred]` | Recent DBA queue; serial if delayed |
| Test data synthesis | 1–3d | Parallelizable | `[confirmed]` | `03c-test-data.md` |
| CAB + Thu deploy window | 5–10d | Serial (correlated) | `[confirmed]`[^cc] | `08b-change-control.md` (10d cutoff) |
| One rework round | 1–3d | Serial | `[inferred]` | Standard enterprise baseline |

## Effort vs elapsed reconciliation
- **Effort:** 8–14 person-days (PERT/RSS across R1–R3 + test/rework effort).
- **Elapsed:** 16–31 working days (serial review + rework + correlated CAB/window gates; assumes DBA + test-data prep start in Week 1).

## Falsifiable assumptions & exclusions
| # | Assumption | If false | Elapsed delta |
|---|---|---|---|
| 1 | DBA schema review clears in <= 5 biz days | Observed up to 11d | +6d elapsed if serial |
| 2 | `team:checkout` accepts optional field without v2 coord | Strict parser | +10d + parent/child CAB |
- **Not included:** Ongoing prod support, end-user training (`adoption-plan`), post-watch flag cleanup.

## Actions to narrow the range
| # | Action | Narrows spread by | Cost |
|---|---|---|---|
| 1 | Confirm `team:checkout` parser strictness | Cuts R2 elapsed spread by ~8d | 1 message / 30m check |
| 2 | Grant RO access to `finops-batch` (`00b-access.md`) | Cuts R3 effort from ±2d to ±0.5d | 1 access ticket |

## Gaps and unknowns
- Long-lived draft PR duration could not be separated from review wait in 3 of 20 sampled PRs (`[inferred]`).

## Related concepts
- [Feasibility probe](./04-feasibility.md)
- [Delivery plan](./05-delivery-plan.md)
- [Change control](./08b-change-control.md)
````

## Common traps

- **Estimating before `feasibility-probe`** or **giving a single point number in the room**.
- **Fabricating PR review latency from `git log --merges`** or failing to filter bots/drafts in `gh pr list`.
- **Adding parallelizable overheads serially** or summing raw worst-cases without separating independent vs correlated risks.
