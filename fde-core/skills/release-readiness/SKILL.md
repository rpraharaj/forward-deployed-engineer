---
name: release-readiness
description: "Assemble an evidence-based go/no-go release readiness pack rating nine dimensions (green/amber/red), matching candidate build identity to test evidence, enumerating residual unknowns, and formatting for CAB or executive review. Use before go-live, CAB stage gates, or when asked if we are ready to ship. Not for routine mature-pipeline deploys, emergency incident mitigations (incident-triage), or running tests yourself (verification-plan)."
---

# Release readiness

Turning accumulated evidence into a defensible go/no-go — without laundering uncertainty.

> **Fast-path / Timeboxed (low-risk / familiar pipeline, <20 min):** Verify candidate build digest + revision match test evidence (Step 1), confirm Dimensions 1, 4, 6, 7, 8 have no reds (Step 2), list residual unknowns with detectability (Step 3), and emit the GO / NO-GO verdict. Still never waive a red on rollback, security, or required approvals.

## Why this exists

Release decisions often happen on vibes and seniority while three people privately hold unvoiced risks. This skill forces residual uncertainty into the recommendation itself so approvers weigh real risk rather than false green checkmarks. An FDE who says *"No-go, and here is the exact gap"* once is trusted when they say yes.

## When this applies / when it doesn't

Use approaching go-live on non-trivial changes, for CAB/stage-gate approvals, when asked "are we ready to ship?", or when you need a "no" to survive scrutiny.

Skip for routine low-risk deploys in mature automated pipelines, or during active emergency mitigation (`incident-triage`). If no evidence exists yet, output **CANNOT ASSESS** with the missing inputs.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md`, and follow `../_shared/okf-conventions.md` and `../_shared/comms-register.md`.

**Preservation rule:** When updating `<workspace>/08-release-readiness.md`, preserve any existing `## Security and compliance check` appendix (written by `security-compliance-check`) and any unknown `x-*` frontmatter keys. Never overwrite another skill's appended evidence while regenerating the readiness summary.

This skill **gathers**; it does not re-derive:

| Artifact | Provides |
|---|---|
| `03-requirements.md` | Acceptance criteria claimed |
| `03b-nfrs.md` & `03c-test-data.md` | NFR targets, test-data scale/limits, unrepresented conditions |
| `03d-security-architecture.md` *(when pre-build ARB ran)* | Residual security risks and required controls |
| `06-blast-radius-*.md` & `06b-change-log.md` | Exposed consumers, diff summary, flags, rollback notes |
| `07-verification.md` | Functional, regression, NFR verdicts, and shared gap list |
| `security-compliance-check` *(appended in `08-release-readiness.md`)* | Pre-release data-flow, secrets, TLS, and authz check |
| `runbooks/deploy-*.md` & `08b-change-control.md` | Candidate digest, rollback rehearsal, approval/exception authority |
| `ai/evaluation-*.md` & `ai/action-safety-*.md` *(fde-ai, when AI)* | Model quality and exercised action-safety thresholds |

A missing artifact is a finding (**red — no evidence**), never an implicit green. For AI releases without `fde-ai`, obtain equivalent quality/safety evidence or hold the release.

## Procedure

### 1. Pin candidate identity and match all evidence

Record the candidate's immutable build ID/digest, source revision, target environment, migrations, config/flag states, and (for AI) model/prompt/tool versions. Compare against every test, NFR run, rollback rehearsal, and sign-off. A green run on an older SHA or different flag state does **not** prove this candidate — either cite equivalence evidence or mark the dimension **red** for targeted re-verification. Never recommend GO/GO WITH CONDITIONS while a mandatory check lacks applicable evidence or an authorized exception.

### 2. Rate all nine readiness dimensions

Rate each **green / amber / red** with citations:

| # | Dimension | Green means |
|---|---|---|
| 1 | **Functional verification** | Every must-have AC verified on this candidate (`07-verification.md`) |
| 2 | **Regression** | Suite green; blast-radius callers checked; `03c-test-data.md` limits weighed |
| 3 | **Non-functional** | `03b-nfrs.md` measured (`nfr-validation`), not asserted |
| 4 | **Security & compliance** | `security-compliance-check` complete; required sign-offs held |
| 5 | **Blast radius mitigated** | Consumers notified/protected; contracts backward-compatible |
| 6 | **Rollback & one-way doors** | Procedure **rehearsed** (not merely written); cutover point-of-no-return rules explicit |
| 7 | **Observability** | Alert fires within target window; watch owner named (`observability-gap` *(fde-operate)* if installed) |
| 8 | **Approvals** | Every required gate obtained (not merely requested) per `08b-change-control.md` |
| 9 | **Dependencies & comms** | Upstream/downstream deps live; **operator, on-call, and support comms** ready |

