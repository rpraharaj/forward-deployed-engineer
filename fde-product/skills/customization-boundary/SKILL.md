---
name: customization-boundary
description: "Decide where a customer-specific behavior belongs using a 6-Layer Customization Ladder, multi-tenant isolation checks, and a 2am on-call/upgrade ownership contract. Use when a tenant requests custom logic, a special rule, or a fork in a shared product. Not for third-party vendor COTS evaluation (cots-configuration), pitching recurring product gaps (field-to-product), building reusable code packages (reusable-pattern-extraction), or general architecture (solution-design)."
---

# Customization boundary

**Maturity:** Stable procedure for governing customer-specific variations in a multi-tenant or shared product. Verify product invariants, extension contracts, and ownership authority in the target engagement.

## Why this exists

Every shared product faces relentless pressure to bend for one vocal customer. Saying "yes" hastily puts tenant-specific `if (tenant == "acme")` branches into core code, breaks multi-tenant isolation, causes noisy-neighbor outages, and leaves nobody owning regressions at 2am after a core release. Conversely, saying "no" reflexively blocks real deals when a safe config flag, declarative rule, or external adapter would solve the need cleanly. This skill forces every requested behavior down a strict **6-Layer Customization Ladder**, validates tenant isolation, and locks 2am support and upgrade ownership before a single line is written.

## When this applies / when it doesn't

Use when a customer/tenant requests divergent behavior in a shared product you build or deploy and you must choose the lowest-risk placement (config, policy, hook, external adapter, core capability, or sunset-bound fork).

- **Evaluating a third-party COTS vendor platform's config tiers** → use `cots-configuration` *(fde-platform)*.
- **Pitching a recurring multi-customer gap to the shared product roadmap** → use `field-to-product`.
- **Extracting working shared code/templates across deployments** → use `reusable-pattern-extraction`.
- **Designing a greenfield or general system architecture** → use `solution-design` *(fde-core)*.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Decision Record`, `title`, `description`, `tags`, `status` — `draft | reviewed | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use roles (`team:<role>`) and approved reviewer IDs (`human:<id>`); never include secrets, credentials, customer PII, or candid remarks about colleagues.
- **Authority & fallback:** A boundary recommendation is a draft until approved by the named product/architecture owner; escalating any request that weakens a core invariant is mandatory. If other packs are absent, record missing context in `x-fde-confidence` and continue.

**Skill-specific inputs:** Decomposed customer request, core product invariants (security, compliance, billing, SLA), supported config/extension contracts, release cadence, and maintenance authority.

## Procedure

### 1. Decompose the request and lock non-negotiable invariants

Split a bundled customer ask into atomic behaviors — a single request often hides one config setting, one supported hook, and one unacceptable invariant breach. For each atomic behavior state:
- Who needs it (`1 tenant` vs independently verified `N tenants`).
- Which **core invariants** must remain true for *every* tenant (auth/tenancy boundary, audit logging, financial/legal compliance, data integrity). Immediately flag any request that weakens an invariant for Product/Security escalation.

### 2. Place each behavior on the 6-Layer Customization Ladder (prefer lowest viable layer)

Walk top-to-bottom and stop at the **first** layer that satisfies the requirement cleanly without breaking invariants:

| Layer | Mechanism | Best for | Upgrade coupling | Required authority |
|---|---|---|---|---|
| **L1. Config / feature flag** | Typed tenant config or flag | Thresholds, locales, toggleable built-ins | Near-zero | Engagement / Ops |
| **L2. Declarative policy / rules** | Sandboxed DSL, JSON/YAML policy, workflow rules | Tax rules, routing tables, approval matrices | Low (schema-versioned) | Product + FDE |
| **L3. Versioned hook / SPI** | Supported webhook, plugin interface, or SDK contract | Custom scoring, enrichment, external callouts | Medium (API semver) | Product Eng |
| **L4. External customer adapter** | Separate service/worker calling public APIs/events | Bespoke ERP sync, legacy formats, heavy glue | Low on core; owned externally | FDE + Customer |
| **L5. Core product capability** | First-class shared feature (route via `field-to-product`) | Genuinely shared multi-tenant need | Owned by Core | Product Mgmt |
| **L6. Dedicated fork** | Isolated branch/build *(last resort only)* | Existential contractual exception | Severe (divergent merges) | VP Eng + funded sunset |

