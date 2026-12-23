---
name: verification-plan
description: "Map every acceptance criterion, blast-radius consumer, dual-state feature flag, and test-data gap to specific named evidence in 07-verification.md, producing a unified Gap list ranked by production detectability. Use once implementation is underway, before claiming done, or before release-readiness. Not for writing specs (requirements-to-spec), measuring NFRs (nfr-validation), or debugging broken CI (ci-forensics)."
---

# Verification plan

Connecting what was promised to what was actually proven — and putting every unverified gap in plain sight.

> **Fast-path / Timeboxed (small well-tested change, <20 min):** Pull all ACs from `03-requirements.md` and unrepresented limits from `03c-test-data.md`, map each AC to a named test (checking assertions, not just names) across flag ON/OFF states, and emit the Position verdict + unified Gap list.

## Why this exists

"The tests pass" proves only that existing assertions hold — not that every agreed acceptance criterion works or that cross-repo consumers stayed intact. This skill starts from the **criteria** (never from the test suite) so every missing check lands in a short, uncomfortable, high-value **Gap list** for `release-readiness`.

## When this applies / when it doesn't

Use while implementation is underway or complete, before calling a feature done, or when preparing inputs for `release-readiness`.

Skip when no acceptance criteria exist yet (run `requirements-to-spec` first), for throwaway spikes, or when diagnosing a failing pipeline (`ci-forensics` *(fde-operate)*).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/03-requirements.md` — **required.** The acceptance criteria being verified.
- `<workspace>/03b-nfrs.md` — declared non-functional targets (validated by `nfr-validation`).
- `<workspace>/03c-test-data.md` — **import its `What this does NOT represent` items directly into the Gap list** so unrepresented prod conditions are never silently counted as covered.
- `<workspace>/06-blast-radius-*.md` & `<workspace>/06b-change-log.md` — exposed callers, flags, and implemented diffs.

## Procedure

### 1. Start from the criteria, never from the tests

Build the fixed row set **before** opening the test suite: every AC from `03-requirements.md` (including unhappy and forbidden-actor paths), every consumer from `06-blast-radius-*.md`, and every unrepresented condition from `03c-test-data.md`.

### 2. Map each row to named, reproducible evidence

Never write "unit tests" — name the exact test, check, or measurement so another engineer can re-run it and get the same answer:

| Evidence Type | Acceptable Standard |
|---|---|
| Automated test | Named test method/suite + CI revision SHA |
| Deterministic script / SQL | Checked-in script under `<workspace>/references/` described as an **`Attested Computation`** (`../_shared/okf-conventions.md`) |
| Manual check | Role alias (`team:*` or `human:qa-*`), date, exact build SHA, environment, flags, observed result |
| Inspection | Only for non-executable config/IAM grants; cite path/line and inspector role |
| **None** | Moves straight to `## Gap list` |

Stale manual checks run against an older build/revision do not prove the current candidate — mark them stale until re-run.

### 3. Verify assertions actually prove the claim

Read the assertions, not the test name (`shouldRejectInvalidCurrency` asserting only "no exception thrown" proves nothing). Watch for over-mocked tests asserting on mocks rather than real code; if authorized, mutate the target locally on a disposable copy to confirm the test fails, then revert cleanly (as in `characterization-tests`). Tag uninspected assertions `[inferred]`, never `[confirmed]`.

### 4. Check regression surface AND dual-state feature flags (ON and OFF)

Verify every consumer listed in `06-blast-radius-*.md` (especially out-of-repo consumers that CI cannot see). For any gated change, verify **both `flag=OFF`** (proving zero regression and clean rollback) **and `flag=ON`** (proving new behavior) — missing OFF-state proof is a verification gap.

### 5. Cite external verification packs without duplicating them

- **NFRs:** If `03b-nfrs.md` exists, run `nfr-validation` (which appends `## NFR validation` to `07-verification.md` and adds rows to the single shared `## Gap list`) or cite its status — never duplicate its measurement table.
- **AI / Model behavior:** For LLM or agent workflows, cite `ai-evaluation` *(fde-ai)* and, where actions/tools exist, `agent-action-safety` *(fde-ai)* evidence alongside functional/regression checks. If `fde-ai` is unavailable, obtain equivalent evaluation/safety evidence or log the gap in `## Gap list`.

### 6. Build the unified Gap list and state the honest Position

Consolidate **all** unverified ACs, unconfirmed consumers, `03c-test-data.md` blind spots, and `nfr-validation` / AI gaps into **one single `## Gap list` table** (tagged by `Source` so `nfr-validation` appends cleanly without creating a second gap table). Include **Detectable if wrong?** for every row — silent production failures outrank loudly alerting ones.

Close with a plain Position verdict (`X of Y criteria confirmed; Z gaps, of which K would be silent in prod`). Never round 6/7 up to "done."

**Stop** once every criterion, blast-radius consumer, dual-state flag path, `03c-test-data.md` limit, and external NFR/AI citation is mapped to named evidence or placed in the unified `## Gap list`, and the honest Position statement is written.

## Output template

Write to `<workspace>/07-verification.md`:

