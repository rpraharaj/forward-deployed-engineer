---
name: rapid-prototype
description: "Build and run a timeboxed thin-slice prototype with synthetic inputs and a Shortcuts & Fakes Register to test a risky assumption before production investment. Use when needing a quick runnable PoC, testing a disputed rule or AI workflow on sample data, or validating UX/integration risk in hours. Not for paper feasibility reviews (feasibility-probe), presenting an existing build (customer-demo), or production edits (safe-change)."
---

# Rapid prototype

**Maturity:** Stable procedure for hypothesis-driven prototyping. Verify code isolation, synthetic data boundaries, and expiry controls in the target engagement.

## Why this exists

Teams burn weeks debating whether a rule, UX flow, or integration will actually work — or worse, ship a throwaway demo straight into production with hardcoded credentials, in-memory state, and cherry-picked AI outputs. A rapid prototype tests the single riskiest assumption with the lowest faithful fidelity, marks every shortcut and fake explicitly, and hands an honest **Shortcuts & Fakes Register** to `prototype-to-production` if the hypothesis passes.

## When this applies / when it doesn't

Use when a working thin slice is the cheapest honest way to resolve a concrete product, data, AI, or integration uncertainty inside a strict timebox (hours to 2 days).

- **Paper feasibility without code** → use `feasibility-probe` *(fde-core)* when reading the codebase answers the question without building a slice.
- **Presenting an existing build** → use `customer-demo` when the solution already exists and needs a rehearsed decision walkthrough.
- **Agreed production change** → use `safe-change` *(fde-core)* when modifying production code paths under normal verification and change control.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Stakeholder Brief`, `title`, `description`, `tags`, `status` — `draft | reviewed | stable | approved | deprecated` with `superseded_by` when deprecated, `stale_after` set to the prototype expiry date, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use synthetic fixtures only; never place production customer data, secrets, credentials, PII, or colleague remarks in prototype code or artifacts.
- **Authority & fallback:** Build only inside an agreed disposable directory or isolated branch; never alter production paths, install unapproved global dependencies, or hit live customer systems without explicit authorization. If execution or writes are blocked, supply a self-contained runnable example and label it `[unverified: unrun]`.

**Skill-specific inputs:** Riskiest assumption, observable pass/fail criterion, time budget, permitted disposable build directory, and whether AI/LLM inference is in scope.

## Procedure

### 1. Select prototype fidelity using the Fidelity-vs-Risk Matrix

Match the build to the exact risk being tested; never build a glossy UI to "prove" a backend integration:

| Prototype mode | Primary risk tested | What MUST be real | What may be faked | Cannot prove |
|---|---|---|---|---|
| **UI thin slice** | Operator comprehension, workflow sequence, decision UX | Real screen flow, realistic synthetic edge-case payloads | Persistence, auth, downstream APIs (labeled stubs) | Latency, permissions, concurrency, data quality |
| **Data / rule spike** | Disputed business logic, schema mapping, AI extraction quality | Real rule engine / prompt / transform on representative synthetic set | UI (CLI or notebook output is fine), external side effects | End-user adoption, peak throughput, SSO |
| **Live integration spike** | Auth handshake, API dialect, rate limits, error semantics | Real sandbox endpoint, real contract payload, real timeout/retry | UI, full backfill volume, production scale | Multi-tenant scale, full failover |

Define the pass, revise, and kill criteria before writing line one.

### 2. Enforce anti-production-creep markers

Before running or sharing the slice, bake in explicit guardrails so a demo never silently graduates to production:
- Place `PROTOTYPE — DO NOT DEPLOY` in the UI banner, CLI header, and top of every entry-point file.
- Set an explicit **expiry date** (e.g., 14 days) in code comments and OKF `stale_after`, with a named cleanup owner.
- Use **zero production data and zero production credentials** — synthetic fixtures and sandbox/local stubs only.
- Isolate all code in a disposable folder (e.g., `prototypes/<name>/`) or unmerged scratch branch — never inside production source trees.

### 3. Implement one complete thin slice + AI anti-cherry-picking rule

Build one executable entry point that runs an input all the way through the disputed decision to an observable output:
- Include at least one **normal path** and one **counterexample/boundary case** that would expose a naive implementation.
- **AI-spike 5–10 input anti-cherry-picking rule:** Whenever the prototype invokes an LLM, classifier, or retrieval pipeline, you MUST run a fixed set of **5–10 synthetic inputs** recorded verbatim before tweaking prompts — including **at least 2 hard/failure cases** (ambiguous phrasing, missing required fields, conflicting policy, or out-of-scope input). Report every result (passes *and* failures); never cherry-pick 2 clean prompts as proof of quality.

### 4. Run, reset, and populate the Shortcuts & Fakes Register

Execute from a clean state, record exact command, working directory, and observed output, then reset state and verify no unintended persistence or side effects occurred. Document every shortcut, stub, hardcoded parameter, and missing production control in the **Shortcuts & Fakes Register** so `prototype-to-production` can consume it directly without rediscovering hidden debt.

### 5. Make the timebox decision and route handoffs

At the time limit (or earlier if the question is answered), record one explicit verdict: **Pursue**, **Revise**, **Discard**, or **Blocked**.
- If **Pursue** → hand the Shortcuts & Fakes Register to `prototype-to-production` (and `customer-demo` if stakeholder presentation is needed).
- If **Discard** → record the invalidated assumption and cleanup command so the team never re-tests the same dead end.

**Stop** at the agreed time budget or once the pass/fail criterion is observed. Save partial work and blockers rather than silently expanding into production code.

## Output template

Write `<workspace>/engage/prototype-<name>.md` (example populated with synthetic data):

```markdown
---
type: Stakeholder Brief
title: Rapid prototype — Dispatch cutoff & AI exception classifier
description: Timeboxed data/rule spike validating 17:00 dispatch cutoff logic and AI hold-reason classification on 6 synthetic orders.
tags: [engage, prototype, dispatch-cutoff]
status: draft
stale_after: "2026-06-24T00:00:00Z"
generated:
  by: fde-skills/rapid-prototype
  at: "2026-06-10T18:30:00Z"