Never place a single-tenant quirk in **L5** or approve **L6** without funded maintenance, explicit blast-radius isolation, and a dated **sunset trigger**.

### 3. Enforce multi-tenant isolation and noisy-neighbor checks

For any layer above L1 (especially L2/L3/L4/L6), require four concrete isolation controls before approval:
- **Fail-closed defaults:** Invalid config, missing policy, or extension crash must default to the safe core behavior (or explicit rejection) — never silently bypass AuthZ, compliance, or billing checks.
- **Per-tenant timeouts & resource budgets:** Enforce strict execution timeouts, memory/CPU/concurrency caps, and outbound rate limits so Tenant A's slow hook or malformed rule cannot starve Tenant B.
- **Strict schema & payload validation:** Validate all extension inputs/outputs against a versioned schema; reject unknown fields or oversized payloads at the boundary.
- **Observable isolation tests:** Require automated tests covering (a) requesting tenant active, (b) default tenant completely unaffected, (c) extension timeout/500 failure path, and (d) core upgrade compatibility.

### 4. Lock the 2am On-Call, Upgrade Ownership, and Exit Contract

A feature flag or hook without an owner is an unowned incident waiting to happen. Define explicitly:
- **2am pager owner:** Which team responds when the custom rule/hook/adapter breaks in production.
- **Upgrade regression owner:** Who tests and repairs the customization when core ships a breaking or minor release (and notice window).
- **Config mutation authority:** Who is allowed to edit the custom config/policy and where changes are audited.
- **Exit / sunset plan:** Exact trigger to disable, migrate to core (L5), or remove the customization cleanly.

### 5. Record recommendation and route downstream work

Separate `proposed` from `approved`. Route L5 candidates to `field-to-product`, repeatable L4 adapters to `reusable-pattern-extraction`, and approved implementation to `safe-change` / `solution-design` *(fde-core)*.

**Stop** when every atomic behavior has a ladder layer, isolation checks, 2am/upgrade owner, observable verification tests, and an exit plan — or a documented escalation blocker.

## Output template

Write `<workspace>/product/boundary-<name>.md` (example populated with synthetic data):

```markdown
---
type: Decision Record
title: Customization boundary — Regional tax override & custom email escalation
description: 6-Layer Customization Ladder placement, multi-tenant isolation checks, and 2am/upgrade ownership for Tenant-Apex billing variations.
tags: [product, customization-boundary, multi-tenant]
status: draft
generated:
  by: fde-skills/customization-boundary
  at: "2026-06-15T11:30:00Z"
sources:
  - id: ext-docs
    resource: "product-core@d7e8f9a:docs/extensions/tax-spi-v2.md"
    title: Supported Tax SPI v2 contract
  - id: locale-cfg
    resource: "product-core@d7e8f9a:src/notifications/locale.py:14-52"
    title: Built-in email locale config
x-fde-engagement: apex-billing
x-fde-source-revision: product-core@d7e8f9a
x-fde-confidence: "Locale config and Tax SPI v2 timeout contract [confirmed]; Apex tax rule complexity [inferred] from sample spec."
x-fde-owner: "team:fde-delivery"
x-fde-skill: customization-boundary
---

# Customization boundary — Regional tax override & custom email escalation

**Executive Verdict:** **Zero core fork required.** Split Tenant-Apex's bundled request into 3 behaviors: localized email text fits **L1 Config** [confirmed: `src/notifications/locale.py:14-52`][^locale-cfg], custom regional tax calculation fits **L3 Versioned Hook (Tax SPI v2)** with fail-closed timeout containment [confirmed][^ext-docs], and the request to suppress mandatory statutory audit recipients is **Rejected (core invariant breach — escalated to `team:pm-billing`)**.

```mermaid
flowchart TD
  Req["Customer Request (Decomposed)"] --> L1["L1: Config / Flag (Localized Text)"]
  Req --> L3["L3: Versioned Hook / SPI (Tax Rule)"]
  Req --> Inv{"Breaks Core Invariant?"}
  Inv -->|"Yes (Audit Suppression)"| Esc["Reject / Escalate to Product & Legal"]
