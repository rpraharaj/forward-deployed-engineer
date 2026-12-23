---
name: prototype-to-production
description: "Convert a working demo, hackathon build, or proof of concept into a dependency-ordered production backlog with a Keep/Harden/Rewrite/Retire rubric and pilot-vs-scale gating. Use when auditing demo shortcuts, deciding whether to harden or rewrite a PoC, or scoping pilot hardening work. Not for paper feasibility before any build (feasibility-probe), sequencing already-scoped tasks (delivery-plan), or judging a release candidate (release-readiness)."
---

# Prototype-to-production transition

**Maturity:** Stable procedure for converting prototypes into production engineering scope. Verify every disposition, shortcut, and acceptance test against the real build and target operating conditions.

## Why this exists

The most expensive mistake after a winning demo is treating "it ran on my laptop for one user" as "we are 80% done." Demo code hides missing auth, in-memory state, absent retries, hardcoded tenant IDs, and unmeasured AI failures — while an unexamined "rewrite everything from scratch" wastes validated logic and delays a bounded pilot by months. This skill audits every boundary against an **8+1 Production Plane Hardening Checklist**, applies an explicit **Rewrite vs Harden** rubric, and splits mandatory pilot prerequisites from full-scale hardening.

## When this applies / when it doesn't

Use when a working prototype, spike, or demo exists and engineering needs an honest inventory of shortcuts, a harden-vs-rewrite decision, and a dependency-ordered backlog for a bounded pilot and eventual scale.

