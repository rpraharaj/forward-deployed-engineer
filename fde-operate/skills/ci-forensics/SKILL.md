---
name: ci-forensics
description: "Diagnose a red, flaky, or slow CI/CD build or test pipeline by classifying the failure first—genuine break, flake, environment drift, ordering dependency, resource contention, floating upstream drift, or poisoned cache—before fixing. Use when CI builds fail, tests pass locally but fail in CI, suites flake, or 'just re-run it' is normal. Not for ETL/data pipelines (data-pipeline-work), live outages (incident-triage), or building CI from scratch."
---

# CI forensics

Getting the CI/CD build and test pipeline back to meaning something.

## Why this exists

A flaky CI/CD pipeline is worse than no pipeline. Once "just re-run it" becomes the standard response to a red build, the suite stops being a signal—and the genuine regression it catches gets re-run away like all the others.

The core discipline is diagnosing the **failure class** before touching code or CI config. All seven classes present identically from the outside—a red job—yet require opposite fixes.

## When this applies

- A CI/CD build or test pipeline is failing and the root cause is unclear
- Tests pass locally but fail in CI
- Builds or test suites fail intermittently ("just re-run it" is normal)
- The pipeline is too slow to give timely developer feedback

## When it doesn't

- A single obvious compile or test failure with a clear cause — fix it directly
- An ETL, streaming, or analytics pipeline failure — use `data-pipeline-work` *(if `fde-data` is installed)*
- Production is broken — use `incident-triage` *(if `fde-core` is installed)*
- No CI/CD pipeline exists yet — design and build one first

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/01-environment.md` *(optional)* — working local build for local-vs-CI comparison
- CI build logs and recent run history (minimum 20–50 runs if available)

## Procedure

### 1. Classify the failure before fixing anything

Seven classes present identically as a red build and need completely different fixes:

| Class | Signature | Fix direction |
|---|---|---|
| **Genuine break** | Fails deterministically on the same assertion; correlates with a commit | `git bisect` and fix the regression |
| **Flake** | Same commit SHA both passes and fails across runs | Eliminate nondeterminism (time, RNG, async wait) |
| **Environment drift** | Passes locally, fails in CI; or broke without code changes | Align toolchain, locale/TZ, OS, and env vars |
| **Ordering dependency** | Passes alone, fails in suite or under parallel/shuffled order | Isolate shared static, DB, or filesystem state |
| **Resource contention** | OOMs, socket/lock timeouts, spikes during busy CI windows | Bound concurrency, size runners, fix leaks |
| **Floating upstream drift** | Unchanged commit breaks after external update (`:latest`, unpinned Actions `@v4`, Docker Hub `429`) | Pin digests/SHAs, mirror base images, lock deps |
| **Poisoned cache / runner** | Fails only on specific self-hosted runners or clears on cache bust | Invalidate/key cache properly; make runners ephemeral |

The fastest split: **does the exact same commit SHA both pass and fail?** Read build history first—staring at one log hides rate, clustering, and runner correlation.

### 2. Reproduce with targeted commands

Choose the reproducer that matches your leading hypothesis:

```bash
# 1. Flake rate on an unchanged commit (5–10 stress runs)
for i in $(seq 1 5); do <test-cmd> >/dev/null 2>&1 && echo "$i pass" || echo "$i FAIL"; done

# 2. Genuine regression — pinpoint the exact introducing commit
git bisect start HEAD <last-known-good-sha> && git bisect run <fast-test-cmd>