```markdown
---
type: Verification Record
title: Verification Plan & Evidence — Multi-Currency Refunds
description: Criteria-to-evidence mapping, dual-state flag coverage, blast-radius checks, and unified Gap list for payments-api@a3f9c1.
tags: [verification, testing, gap-list, payments]
status: draft
generated:
  by: fde-skills/verification-plan
  at: "2026-03-19T14:00:00Z"
sources:
  - id: reqs
    resource: /03-requirements.md
    title: Requirements Specification
  - id: test-data
    resource: /03c-test-data.md
    title: Test Data Strategy
  - id: ci-run
    resource: "CI run #4192 on payments-api@a3f9c1 (./gradlew test)"
    title: CI Test Execution
  - id: verify-sql
    resource: /references/verify-refund-currency.sql
    title: Refund Currency Parity Check (Attested Computation)
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "AC-1, AC-2, AC-4 and flag ON/OFF tests [confirmed] via assertion inspection; AC-3 staging check [confirmed]; Team D consumer & 40M scale [unverified]."
x-fde-owner: "team:payments-eng"
x-fde-skill: verification-plan
---

# Verification — Multi-Currency Refunds

## Executive Verdict
**4 of 4 functional ACs have confirmed evidence on `payments-api@a3f9c1` (both flag ON and OFF)** `[confirmed]`[^ci-run], backed by an attested SQL parity script (`/references/verify-refund-currency.sql`). **Three gaps remain in the unified Gap list (1 potentially silent):** unconfirmed `team:consumer-d` parser compatibility, 40M-row prod volume from `/03c-test-data.md`, and pre-2019 archive ledger records. Ready for `nfr-validation` and `release-readiness` review.

## Criteria → Evidence
| ID | Criterion | Named Evidence | Type | Flag ON/OFF | Confirmed | Build / Env / Date |
|---|---|---|---|---|---|---|
| AC-1 | EUR refund persists & returns `EUR` | `RefundServiceTest#eurRefundStoresCurrency` + `/references/verify-refund-currency.sql` | Auto + Attested | Both ✅ | `[confirmed]`[^ci-run] | `a3f9c1` CI, 2026-03-19 |
| AC-2 | Unsupported `JPY` returns HTTP 422 | `RefundControllerTest#unsupportedCurrency422` | Automated | Both ✅ | `[confirmed]`[^ci-run] | `a3f9c1` CI, 2026-03-19 |
| AC-3 | Pre-change `NULL` row defaults `USD` | Manual staging run by QA Engineer (`team:payments-qa`) | Manual | Both ✅ | `[confirmed]` | `a3f9c1` staging, 2026-03-19 |
| AC-4 | Cross-tenant / read-only gets HTTP 403 | `RefundAuthzIT#crossTenantAndReadOnlyDenied` | Automated | ON ✅ | `[confirmed]`[^ci-run] | `a3f9c1` CI, 2026-03-19 |

## Regression Surface (Blast Radius)
| Consumer | Check | Result | Confidence |
|---|---|---|---|
| `billing-web` | Consumer contract test (`BillingWebContractTest`) | ✅ Pass | `[confirmed]`[^ci-run] |
| `team:consumer-d` warehouse sync | Compatibility confirmation requested 2026-03-12 | ⏳ No reply | `[unverified]` |

## External Verification Packs (Non-Functional & AI)
- **NFRs:** Handled by `nfr-validation` (appended below as `## NFR validation`; do not duplicate table here).
- **AI / Agent checks:** Not applicable (no LLM or agent steps in scope).

## Gap list *(Unified — `verification-plan`, `test-data-strategy`, and `nfr-validation` append rows here)*
| # | Source | Unverified Condition | Why | To Close | Detectable if Wrong? |
|---|---|---|---|---|---|
| G-1 | `verification-plan` | `team:consumer-d` strict JSON parser compatibility | No response since 2026-03-12 | Escalate via `team:delivery-lead` or test consumer stub | **Partly** — consumer DLQ / 4xx |
| G-2 | `test-data-strategy` | Behavior at 40M-row prod volume | Staging holds 12k rows (`/03c-test-data.md`) | DBA `EXPLAIN` + 5% canary (`nfr-validation`) | Yes — APM p95 alert (<5m) |
| G-3 | `test-data-strategy` | Pre-2019 cold-archive ledger refunds | Archive schema excluded in R1 (`/03c-test-data.md`) | Out of scope for R1; track for Phase 2 | **No (silent)** if legacy archive queried |

## Evidence Quality Notes
- Inspected assertions in all 3 automated tests; mutated `RefundService.java:91` locally to confirm `AC-1` fails red, then reverted cleanly.

## Related concepts
- Requirements: [03-requirements.md](/03-requirements.md) · Test data: [03c-test-data.md](/03c-test-data.md)
- Attested verification script: `/references/verify-refund-currency.sql` (`type: Attested Computation`)
- Next: `nfr-validation`, `release-readiness`

[^ci-run]: CI run #4192 (`./gradlew test`, 206 passing) on `payments-api@a3f9c1` (2026-03-19).
```

## Common traps

- **Starting from the test suite instead of the criteria**, or accepting "unit tests" without naming exact tests and reading assertions.
- **Forgetting to import `03c-test-data.md` unrepresented limits** into `## Gap list` or creating a second duplicate Gaps section alongside `nfr-validation`.
- **Testing only `flag=ON`** without verifying `flag=OFF` rollback safety, or rounding 6/7 criteria up to "done."