- **No prototype built yet** → use `feasibility-probe` *(fde-core)* to assess codebase feasibility before building.
- **Work is already scoped and needs sequencing** → hand this backlog to `delivery-plan` *(fde-core)* and `estimation` *(fde-core)*.
- **Judging a built release candidate for go-live** → use `release-readiness` *(fde-core)* after hardening is implemented and verified.
- **Structuring pilot cohorts, customer SLAs, and graduation gates** → pair with `pilot-design-and-graduation`.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Feasibility Assessment`, `title`, `description`, `tags`, `status` — `draft | reviewed | stable | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use roles (`team:<role>`) and approved reviewer IDs (`human:<id>`); never include secrets, production credentials, PII, or candid remarks about colleagues.
- **Authority & fallback:** A transition plan scopes work; it **never authorizes production deployment**. If upstream artifacts (like a prototype's Shortcuts Register) are missing, reconstruct boundaries from inspection, label inferred gaps explicitly, and continue gracefully if other packs are absent.

**Skill-specific inputs:** Prototype revision/codebase, `rapid-prototype` Shortcuts & Fakes Register (when available), target operating conditions (concurrency, tenancy, data sensitivity, SLAs), and AI components if present.

## Procedure

### 1. Ingest the Shortcuts & Fakes Register and map what actually ran

Start by reading `<workspace>/engage/prototype-<name>.md` (if present) and inspecting the prototype code. Trace input → decision → side effect end-to-end and list every real vs simulated boundary, sample size tested, manual operator step, hardcoded setting, and fake dependency. If only a demo recording or verbal description exists, label every uninspected boundary `[unverified: inspection required]` and name the exact file or environment needed.

### 2. Run the 8+1 Production Plane Hardening Audit

Walk every boundary against the full checklist in `references/production-hardening-checklist.md`:
1. **AuthN / AuthZ / Tenancy** · 2. **Durable State / Concurrency / Idempotency** · 3. **Retries / Backpressure / DLQ** · 4. **Privacy / Secrets / Audit** · 5. **Scale / Cost Quotas** · 6. **Observability / SLOs** · 7. **CI/CD / IaC / Rollback** · 8. **Support / Runbooks** · **+1. AI Plane** (when models, prompts, RAG, or agents exist).

Distinguish **observed failure** (`[confirmed]`), **structural absence** (`[confirmed]` missing control in code), and **untested risk** (`[unverified]`). Never carry a staging mock silently into pilot.

### 3. Apply the Rewrite vs Harden Decision Rubric

Score each major component (never the whole system blindly) across five dimensions to decide **Keep & Harden**, **Strangle / Replace Boundary**, **Clean Rewrite**, or **Retire**:

| Signal | Favors **Keep & Harden** | Favors **Clean Rewrite / Replace** |
|---|---|---|
| **Core domain logic** | Pure, tested, cleanly isolated from I/O | Tangled with UI/glue code, undocumented side effects |
| **Security & tenancy** | Auth/tenant context can be injected cleanly at boundary | Hardcoded single-tenant assumptions woven through queries/state |
| **Concurrency & state** | Stateless or backed by transactional DB already | In-memory globals, non-idempotent mutations, race-prone scripts |
| **Testability & stack** | Supported team stack; characterization tests take < 1 day | Unsupported throwaway stack/framework; no team owner |
| **Remediation cost** | Hardening effort < 60% of clean rebuild with lower risk | Hardening effort >= 60% of rebuild or leaves permanent structural debt |

Explicitly consider **Retire** when the prototype's underlying business value or unit economics no longer hold once real hardening costs are priced.

### 4. Sequence work and separate Pilot Prerequisites from Full Scale

Create a dependency-ordered backlog where every item has: (a) **disposition & plane**, (b) **owner or ownership gap**, (c) **observable acceptance test** (e.g., *"two concurrent requests for the same slot yield 1 booking + 1 conflict, zero duplicates after worker kill/restart"*), (d) **rollback/recovery path**, and (e) **gate tier**:
- **`Pilot-Required`:** Non-negotiable for a bounded cohort (AuthN/AuthZ, tenant isolation, durable idempotent state, secrets/PII hygiene, kill-switch/fallback, AI abstention & spend cap, named support owner).
- **`Scale-Required`:** Deferrable until post-pilot expansion (multi-region HA, automated backfill tooling, full horizontal autoscaling, advanced self-serve admin UI).

Place existential unknowns and irreversible integrations **first** in the dependency order so kill-signals surface cheaply.

### 5. Hand off cleanly to delivery planning and pilot chartering

Record the go/hold/retire transition recommendation and route downstream:
- Hand the ordered backlog to `estimation` *(fde-core)* and `delivery-plan` *(fde-core)* for sizing and sequencing.
- Hand bounded-pilot criteria, fallback posture, and stop signals to `pilot-design-and-graduation`.
- Reserve final go-live judgment for `release-readiness` *(fde-core)* once acceptance evidence exists.

**Stop** when every material shortcut and 8+1 plane gap has a disposition, gate tier (`Pilot` vs `Scale`), named owner (or explicit ownership gap), and verifiable acceptance test — or an evidenced recommendation to retire the prototype.

## Output template

Write `<workspace>/engage/transition-<name>.md` (example populated with synthetic data):

```markdown
---
type: Feasibility Assessment
title: Prototype-to-production transition — Dispatch cutoff service
description: 8+1 plane hardening audit, Rewrite-vs-Harden rubric, and pilot-vs-scale backlog converting the dispatch cutoff prototype.
tags: [engage, transition, production-hardening]
status: draft
generated:
  by: fde-skills/prototype-to-production
  at: "2026-06-13T11:00:00Z"
sources:
  - id: proto-brief
    resource: /engage/prototype-dispatch-cutoff.md
    title: Dispatch cutoff rapid prototype
  - id: spike-code
    resource: "prototypes/dispatch-cutoff/run_spike.py:1-95"
    title: Prototype source inspection
x-fde-engagement: acme-fulfillment
x-fde-source-revision: fulfillment-svc@b4d5e6f
x-fde-confidence: "Prototype shortcuts [confirmed] via code inspection; ERP sandbox error contract [unverified] pending live probe."
x-fde-owner: "team:fde-delivery"
x-fde-skill: prototype-to-production
---

# Prototype-to-production transition — Dispatch cutoff service

**Executive Verdict:** **Keep & Harden core cutoff module; Rewrite persistence/API shell; Pilot-gated on 4 items.** The deterministic 17:00 UTC cutoff logic is pure and reusable [confirmed: `prototypes/dispatch-cutoff/run_spike.py:18-44`][^spike-code], whereas single-tenant in-memory state, absent AuthN, stubbed ERP calls, and unguarded AI prompts block even a bounded pilot. Recommend executing 4 `Pilot-Required` items (~2–3 wks) before handing to `pilot-design-and-graduation`.

## Shortcuts & Rewrite-vs-Harden disposition

| Boundary (Plane) | Prototype shortcut | Disposition | Rubric rationale | Failure if retained |
|---|---|---|---|---|
| Cutoff rule engine (2) | Pure Python function, 6 fixtures | **Keep & Harden** | Isolated, testable, supported stack [confirmed][^spike-code] | Timezone edge bugs on DST |
| State & locking (2) | In-memory dict, single thread | **Clean Rewrite** | Zero durability; race-prone [confirmed][^proto-brief] | Double-dispatch on retry/crash |
| AuthN / tenancy (1) | Hardcoded `synth-01`, no auth | **Clean Rewrite** | Missing tenant boundary across all paths [confirmed] | Cross-tenant data exposure |
| ERP webhook (3) | Local JSON stub | **Investigate → Replace** | Real 429/503 & schema `[unverified]` | Silent dropped shipments |
| AI classifier (+1) | Zero-shot prompt, no cap | **Harden** | Add JSON schema guard, abstention gate, token cap, 50-case eval | Misroutes ambiguous holds |

```mermaid
flowchart LR
  P["Prototype Shortcuts Register"] --> A["8+1 Plane Audit"]
  A --> R{"Rewrite vs Harden"}
  R -->|"Keep & Harden / Replace"| B1["Pilot-Required Backlog (4 items)"]
  R -->|"Defer post-pilot"| B2["Scale-Required Backlog (2 items)"]
  B1 --> DP["delivery-plan & estimation"]
  B1 --> PG["pilot-design-and-graduation"]
```

## Dependency-ordered hardening backlog

| # | Work item & plane | Gate | Owner | Observable acceptance test | Rollback / fallback |
|---|---|---|---|---|---|
| 1 | Live ERP sandbox contract + retry/DLQ (P3) | **Pilot** | `team:integrations` | Replay 429 + 503 + duplicate webhook → 1 ERP write, 0 drops, poison event in DLQ | Feature flag off → manual queue |
| 2 | SSO/RBAC + tenant-scoped DB lock & idempotency (P1, P2) | **Pilot** | `team:backend` | 2 concurrent cancels + worker kill mid-flight → 1 winner, 1 conflict, tenant B denied (403) | Revert migration + disable route |
| 3 | AI schema guard, abstention fallback & 50-case eval (P+1, P5) | **Pilot** | `team:fde-ai` | >=95% accuracy on eval set, 100% hard-case abstention, daily spend cap enforced | Bypass AI → deterministic hold queue |
| 4 | Structured logs, SLO alerts & operator runbook (P6, P8) | **Pilot** | `team:fde-delivery` | Simulated DLQ spike fires alert <2m; operator runs kill-switch drill cleanly | Manual cutoff override |
| 5 | Multi-region HA + load test at 5x Q4 peak (P5, P7) | **Scale** | `team:platform` | Sustained 5x peak p95 <400ms, 0 errors across AZ failover | Scale down / pin single region |

## Handoff & next decision

- **Route to:** `estimation` & `delivery-plan` for sprint sequencing; `pilot-design-and-graduation` to lock Warehouse-North cohort and exit gates.
- **Stop condition:** Do not start pilot traffic until Items 1–4 pass verification and `team:ops-director` signs the pilot charter.

## Gaps and unknowns

- ERP sandbox rate limits and idempotency-key support are `[unverified]` — resolved by Item #1 before committing pilot start date.

## Related concepts

- [Rapid Prototype — Dispatch Cutoff](/engage/prototype-dispatch-cutoff.md)
- [Delivery Plan](/05-delivery-plan.md) *(downstream)*
- [Pilot Charter — Warehouse North](/engage/pilot-warehouse-north.md) *(downstream)*
```

## Common traps

- **Blanket rewrite reflex:** Throwing away well-isolated, validated domain rules alongside throwaway UI glue wastes weeks and reintroduces already-solved edge cases.
- **Carrying a staging mock into pilot:** Leaving a stubbed integration or hardcoded tenant inside staging hides the exact failure mode the pilot exists to uncover.
- **Treating pilot and global scale as identical:** Blocking a 20-user pilot on multi-region HA stalls learning, while skipping AuthN, tenant isolation, or idempotency for a pilot risks a real incident.
- **Auditing only the happy path:** Missing Plane 2/3 failure mechanics (worker crash mid-write, duplicate webhook, upstream 429) causes silent data corruption on day one.
- **Skipping the AI plane:** Promoting an unpinned prompt without an eval set, abstention fallback, or token spend cap turns normal model variance into an outage.
- **Vague acceptance criteria:** Writing "add observability" instead of an observable test ("DLQ spike alerts within 2 minutes and kill-switch restores manual flow") leaves hardening unverifiable.
- **Treating a transition plan as release approval:** Scoping the backlog never substitutes for verification evidence and designated release authority.