# 3. Ordering dependency — randomize or reverse test order
pytest --randomly-seed=last            # Python (pytest-randomly)
go test -count=5 -shuffle=on ./...     # Go
```

Check build history for: onset timestamp vs commits/infra changes, failure rate (5% vs 60%), test clustering, and correlation with runner host or time of day.

### 3. Diff local vs CI with the three-layer version-pin survey

Never conclude a toolchain version is unpinned from dedicated dotfiles alone. Check all **three layers** and record disagreements:

1. **Dedicated pin files:** `.nvmrc`, `.node-version`, `.python-version`, `.ruby-version`, `.tool-versions`, `.sdkmanrc`, `rust-toolchain.toml`, `global.json`, `.java-version`.
2. **Manifest version fields + root hoists:** `package.json` (`engines` / root workspace), `pom.xml` (`<java.version>` / parent POM), `*.csproj` (`TargetFramework` / `Directory.Build.props`), `pyproject.toml` (`requires-python`), `go.mod`/`go.work`, `Cargo.toml` (`[workspace.package]`), `build.gradle*` (`gradle/libs.versions.toml`).
3. **CI workflow toolchain setup:** matrix keys (`node-version:`, `java-version:`, `rust:`), setup actions (`setup-node`, `setup-java`, `setup-python`), and container image tags/digests.

Also diff: env vars absent in CI, UTC/`C` locale vs local TZ, CPU/RAM/disk limits, restricted CI network egress, filesystem case sensitivity (macOS vs Linux), and stale local incremental build artifacts vs CI clean checkout.

### 4. Isolate nondeterminism and CI infrastructure faults

- **Time / clocks:** `now()` assertions, midnight/DST boundaries, tight timeouts on loaded agents.
- **State & concurrency:** shared static caches, unreset DBs, temp files, port collisions, thread races on different core counts.
- **Uncontrolled external calls:** unit tests hitting live sandboxes are a flake source—isolate them with fakes while preserving dedicated integration/contract suites against controlled containers or approved sandboxes.
- **Floating tags & caches:** replace `:latest` / unpinned GitHub Actions with SHA pins; include lockfile + OS + toolchain hash in cache keys; verify whether self-hosted runners clean `/tmp`, Docker layers, and background processes between jobs.

### 5. Separate "green now" from "make it right" (quarantine governance)

Both modes are legitimate; conflating them destroys pipeline trust:

- **Green now (stopgap):** quarantine the specific flaky test, pin the drifting image/action, or bust the poisoned cache to unblock delivery.
- **Make it right:** fix the nondeterminism, align versions across all three layers, or make runners ephemeral.

**Quarantine governance:** Never delete coverage or add blanket suite-wide retries (blanket retries turn visible flakes into silent risk). Keep quarantined tests **executing in a non-blocking nightly lane** so bit-rot stays visible and fixes can be verified before re-enabling, and assign every quarantine an explicit owner (`team:<role>`), ticket, and expiry date.

### 6. Treat slowness as a correctness problem and report verification impact

Profile stage and test durations to find the top 3–5 bottlenecks; parallelize independent shards, split fast PR gates from slower integration suites, and cache dependencies cleanly without deleting test coverage.

Record the honest reliability state so `verification-plan` and `release-readiness` *(if `fde-core` is installed)* do not treat a green build from a 60%-reliable or heavily quarantined pipeline as release evidence.

**Stop** when the failure is classified with primary evidence, at least one dominant class is fixed or placed under governed quarantine (nightly non-blocking lane + owner + expiry date), and the verification impact is recorded in `<workspace>/07b-ci-notes.md`. Do not try to refactor an entire flaky test estate in one pass.

## Output

Write `<workspace>/07b-ci-notes.md` (`type: Verification Record`):

````markdown
---
type: Verification Record
title: CI Forensics — Payments Build & Test Pipeline
description: Classification, root causes, governed quarantines, and verification impact for the payments CI pipeline.
tags: [ci-cd, reliability, verification]
status: draft
generated:
  by: fde-skills/ci-forensics
  at: "2026-04-12T10:30:00Z"
sources:
  - id: ci-history
    resource: "ci://payments-pr-gate/runs/1401-1450"
    title: "Last 50 PR-gate pipeline runs (2026-04-01 to 2026-04-12)"
  - id: workflow
    resource: ".github/workflows/ci.yml"
    title: "PR build and test workflow"
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-svc@9c4e12b
x-fde-confidence: "Failure rates and Java/cache drift [confirmed] from 50 CI runs; self-hosted runner cleanup behavior [inferred] pending infra audit."
x-fde-owner: "team:payments-platform"
x-fde-skill: ci-forensics
---

# CI Forensics — Payments Build & Test Pipeline

**Executive verdict:** PR-gate pass rate on unchanged commits was **62%** across 50 runs `[confirmed]`[^ci-history], making green builds unusable as release evidence. Fixing unpinned base-image drift and a shared static cache lifted reliability to **96%** `[confirmed]`[^ci-history]; two order-dependent reconciliation tests remain quarantined in a non-blocking nightly lane until 2026-05-01.

```mermaid
flowchart LR
  Red["Red CI Run"] --> SameSHA{"Same SHA passes & fails?"}
  SameSHA -- Yes --> FlakeCheck{"Runner or Cache specific?"}
  FlakeCheck -- Yes --> Poison["Poisoned Cache / Runner"]
  FlakeCheck -- No --> Nondet["Flake / Ordering / Contention"]
  SameSHA -- No --> CodeChange{"Correlates with commit?"}
  CodeChange -- Yes --> Genuine["Genuine Break (git bisect)"]
  CodeChange -- No --> Drift["Env Drift or Floating Tag"]
