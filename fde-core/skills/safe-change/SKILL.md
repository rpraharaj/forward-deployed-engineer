---
name: safe-change
description: "Implement an already-specified change in an unfamiliar or high-stakes codebase with the smallest idiomatic, reversible diff, verified against acceptance criteria and recorded in 06b-change-log.md. Use when implementing grounded work touching legacy code, money, data, auth, or published contracts. Not for deciding what to build (requirements-to-spec), pinning untested legacy code first (characterization-tests), or large extractions (refactor-seams)."
---

# Safe change

Implementation discipline for code you don't own.

## Why this exists

An FDE writes code without years of intuition for hidden fragility — and under reviewers deciding whether you are safe to let near their system. Both constraints push the same way: **smaller, idiomatic, reversible diffs** where every hunk has an obvious reason to exist.

## When this applies / when it doesn't

Use for any change in a codebase you did not build — especially legacy code, thin test coverage, or paths touching money, personal data, auth, audit, or published contracts.

Skip for throwaway spikes, active emergency mitigations (do the minimum authorized fix via `incident-triage`, then come back here), or large structural extractions (`refactor-seams` *(fde-migration)*).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/04-feasibility.md` & `<workspace>/03-requirements.md` — landing zone and ACs
- `<workspace>/06-blast-radius-*.md` — callers, contracts, and consumers for non-local changes
- `<workspace>/01-environment.md` & `../_shared/stack-detection.md` — verified build/test commands
- Read `references/safe-change-patterns.md` (expand-contract migrations, rolling-deploy version skew, lockfile/formatter hygiene, dual-state flag testing) and `../_shared/change-review.md`
- **Untested code gate:** If the change site has no coverage, run `characterization-tests` **first**.

## Procedure

### 1. Establish a green baseline

```bash
git status && git rev-parse --short HEAD
<build command>   # from <workspace>/01-environment.md
<test command>
```

Record passing counts and any pre-existing failures before editing so pre-existing failures are never blamed on your diff. Preserve existing staged/unstaged/untracked work; create a branch matching the repo's naming convention only within agreed scope (`git switch -c <ticket>-<short-slug>`).

### 2. Read the neighbourhood for idiom

Inspect 2–3 adjacent files for naming, error handling, logging, null/absence conventions, and test style. **Match the local idiom**, even where you would do it differently. Raise genuinely harmful patterns separately via `solution-design` (ADR), never inside an unrelated feature diff.

### 3. Plan the smallest diff before editing

List exact target files (core behavior, ripple, published contract, migration, tests). If the list grows beyond `04-feasibility.md`, stop and check for scope creep or missed feasibility impact. If a **published API or event contract** changes, align versioning/compatibility with `contract-design` *(fde-platform)* before coding.

### 4. Apply safe-change engineering rules

Follow `references/safe-change-patterns.md`:
- Extend existing abstractions; do not generalize for hypothetical future use or add dependencies without an ADR (enterprise deps trigger license/CVE/mirror reviews).
- Apply **expand-contract** for schema/contract edits and check **rolling-deploy version skew** (Version N and N+1 running together).
- Keep lockfiles and untouched formatting clean — never run whole-file reformatters inside a functional diff.

### 5. Separate refactoring from behavior

Split mechanical refactoring (Commit/PR 1, zero behavior change) from functional behavior (Commit/PR 2) so reviewers verify each cheaply and `git bisect` stays clean.

### 6. Gate behind an existing feature flag when warranted

Flag when blast radius is medium/high, prod-scale behavior cannot be fully verified pre-release, staged rollout is needed, or deploy rollback is slow. Use the repo's existing flag mechanism, **test both flag OFF and flag ON states**, and record the **removal owner (role alias) and target date** in `06b-change-log.md`.

### 7. Draft the rollback before merging

Specify code revert cleanliness, schema reversibility (additive vs destructive), data written under the new shape, flag-off behavior, rollback duration, and any **one-way doors**. Multi-step rollbacks belong in `deploy-runbook`.

### 8. Verify against every acceptance criterion and blast-radius caller

Walk each criterion in `03-requirements.md` individually (naming the exact passing test or marking manual/gap for `07-verification.md`), then run the full suite plus blast-radius caller checks. Route data-handling diffs to `security-compliance-check`.

### 9. Self-review and draft the PR before pushing

Follow `../_shared/change-review.md` across branch commits **plus** staged, unstaged, and untracked changes. Strip debug logs, stray formatting, unused code, and real data in fixtures.

**Draft-before-PR/push guardrail:** Prepare the PR description (what changed, why, AC verification, blast radius, rollback, flag cleanup) as a draft first. Push branches, open PRs, or trigger CI/deploy actions **only with explicit user authorization** within agreed scope (`../_shared/workspace-conventions.md`).

**Stop** once the baseline delta, AC verification, dual-state flag/rollback checks, self-review, draft PR summary, and `<workspace>/06b-change-log.md` entry (with commit Revision SHA) are complete. Do not bundle unrelated drive-by refactors.

## Output template

Append an entry to `<workspace>/06b-change-log.md`. If missing, create it with OKF v0.3 frontmatter (`type: Verification Record`, updating `generated.at` and `x-fde-source-revision` on each append):

```markdown
---
type: Verification Record
title: Change Log — Multi-Currency Refunds
description: Chronological log of implemented diffs, baselines, feature flags, rollback rules, and AC verification.
tags: [change-log, implementation, rollback, payments]
status: draft
generated:
  by: fde-skills/safe-change
  at: "2026-03-18T14:20:00Z"
