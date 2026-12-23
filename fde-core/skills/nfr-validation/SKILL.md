---
name: nfr-validation
description: "Measure declared non-functional requirements under realistic conditions — load, soak, query plans, failure boundaries, recovery, alert firing, and runtime audit logging — appending measured verdicts and conditions to 07-verification.md. Use before release when NFRs exist in 03b-nfrs.md or when a performance/resilience claim lacks numbers. Not for defining targets (nfr-baseline), active outages (incident-triage), or full diff data-flow review (security-compliance-check)."
---

# NFR validation

Measuring what was promised — and proving how the system behaves when dependencies fail.

## Why this exists

`nfr-baseline` writes down the targets; this skill finds out whether they hold. Without it, go/no-go meetings accept "performance should be fine" as evidence because measuring feels slower than shipping. Equally often, failure boundaries are never tested until a slow upstream exhausts the connection pool in production.

An NFR verified by assertion is not verified. Every measurement carries its exact conditions, and every unmeasured target becomes an explicit gap for `release-readiness`.

## When this applies / when it doesn't

Use before release against declared NFRs in `03b-nfrs.md`, when someone asserts performance or resilience without numbers, when a change alters query shape/data volume/call patterns, or when CAB requires empirical evidence.

Skip when no NFRs exist yet (run `nfr-baseline` first), for trivial internal tooling, or during an active production outage (`incident-triage`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/03b-nfrs.md` — **required.** Targets, baselines, and silent-failure checks.
- `<workspace>/03c-test-data.md` *(recommended)* — dataset scale, edge cases, and what staging does **not** represent (essential to qualify performance results).
- `<workspace>/07-verification.md` — this skill appends `## NFR validation` to it and merges unmeasured rows into its shared `## Gap list`. If missing, bootstrap it with valid OKF v0.3 frontmatter (`type: Verification Record`) and state in `x-fde-confidence` that `verification-plan` has not run yet.
- Read `references/validation-methods.md` for soak/memory-leak, DB `EXPLAIN` at prod scale, DR restore, alert firing, and dual-state flag validation.

## Procedure

### 1. Match the baseline measurement method

If the baseline came from 30-day APM p95, a local single-threaded microbenchmark is not comparable. Match the metric, percentile, and workload shape — or state plainly why they are not directly comparable. Record **what, where, under what load/data scale (citing `03c-test-data.md`), over what window, and at which revision**.

### 2. Validate performance, query plans, and soak behavior

Use realistic mixed traffic rather than single-endpoint bursts. Where no prod-scale load environment exists (common in enterprise), do not fabricate a pass — pick the honest option in order:

1. Measure in staging and state the scale delta explicitly (plus DB `EXPLAIN` plan comparison at prod row counts per `references/validation-methods.md`).
2. Measure the changed operation in isolation and tag `[inferred]`.
3. Ship behind a flag with a staged rollout (e.g., 5% canary) and validate live via `post-deploy-watch` *(fde-operate)* — legitimate when staging cannot mirror prod scale.
4. Record an unmeasured gap in the shared `## Gap list` for `release-readiness`.

### 3. Test failure boundaries and recovery

Default to an isolated non-production environment. Option 3 above does **not** authorize production fault injection; production fault experiments require separate change approval with defined blast radius, abort thresholds, restoration steps, and operator. Always restore dependencies and verify recovery even on failure.

Test four modes per dependency: **down** (does degradation match `03b-nfrs.md`?), **slow** (e.g., 10s latency — often worse than down because it exhausts pools/threads), **partial failure**, and **unaided recovery** (does it heal when upstream returns without a restart?). Also run applicable checks from `references/validation-methods.md` (alert firing, dual-state flag toggling, DR restore).

### 4. Verify runtime audit logging and log hygiene

Check that runtime audit outputs actually contain the required fields (actor, timestamp, before/after) and retention wiring declared in `03b-nfrs.md`. Scan an approved redacted runtime log sample for unintended sensitive fields:

```bash
# POSIX ERE (portable across BSD/macOS and GNU grep). Filenames only — never print matching values.
grep -rilE "(email|card|ssn|passport|token|password)[\"']?[[:space:]]*[:=]" <approved-log-sample-directory>
```

Inspect flagged files only in an approved local viewer; record file/line references and redacted findings only.

**Boundary vs `security-compliance-check`:** This step validates *observed runtime log/audit outputs* against NFRs. Tracing every sensitive field across code diffs, caches, events, third-party trackers, secrets history, TLS, and authorization belongs to `security-compliance-check`.

### 5. Report verdicts with conditions and reconcile the shared gap list

Never round a marginal staging result (e.g., 0.98s vs 1.0s at 1/10th prod volume) into a clean pass. Append `## NFR validation` to `<workspace>/07-verification.md` (updating frontmatter `generated.at` and `sources` while preserving existing sections and `x-*` keys), and **merge any unmeasured NFRs directly into the existing `## Gap list` table** (tagging `Source: nfr-validation`) rather than creating a duplicate `### Gaps` section.

**Stop** when every applicable NFR from `03b-nfrs.md` has either a measured verdict with explicit conditions or an entry in the shared `## Gap list`, and failure-boundary + recovery results are recorded. Do not fabricate measurements when environments are absent.

## Output template

If `<workspace>/07-verification.md` does not exist yet, create it with OKF v0.3 frontmatter (`type: Verification Record`, `x-fde-skill: nfr-validation`); otherwise preserve its frontmatter, update `generated.at` and `sources`, append `## NFR validation`, and add rows to the single `## Gap list`:

```markdown
## NFR validation

**Date:** 2026-03-19 · **Revision:** `payments-api@a3f9c1` · **Environment:** staging (12k orders vs 40M prod per `/03c-test-data.md`)

### Executive Verdict
Three of five declared NFRs passed in staging; **N5 (FX degradation) failed** because `FxClient` lacks a timeout and exhausts the connection pool in ~40s under a 10s upstream stall `[confirmed]`[^nfr-run]. Production-volume latency (N1 at 40M rows) remains unmeasured and is queued for 5% canary validation under `post-deploy-watch` *(fde-operate)*.

### Measurements & Verdicts
| NFR | Target | Measured | Conditions (Env / Scale / Duration / Flag) | Verdict | Confidence |
|---|---|---|---|---|---|
| N1 Refund p95 | < 1.0s @ 50 req/s | 0.91s | staging, 50 req/s, 30 min, 12k orders, flag ON | ⚠️ marginal (scale delta) | `[confirmed]`[^nfr-run] |
| N1 Query plan | Index scan @ 40M | Index Scan (`idx_refunds_order`) | DBA read-replica `EXPLAIN` (40M rows) | ✅ pass | `[inferred]` |
| N4 Alerting | Page < 5 min | 90s to `#payments-oncall` | staging FX fault injection, alert auto-resolved | ✅ pass | `[confirmed]`[^nfr-run] |
| N5 FX down | Original-currency 200 | HTTP 500; pool exhausted @ 40s | staging, 10s FX stall (`FxClient.java:31` no timeout) | ❌ fail (blocker) | `[confirmed]`[^nfr-run] |
| N6 Audit/Logs | Actor+before/after; 0 PII | Fields present; 0 regex hits | 7-day staging log sample (POSIX scan) | ✅ pass (sample only) | `[confirmed]`[^nfr-run] |

### Failure-Boundary & Recovery Matrix
| Dependency | Down | Slow (10s) | Recovers Unaided? |
|---|---|---|---|
| FX service | HTTP 500 (no fallback) | **DB/HTTP pool exhausted in 40s** | No — pod restart required |

*(Merge unmeasured rows below into the single `## Gap list` table of `/07-verification.md` — do not duplicate the section.)*

| # | Source | Unverified | Why | To Close | Detectable if Wrong? |
|---|---|---|---|---|---|
| G-N1 | `nfr-validation` | Refund p95 at 40M-row prod concurrency | Staging holds 12k orders (`/03c-test-data.md`) | 5% canary rollout via `post-deploy-watch` *(fde-operate)* | Yes — APM p95 alert (< 5 min) |

[^nfr-run]: Staging load, fault-injection, and log-scan run on `payments-api@a3f9c1` (2026-03-19).
```

## Common traps

- **Measuring differently from the baseline** or reporting a number without load, environment, data scale, and revision.
- **Only testing dependency-down** — a slow dependency (10s stall) exhausts pools and reveals missing timeouts/recovery bugs.
- **Creating a duplicate `### Gaps` table** in `07-verification.md` instead of consolidating into the single `## Gap list`.
- **Using non-portable GNU `\s` in `grep -E`** or printing raw PII values from log scans into workspace artifacts.
