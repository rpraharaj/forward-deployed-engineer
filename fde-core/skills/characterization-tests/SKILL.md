---
name: characterization-tests
description: "Pin the current behavior of untested legacy code — including existing bugs downstream callers may rely on — using golden-master, approval, or coarse-boundary tests verified with reachability and mutation checks before refactoring. Use before editing thin-coverage code, refactoring legacy modules, or when nobody knows what a function does. Not for new feature tests or applying the behavior change itself (safe-change, refactor-seams)."
---

# Characterization tests

Pinning what the code does now, so you can tell whether you changed it.

## Why this exists

Changing untested legacy code and verifying by eye is the highest-risk move in an enterprise codebase. Characterization tests invert normal unit tests: they do not assert what the code *should* do — they pin what it **currently does**, including bugs downstream systems may have adapted to (wrong rounding, empty string vs null, quirk ordering). Fixing bugs is a later, deliberate change with its own blast radius.

## When this applies / when it doesn't

**Applies:** About to change code with thin or zero coverage; before `refactor-seams` *(fde-migration)* or a risky `safe-change`; "nobody knows what that does, so we don't touch it."
**Does not apply:** Code already well covered by real assertions run in CI (doctests are not coverage unless collected); net-new code (write intent tests); throwaway spikes. When deliberately changing agreed-wrong behavior, still characterize the *surrounding* behavior you intend to preserve.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`.

- `<workspace>/01-environment.md` — working local test runner. If missing, run `env-bootstrap` or stop; you cannot characterize without executing tests.
- `<workspace>/04-feasibility.md` — exact change sites to protect.
- Detect the stack from `01-environment.md` or `../_shared/stack-detection.md`, then read `references/harness-by-stack.md`. Do not assume `repo-recon` already ran.

## Procedure

### 1. Find the cheapest seam

Prefer seams that need zero production edits:
1. Public function with in-memory inputs/outputs
2. Class with injectable dependencies (prefer hand-written fakes over interaction mocks)
3. Coarse HTTP, RPC, or CLI boundary — slower, but needs no internal understanding
4. Database or file state snapshot inside a rolled-back transaction or container
5. No seam — introduce the smallest possible seam in its own commit, characterizing outside it *before* and *after*

### 2. Capture realistic, sanitized inputs

Derive input shapes (never copy raw production PII — synthesize values per `test-data-strategy`) from: production log shapes, existing/disabled fixtures, DB value distributions, boundary values (empty, null, zero, negative, max, unicode), and every weird special-case branch visible in the code.

### 3. Record current behavior and make snapshots deterministic

Run the code and pin the actual output (assertions or approval/golden files). Apply the **Determinism & Scrubber Checklist** in `references/harness-by-stack.md` (freeze clock/UTC, seed RNG, scrub UUIDs/timestamps, canonicalize map/SQL order) and confirm snapshot auto-update is OFF in CI.

**Annotate every known-wrong behavior you pin** so a future engineer does not "helpfully" fix it:

```text
// CHARACTERIZATION: pins current behavior, not intended spec.
// Rounds half-down; financial spec expects half-up (see ADR-0007).
// Do not fix here — downstream settlement may depend on this output.
```

### 4. Prove the tests reach the change site

Cover the region you are changing, not the entire legacy class. Confirm reachability with the stack's coverage tool (`references/harness-by-stack.md`) or a temporary throw/log probe. Untested belief that a test exercises a line is worthless.

### 5. Prove the tests fail on a mutation

**Do not skip this.** On an authorized disposable local copy (preserving all user edits), invert a condition or alter a constant at the change site and confirm the characterization test turns red, then revert the mutation and confirm green. If isolation or authorization is unavailable, record the mutation check as `[unverified]`.

### 6. Stage or commit the baseline separately — then STOP

Keep characterization tests in their own diff/commit/PR *before* any behavior change (commit/PR only when authorized). This proves the net passes against unmodified code, preserves `git bisect`, and leaves durable value even if the feature is canceled.

**Stop** after Step 6 when: (a) characterization tests pass on unmodified code, (b) change-site reachability and mutation checks are recorded (or marked `[unverified]` with reason), (c) pinned quirks are annotated, and (d) the summary is logged in `<workspace>/06b-change-log.md`. **Hand off the actual behavior change or refactor to `safe-change` or `refactor-seams` *(fde-migration)*** — do not mix characterization scaffolding and behavior edits in the same diff.

## Output template

Append or create `<workspace>/06b-change-log.md` (preserving existing entries):

````markdown
---
type: Verification Record
title: Change log — <engagement>
description: Characterization baselines, reachability/mutation evidence, and pinned legacy quirks prior to behavior changes.
tags: [characterization, testing, legacy-safety]
status: live
generated:
  by: fde-skills/characterization-tests
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: env
    resource: ./01-environment.md
    title: Local environment and test baseline
  - id: feas
    resource: ./04-feasibility.md
    title: Target change sites
  - id: cov-run
    resource: "pytest --cov=refunds tests/test_refund_char.py (24 passed, lines 88-140 100%)"
    title: Characterization suite execution and coverage run
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "24 cases passing, change-site coverage and mutation check confirmed locally; production batch edge shapes inferred from staging"
x-fde-owner: "team:payments-eng"
x-fde-skill: characterization-tests
---

# Change log — <engagement>

## Executive verdict
`RefundCalculator.calculate()` (lines 88–140) is pinned by 24 deterministic characterization tests `[confirmed]`[^cov-run], including two annotated legacy quirks. Reachability and manual mutation checks passed; ready for handoff to `safe-change` in a separate diff.

## Characterization — `RefundCalculator`
| Field | Value | Confidence |
|---|---|---|
| Target change site | `src/refunds/calculator.py:88-140` | `[confirmed]`[^feas] |
| Seam used | Public `calculate()` in-memory + frozen UTC clock | `[confirmed]` |
| Input cases | 24 (18 synthesized from staging log shapes + 6 boundary) | `[inferred]` |
| Coverage of change site | 100% branch coverage on lines 88–140 | `[confirmed]`[^cov-run] |
| Mutation check | Inverted guard at `:94` -> 7/24 tests failed; reverted -> 24/24 green | `[confirmed]`[^cov-run] |
| Diff / PR status | Isolated baseline PR #418 (pre-change) | `[confirmed]` |

### Pinned known-wrong behaviors
- `:112` — Rounds half-down instead of half-up (`CHARACTERIZATION` comment added; see `ADR-0007`) `[confirmed]`.
- `:131` — Returns `""` instead of `None` for unknown currency codes `[confirmed]`.

### Evidence snippet
```bash
pytest --cov=src/refunds/calculator --cov-report=term-missing tests/test_refund_char.py
# 24 passed in 0.42s | src/refunds/calculator.py lines 88-140: 0 missed [confirmed]
```

## Gaps and unknowns
- Production log samples from quarter-end batch runs were unavailable; corner-case currency rounding on zero-decimal JPY amounts is `[unverified]` — owner: FinOps Lead (`team:finops`).

## Related concepts
- [Environment guide](./01-environment.md)
- [Feasibility probe](./04-feasibility.md)
- [Verification plan](./07-verification.md)
````

## Common traps

- **Fixing bugs while characterizing** — pin and annotate them; downstream code may depend on the quirk.
- **Mixing characterization tests and behavior changes in one diff** — stop after Step 6 and hand off to `safe-change`.
- **Skipping the mutation check** or trusting a test by its name without reading its assertions.
- **Non-deterministic snapshots** (wall clock, UUIDs, unsorted maps) that flake and get deleted.
- **Counting uncollected doctests as test coverage.**