sources:
  - id: reqs
    resource: /03-requirements.md
    title: Requirements Specification
  - id: blast
    resource: /06-blast-radius-refund-currency.md
    title: Blast Radius Analysis
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Automated unit/integration tests and baseline diff [confirmed]; staging pre-migration check AC-3 [unverified]."
x-fde-owner: "team:payments-eng"
x-fde-skill: safe-change
---

# Change Log — Multi-Currency Refunds

## Executive Verdict
Implemented R1/R2 across 5 files in two clean commits (refactor separated from behavior) with an additive Flyway migration (`V219`) behind `refund-currency` (default OFF) `[confirmed]`. Automated checks pass for AC-1, AC-2, AC-4 (both flag states); AC-3 requires staging verification (`07-verification.md`) and diff requires `security-compliance-check`.

## 2026-03-18 — Multi-Currency Refund Persistence (`payments-api@a3f9c1`)

| Field | Value |
|---|---|
| **Requirement / Branch / PR** | R1, R2 · `PAY-418-refund-currency` · PR #842 (draft — awaiting push authorization) |
| **Revision** | `payments-api@a3f9c1` (from baseline `payments-api@9d11b0`) |
| **Baseline** | 206 passing, 0 pre-existing failures (`./gradlew test`) `[confirmed]` |
| **Diff Scope** | 5 files — core: 2, ripple: 1, contract (`contract-design`): 1, migration: 1 |
| **Feature Flag** | `refund-currency` (default OFF; both ON/OFF tested) — remove by 2026-05-01, owner `team:payments-eng` |
| **Rollback & Skew** | Revert PR or flip flag OFF (<30s); `V219` adds nullable column (safe under N/N+1 rolling skew) `[confirmed]` |
| **One-Way Doors** | None identified |
| **Verification** | AC-1 ✅ `RefundServiceTest#eurRefundStoresCurrency`, AC-2 ✅ `#unsupportedCurrencyRejected`, AC-4 ✅ `#crossTenantDenied`, AC-3 ⚠️ manual staging (`/07-verification.md`) |

## Gaps and unknowns
- AC-3 against pre-2019 staging records is `[unverified]` — owner `team:payments-eng` to execute during `verification-plan`.
- Pre-release data-flow check on new `refund.processed` field pending `security-compliance-check`.

## Related concepts
- Requirements: [03-requirements.md](/03-requirements.md)
- Verification: [07-verification.md](/07-verification.md)
- Next: `security-compliance-check`, `verification-plan`
```

## Common traps

- **Drive-by fixes, whole-file reformatting, or unapproved dependency/lockfile changes** inside a feature PR.
- **Mixing refactoring and behavior** in one commit, or skipping dual-state flag OFF/ON tests and rolling-deploy skew checks.
- **Pushing branches or opening PRs without explicit authorization**, or creating flags with no removal owner/date.