sources:
  - id: spike-script
    resource: "prototypes/dispatch-cutoff/run_spike.py:1-95"
    title: Disposable dispatch cutoff spike
  - id: workshop-rec
    resource: /engage/workshop-order-cutoff.md
    title: Order cancellation cutoff workshop
x-fde-engagement: acme-fulfillment
x-fde-source-revision: fulfillment-svc@a1b2c3d
x-fde-confidence: "Cutoff rule and 6 synthetic inputs [confirmed] locally; live ERP latency and auth [unverified: stubbed]."
x-fde-owner: "team:fde-delivery"
x-fde-skill: rapid-prototype
---

# Rapid prototype — Dispatch cutoff & AI exception classifier

**Executive Verdict:** **Revise before pursuing** — deterministic 17:00 UTC cutoff routing passed 2/2 boundary checks [confirmed: `python3 prototypes/dispatch-cutoff/run_spike.py`][^spike-script], but the AI exception classifier failed 1 of 2 hard cases (ambiguous dual-timezone note misrouted to `auto_release` instead of `human_review`). Keep the deterministic gate, add a confidence/ambiguity fallback, and do **not** promote this slice (`PROTOTYPE — DO NOT DEPLOY`, expires `2026-06-24`).

## Experiment contract and isolation

- **Mode:** Data / rule spike · **Budget:** 3h (used 2.5h) · **Guardrails:** `PROTOTYPE — DO NOT DEPLOY` header, synthetic fixtures only, isolated in `prototypes/dispatch-cutoff/`, cleanup owner `team:fde-delivery` by `2026-06-24`.
- **Run & reset:** `python3 prototypes/dispatch-cutoff/run_spike.py --fixtures synthetic_orders.json` (stateless; verify `git status` clean).

## Test matrix (including AI 5–10 input anti-cherry-picking set)

| Case | Type | Input summary (synthetic) | Expected | Observed | Status |
|---|---|---|---|---|---|
| C1 | Normal | Order at `16:59:59Z`, clear address | `same_day` | `same_day` | `[confirmed]` Pass |
| C2 | Boundary | Order at `17:00:00Z`, clear address | `next_day` | `next_day` | `[confirmed]` Pass |
| C3 | Normal | "Customer requested Friday hold" | `hold_requested` | `hold_requested` | `[confirmed]` Pass |
| C4 | Normal | "Damaged SKU — replace before ship" | `warehouse_review` | `warehouse_review` | `[confirmed]` Pass |
| C5 | Hard / fail | "Ship today if PST, else hold" (ambiguous TZ) | `human_review` | `auto_release` | `[confirmed]` **Fail** |
| C6 | Hard / fail | Empty note + missing destination postal code | `human_review` | `human_review` | `[confirmed]` Pass |

## Shortcuts & Fakes Register (handoff to `prototype-to-production`)

| Boundary | Real vs faked | Shortcut taken | Failure if kept in prod | Target disposition |
|---|---|---|---|---|
| Auth & tenancy | Faked | No auth header; single hardcoded tenant `synth-01` | Cross-tenant data leak | Replace (AuthN/AuthZ) |
| State & concurrency | Faked | In-memory Python dict; single-threaded CLI | Double-dispatch race condition | Replace (DB lock + idempotency) |
| ERP webhook | Faked | Local JSON fixture stub | Real 429/503 retries & timeouts untested | Investigate (live sandbox spike) |
| AI classifier | Real (sandbox) | Zero-shot prompt, no schema guard, no latency cap | Misroutes ambiguous notes; unbounded token spend | Harden + add fallback gate |

## Decision and next steps

- **Verdict:** **Revise** — tighten classifier abstention on ambiguous timezone notes (1h), re-run all 6 cases plus 2 new hard cases, then route to `prototype-to-production` (and `ai-evaluation` if installed).

## Gaps and unknowns

- Live ERP sandbox webhook payload schema and rate limits remain `[unverified]` — owned by `team:integrations`.

## Related concepts

- [Discovery Workshop — Order Cutoff](/engage/workshop-order-cutoff.md)
- [Prototype-to-Production Transition](/engage/transition-dispatch-cutoff.md) *(downstream consumer of Shortcuts Register)*
```

## Common traps

- **Polishing the wrong layer:** Spending two hours on CSS when the real risk is an untested API auth contract or data-join invariant.
- **Silent production creep:** Deploying a prototype without `PROTOTYPE — DO NOT DEPLOY` markers or an expiry date until it accidentally becomes a load-bearing internal tool.
- **Cherry-picking AI demos:** Testing 2–3 clean prompts and omitting hard/ambiguous failure cases creates false confidence that collapses on day one of a pilot.
- **Using production data or credentials:** Copying real customer exports or live API keys into a scratch script violates privacy and turns a harmless bug into an incident.
- **Leaving out the Shortcuts Register:** Passing a working demo to engineering without listing every fake and shortcut hides concurrency, auth, and retry risks.
- **Treating a scripted run as user validation:** A developer running synthetic inputs proves technical mechanics, not that real operators understand or trust the workflow.
- **Blowing the timebox:** Quietly turning a 4-hour spike into a 4-day partial build without re-authorizing scope with the sponsor.