- **Amber:** known gap with stated mitigation. Normal and honest.
- **Red:** no evidence, or unmitigated gap. **Red on rollback (6), an unapproved one-way door, required security/compliance (4), required approval (8), or a must-have AC (1) stops the release.** A delivery sponsor cannot waive another owner's control; proceed only when closed or waived by policy-authorized exception with scope, conditions, and expiry.
- **Cutover point-of-no-return rollback rule:** If the release includes a migration or cutover past which revert is impossible, state the exact **point-of-no-return step**, the rehearsed **forward-fix / compensating-action** playbook, and the authority who signed off accepting the one-way door.
- **Operator & support comms check:** Confirm on-call (`team:*-oncall`), customer support, and affected downstream teams have the deploy window, runbook link, feature-flag kill switch, and escalation contact *before* go-live.

### 3. Enumerate every residual unknown

List every remaining `[unverified]` item and amber dimension in one table: unknown, worst-case impact, why unresolved, mitigation, and **whether it is detectable in production**. **This table is the core of the document.**

### 4. Issue a plain recommendation attached to the unknowns

State **GO**, **GO WITH CONDITIONS** (exact gating conditions), **NO-GO** (exact blocking gap), or **CANNOT ASSESS**. Attach the recommendation directly to the residual unknowns. Never soften a red to hit a date; verify exception authority against `08b-change-control.md`.

### 5. Format for the change board or executive approver

Apply `../_shared/comms-register.md` (recommendation first, plain-English change summary, blast radius, rehearsed rollback, explicit residual risk). Naming your own residual risk increases CAB approval rates.

**Stop** once candidate identity is matched, all nine dimensions are rated with citations, residual unknowns and rollback/cutover rules are recorded, the GO/NO-GO recommendation is stated, and any existing `## Security and compliance check` section is preserved intact. Do not perform new testing here — route gaps back to `verification-plan` or `nfr-validation`.

## Output template

Write to `<workspace>/08-release-readiness.md` (preserving any appended `## Security and compliance check` section):