```

## Pipeline state & 3-layer version survey
- **Pass rate (unchanged SHA):** 62% → 96% `[confirmed]`[^ci-history] · **Median duration:** 31 min (target < 10 min)
- **Version pins:** Layer 1 none; Layer 2 `pom.xml:18` `<java.version>21</java.version>` `[confirmed]`; Layer 3 `.github/workflows/ci.yml:22` used `eclipse-temurin:latest` (drifted to 22) `[confirmed]`[^workflow] → pinned to digest.

## Failures by class
| Class | Count (50 runs) | Evidence / Example | Mode & Status |
|---|---|---|---|
| Floating upstream drift | 9 | `eclipse-temurin:latest` + Docker Hub `429` `[confirmed]`[^workflow] | Right — pinned digest & mirror |
| Ordering dependency | 6 | `OrderCache` static state in `OrderSyncTest` `[confirmed]` | Right — reset in `@AfterEach` |
| Poisoned cache / runner | 3 | Stale `.m2` cache on `runner-04` `[inferred]`[^ci-history] | Green now — cache key + lockfile hash |
| Genuine break | 1 | Null currency regression (`git bisect` → `7a1b3c`) `[confirmed]` | Right — fixed |

## Governed stopgaps & verification impact
| Item | Non-blocking lane | Owner | Remove by | Verification gap |
|---|---|---|---|---|
| `ReconciliationBatchTest` (2 cases) | `nightly-quarantine.yml` | `team:payments-core` | 2026-05-01 | Reconciliation batch coverage absent from PR gate |

## Gaps and unknowns
- Self-hosted runner `/tmp` cleanup policy between jobs is `[unverified]` — owner: `team:infra-ci`.

## Related concepts
- [Environment guide](/01-environment.md)
- [Verification plan](/07-verification.md)
- [Release readiness](/08-release-readiness.md)
````

## Common traps

- **Fixing before classifying.** Seven classes share one symptom (red build) and have unrelated fixes.
- **Checking only `.nvmrc` / `.tool-versions` for pins.** Always run the three-layer survey (dotfiles, manifests + root hoists, CI setup actions).
- **Blanket retries.** Converts a visible flake into silent risk and destroys pipeline signal.
- **Silent quarantine.** Deleting or skipping tests without a non-blocking nightly lane, owner, and expiry date permanently erodes coverage.
- **Treating an untrusted green build as release evidence.** Always report the true pass rate and quarantined coverage gaps downstream.