```

## 6-Layer Customization Ladder placement

| Atomic behavior | Demand | Recommended layer | Rejected alternatives & rationale | Approval authority |
|---|---|---|---|---|
| Translated invoice emails | 1 tenant (built-in) | **L1 — Config / Flag** | No code needed; `locale: fr-CA` exists [confirmed][^locale-cfg] | `team:fde-delivery` |
| Regional tiered tax calculation | 1 tenant (complex) | **L3 — Versioned Hook / SPI** | L2 DSL lacks tier lookup; L5 core premature; L6 fork unacceptable | `team:eng-billing` |
| Omit legal archive CC recipient | 1 tenant | **Reject / Escalate** | Violates statutory audit invariant across all tenants [confirmed] | `team:pm-billing` + Legal |

## Multi-tenant isolation and noisy-neighbor checks (Tax SPI v2)

| Control | Requirement | Observable verification test |
|---|---|---|
| **Fail-closed default** | SPI 5xx / malformed JSON blocks invoice finalization (`422`) rather than issuing $0 tax | Inject malformed SPI response → invoice rejected, audit event logged |
| **Timeout & budget** | Hard `800ms` timeout, max `10 RPS` per tenant, circuit breaker opens after 5 consecutive failures | Inject 3s delay on Tenant-Apex → Tenant-Default p95 unchanged (<120ms) |
| **Schema validation** | Strict JSON Schema `tax-spi/v2` check on response; reject negative rates or extra fields | Fuzz invalid tax rate `-0.05` → rejected at core boundary |

## 2am on-call, upgrade ownership, and exit plan

| Behavior (Layer) | 2am pager owner | Core upgrade owner | Config/deploy authority | Exit / sunset trigger |
|---|---|---|---|---|
| Email locale (L1) | `team:core-sre` | `team:eng-billing` | `team:fde-delivery` (audited) | None (standard config) |
| Tax SPI adapter (L3) | `team:apex-it` + `team:fde-delivery` | `team:fde-delivery` (30d SPI deprecation notice) | `team:fde-delivery` | Disable flag or migrate to L5 if >=3 tenants need tiered tax |

## Gaps and unknowns

- Whether Tenant-Apex's ERP tolerates synchronous `422` tax-SPI hold retries is `[unverified]` — owned by `team:apex-it`.

## Related concepts

- [Field-to-Product Proposal](/product/feedback-tiered-tax.md) *(if demand reaches >=3 tenants)*
- [Solution Design ADR](/adr/0003-tax-spi-adapter.md) *(downstream implementation)*
```

## Common traps

- **Treating a bundled ask as one decision:** Approving or rejecting a mixed request wholesale either forks core needlessly or blocks a safe L1 config win.
- **Hidden `if (tenant == X)` flags in core:** Feature-flagging customer-specific logic inside core services still couples releases, tests, and 2am on-call to core engineering.
- **Fail-open extensions:** Allowing a crashing or timed-out hook to default to "approve / $0 tax / skip check" turns an adapter outage into a security or financial breach.
- **Ignoring noisy neighbors:** Running synchronous customer webhooks or unindexed tenant rules without strict timeouts and per-tenant quotas lets one tenant degrade the entire cluster.
- **Unowned 2am maintenance:** Shipping an L3 hook or L4 adapter without naming who wakes up at 2am and who fixes breaking core upgrades guarantees bitter escalations on release day.
- **Approving a fork without a sunset trigger:** Every "temporary" L6 fork becomes permanent unless funded maintenance and a concrete retirement date/trigger are signed up front.
- **Confusing vocal demand with shared product need:** Pushing a single customer's edge rule into L5 core bloats the product for every other tenant.