```markdown
---
type: Verification Record
title: Release Readiness — Multi-Currency Refunds (v2.14.0)
description: Evidence-based CAB go/no-go assessment for payments-api@a3f9c1 multi-currency refund release.
tags: [release-readiness, cab, go-no-go, payments]
status: draft
generated:
  by: fde-skills/release-readiness
  at: "2026-03-19T17:00:00Z"
sources:
  - id: verif
    resource: /07-verification.md
    title: Verification Plan & NFR Validation
  - id: test-data
    resource: /03c-test-data.md
    title: Test Data Strategy
  - id: chg-ctrl
    resource: /08b-change-control.md
    title: Change Control Schedule
  - id: runbook
    resource: /runbooks/deploy-refund-currency.md
    title: Deploy & Rollback Runbook
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Functional, rollback rehearsal, and security pre-check [confirmed]; prod-scale latency and Team D parser [unverified]."
x-fde-owner: "team:release-management"
x-fde-skill: release-readiness
---

# Release Readiness — Multi-Currency Refunds

## Executive Verdict
**NO-GO (pending CAB slot & FX timeout fix).** Candidate `payments-api@a3f9c1` (digest `sha256:9f2c...`) passes 7/7 functional ACs, rehearsed 4-minute staging rollback, and security review (`human:rev-sec-412`) `[confirmed]`[^verif], but is blocked by **two reds**: CAB approval is not yet granted (Dimension 8) and `nfr-validation` failed N5 FX slow-dependency degradation (Dimension 3). Once closed, release can move to **GO WITH CONDITIONS** (5% canary via `post-deploy-watch` *(fde-operate)*).

## Candidate & Evidence Match
**Candidate:** `payments-api@a3f9c1` (`sha256:9f2c...`) · **Env:** prod-eu/us · **Migration:** `V219` (additive nullable column) · **Flag:** `refund-currency` (default OFF)

| Check | Tested Build / Env | Date | Matches Candidate? | Action / Owner |
|---|---|---|---|---|
| Functional & regression | `a3f9c1` CI + staging | 2026-03-19 | Match `[confirmed]`[^verif] | — |
| NFR & failure boundary | `a3f9c1` staging (12k rows) | 2026-03-19 | Scale delta per `/03c-test-data.md`; **N5 failed** | Fix `FxClient` timeout (`team:payments-eng`) |
| Rollback rehearsal | `a3f9c1` → `9d11b0` staging | 2026-03-19 | Match (4 min) `[confirmed]`[^runbook] | — |
| Security & compliance | `a3f9c1` diff + scan | 2026-03-18 | Match (`human:rev-sec-412`) `[confirmed]` | Preserved in appendix below |

## Readiness Matrix
| # | Dimension | Rating | Cited Evidence |
|---|---|---|---|
| 1 | Functional verification | 🟢 | 7/7 ACs verified on `a3f9c1` `[confirmed]`[^verif] |
| 2 | Regression | 🟢 | Full suite green; 3/4 callers verified; `/03c-test-data.md` limits logged |
| 3 | Non-functional | 🔴 | **N5 failed** (FX slow stall exhausts pool); prod-volume p95 unmeasured |
| 4 | Security & compliance | 🟢 | Pre-check appended; sign-off `human:rev-sec-412` (2026-03-18) `[confirmed]` |
| 5 | Blast radius mitigated | 🟡 | 3/4 consumers confirmed; `team:consumer-d` unresponsive since 03-12 |
| 6 | Rollback & one-way doors | 🟢 | Rehearsed 4 min in staging; additive schema; no point-of-no-return step `[confirmed]`[^runbook] |
| 7 | Observability | 🟢 | `refund_currency_errors` alert verified (90s to `#payments-oncall`) `[confirmed]`[^verif] |
| 8 | Approvals | 🔴 | CAB ticket CHG-4412 submitted, awaiting board vote (`team:release-cab`) |
| 9 | Dependencies & comms | 🟢 | Support macro & `#payments-oncall` runbook briefing complete `[confirmed]` |

## Residual Unknowns
| # | Unknown | Worst Case | Why Unresolved | Mitigation | Detectable in Prod? |
|---|---|---|---|---|---|
| 1 | Latency at 40M-row prod volume | Refund p95 > 1.0s | Staging has 12k rows (`/03c-test-data.md`) | Flag OFF by default; 5% canary + `post-deploy-watch` *(fde-operate)* | Yes — APM p95 alert (<5m) |
| 2 | `team:consumer-d` parser strictness | Deserialization errors on new field | No reply since 03-12 | Optional additive JSON field `[inferred]` | Partly — consumer 4xx/DLQ |

## Rollback & Cutover Rule
- **Runbook:** `/runbooks/deploy-refund-currency.md` (rehearsed 2026-03-19, 4 min)
- **Point of no return:** None (`V219` is additive nullable; older binary ignores column). Flag kill switch (`refund-currency=OFF`) reverts behavior in <30s.
- **Trigger:** Error rate > 1% or p95 > 1.2s for 5 min → `team:payments-oncall` disables flag immediately.

## Gaps and unknowns
- `team:consumer-d` parser compatibility remains `[unverified]` — owner `team:delivery-lead` escalating ahead of CAB vote.

## Related concepts
- Verification & NFR results: [07-verification.md](/07-verification.md)
- Test data limits: [03c-test-data.md](/03c-test-data.md)
- Change control: [08b-change-control.md](/08b-change-control.md)
- Deploy runbook: [deploy-refund-currency.md](/runbooks/deploy-refund-currency.md)

[^verif]: Verification plan and NFR validation run on `payments-api@a3f9c1` (2026-03-19).
[^runbook]: Rehearsed staging deploy/rollback log (2026-03-19).
```

## Common traps

- **Rating absence of evidence as green**, averaging into "85% ready", or softening a red to save a release date.
- **Overwriting an appended `## Security and compliance check` section** when refreshing `08-release-readiness.md`.
- **Treating an unrehearsed rollback plan or an unacknowledged cutover point-of-no-return as green.**
- **Forgetting operator/support comms** or failing to verify test evidence matches the exact candidate digest/flag state.
