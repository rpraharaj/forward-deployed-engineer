---
name: cots-configuration
description: "Assess and govern configuration versus customization on a third-party vendor platform (SAP, Salesforce, ServiceNow, Workday, Dynamics) where vendor upgrades, transport lifecycles, governor limits, and SOX controls bind delivery. Use when deciding configure-vs-code on a COTS package, planning sandbox-to-prod promotion, or sizing upgrade risk. Not for core-vs-local boundaries in your own product (customization-boundary) or external API clients (integration-adapter)."
---

# COTS configuration

Governing third-party vendor platforms where the vendor's upgrade path is the binding constraint.

## Why this exists

Engineers arriving from custom software reliably treat enterprise packages (SAP, Salesforce, ServiceNow, Workday, Dynamics, Guidewire) as inconvenient runtimes and code around them. Three constraints make COTS fundamentally different: **the vendor's mandatory upgrade path binds every decision**, **configuration lives in platform metadata rather than git**, and **adapting the business process to standard behavior is frequently cheaper than customizing the platform**.

## When this applies

- Implementing or extending a third-party vendor SaaS or package platform
- Deciding whether a requirement should be configured, extended, coded, or solved by process change
- Governing sandbox-to-prod promotion, upgrade survival, governor limits, or SOX auditability on a vendor platform

## When it doesn't

- Deciding core-vs-customer boundaries inside **your own multi-tenant product** — use `customization-boundary` *(if `fde-product` is installed)*
- Building an external client adapter talking *to* a vendor platform from outside — use `integration-adapter`
- Custom software you own end to end

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/00-engagement.md` & `<workspace>/03-requirements.md` *(optional)* — engagement archetype and requirements under review
- Vendor platform documentation, license tier summary, and non-production sandbox access

## Procedure

### 1. Map customization tiers and vendor support/warranty boundaries

Establish the exact boundaries on *this* platform before designing anything:

| Tier | Mechanism | Upgrade & Support Risk |
|---|---|---|
| **Configuration** | Admin UI settings, fields, flows, rules | Low — vendor-preserved and fully supported |
| **Extension** | Sanctioned hooks, custom objects, BAdIs, Scoped Apps | Low–moderate — supported within API contracts |
| **Customization** | Platform-language code (Apex, ABAP, Flow Scripts) in sanctioned slots | Moderate — must revalidate every vendor release |
| **Modification** | Altering vendor core objects/code | **High — blocks upgrades and can void vendor SLA/warranty** |

Confirm explicitly with vendor documentation/account rep which modifications void standard support or trigger extended-support fees.

### 2. Evaluate process adaptation and vendor roadmap before building

Before approving any tier above Configuration, ask two questions:
1. **Can the business process adapt?** Many "mandatory" requirements faithfully reproduce constraints of the retired legacy system. Present sponsor options with a **5-year total cost (build + every upgrade revalidation)** vs process adaptation.
2. **Is it on the vendor roadmap?** Avoid building bespoke code for capabilities shipping natively in the next 1–2 releases.

### 3. Check platform governor limits and seat/API licensing multipliers

COTS code runs inside hard vendor quotas and commercial triggers:
- **Governor limits:** query/SOQL limits, heap/CPU timeouts, synchronous callout limits, custom field/object ceilings, and daily bulk/REST API call allocations.
- **Licensing multipliers:** confirm whether a custom object, integration user, portal role, or workflow trigger crosses a **seat, module, or API-call tier** that multiplies recurring annual spend. Flag commercial triggers before building.

### 4. Design sandbox-to-prod promotion, data split, and SOX controls

Define the full promotion lifecycle using the vendor's native transport (e.g., **SFDX / Metadata API**, **SAP CTS+ / Transport Requests**, **ServiceNow Update Sets**) backed by VCS metadata exports:
- **Config vs reference-data split:** metadata transports rarely move **reference data** (price books, approval matrices, tax tables, org hierarchies). Track reference data separately via deterministic seed packs/data loaders.
- **Sandbox-refresh wipes:** vendor refreshes from production overwrite lower environments—export and commit all in-flight dev/UAT metadata to VCS before any refresh window.
- **Prod hotfix back-propagation:** any emergency production config fix must be immediately retrofitted to VCS/Dev/UAT, or the next release transport silently overwrites it.
- **SOX RBAC / Segregation of Duties (SoD) & field-history audit:** enforce SoD so config authors cannot self-approve or directly promote to production; enable **field-history / setup-audit-trail** retention on financial and access-control objects. Align with `change-control-navigation` *(if `fde-core` is installed)*.

### 5. Rehearse against vendor preview releases and record ADRs

Test every Extension and Customization on the vendor's preview/early-access release before production cutover. Record why non-obvious configurations, workflows, and validation rules exist as ADRs—vendor UIs show current state with zero rationale. Feed deceptive-cost items into `feasibility-probe` *(if `fde-core` is installed)*.

**Stop** when requirements are classified against platform tiers (with upgrade, governor-limit, and license impact), promotion/data-split/SoD controls are defined, and `<workspace>/05d-cots-assessment.md` is written. Do not execute live production configuration changes without explicit authorization and change-control approval.

## Output

Write `<workspace>/05d-cots-assessment.md` (`type: Decision Record`), with major individual choices as ADRs:

````markdown
---
type: Decision Record
title: COTS Assessment — Salesforce Revenue Cloud
description: Customization tier decisions, sandbox-to-prod promotion controls, governor/license limits, and upgrade-risk register.
tags: [cots, vendor-platform, governance, sox]
status: draft
generated:
  by: fde-skills/cots-configuration
  at: "2026-04-12T16:15:00Z"
sources:
  - id: reqs
    resource: "/03-requirements.md"
    title: "Engagement requirements specification"
  - id: sandbox
    resource: "cots://sfdc-uat/setup-audit-2026-04-10"
    title: "UAT org limits and metadata export"
x-fde-engagement: quote-to-cash-modernization
x-fde-source-revision: sfdc-config@3d7a109
x-fde-confidence: "Governor limits and SFDX export [confirmed] in UAT; vendor Q4 native invoice layout [inferred] from roadmap deck."
x-fde-owner: "team:enterprise-apps"
x-fde-skill: cots-configuration
---

# COTS Assessment — Salesforce Revenue Cloud

**Executive verdict:** Three of four requirements fit within upgrade-safe Configuration or Extension tiers; R3 (bespoke invoice layout) would require a warranty-voiding Modification and is deferred to the vendor's Q4 native release `[inferred]`. Enforcing SFDX VCS exports, a separate reference-data seed pipeline, and SOX SoD gates eliminates undocumented prod drift `[confirmed]`[^sandbox].

```mermaid
flowchart LR
  Dev["Dev Sandbox"] -- "SFDX Metadata -> Git PR" --> VCS["Git Repo + CI Validate"]
  VCS -- "Approved Transport" --> UAT["UAT + Preview Release"]
  UAT -- "SoD Promoter Gate" --> Prod["Production Org"]
  Prod -. "Emergency Hotfix Back-Prop (<=24h)" .-> VCS
  RefData["Reference Data Seed Pack (Price Books / Matrices)"] --> UAT & Prod
```

## Requirements, tiers, governor & license impact
| Req | Tier Needed | Governor / License Impact | Upgrade & Warranty Risk | Recommendation |
|---|---|---|---|---|
| R1 Parallel approval | Configuration | Within standard Flow limits `[confirmed]`[^sandbox] | None | Build via standard Flow |
| R2 Tiered pricing calc | Customization (Apex) | Uses 4/100 SOQL per quote; bulkified `[confirmed]`[^sandbox] | Revalidate 3×/yr preview | Build; log in upgrade-risk register |
| R3 Bespoke invoice core edit | **Modification** | Triggers Enterprise Plus tier (+$48k/yr) `[inferred]` | **Voids managed-package SLA** | **Don't build** — adopt Q4 native release |
| R4 5-step legacy chain | Modification | None | Blocks upgrades | **Adapt process** to native 2-step parallel approval |

## Promotion, data split & SOX governance
- **Metadata transport:** SFDX source format exported weekly to `config/` in git `[confirmed]`[^sandbox]; rollback via prior release tag (~20 min, rehearsed 2026-04-08 `[confirmed]`).
- **Config vs reference data:** Price books and approval matrices excluded from metadata deploys; promoted via versioned CSV data-loader pack `[confirmed]`[^sandbox].
- **Sandbox-refresh & hotfix rule:** Mandatory git snapshot before quarterly sandbox refresh; any prod hotfix back-propagated to `main` within 24h.
- **SOX RBAC / SoD & audit:** `team:cots-dev` authors PRs, `team:finance-owner` approves, `team:release-ops` promotes (zero standing prod write for devs); 10-year field-history tracking enabled on `Quote` and `ApprovalRule` `[confirmed]`[^sandbox].

## Upgrade-risk register
| # | Asset | Tier | Preview Revalidation Required | Owner |
|---|---|---|---|---|
| 1 | `TieredPricingCalc.cls` | Customization | Yes — test on vendor preview release | `team:enterprise-apps` |

## Gaps and unknowns
- Exact daily REST API call ceiling under peak quarter-end batch load is `[unverified]` — owner: `team:enterprise-apps`.

## Related concepts
- [Requirements specification](/03-requirements.md)
- [Change control navigation](/08b-change-control.md)
- [Feasibility assessment](/04-feasibility.md)
````

## Common traps

- **Confusing COTS configuration with your own product's extensibility.** Use `customization-boundary` for your own multi-tenant software; use this skill for third-party vendor packages.
- **Ignoring reference data during promotion.** Metadata transports leave price books and approval tables behind, causing "deployed" releases to fail silently.
- **Losing work to sandbox refreshes or overwriting prod hotfixes.** Always snapshot to VCS before refreshes and back-propagate emergency prod edits immediately.
- **Building past governor limits or license multipliers.** One extra custom object or unbulkified trigger can fail at peak volume or trigger a six-figure renewal uplift.
- **Allowing direct unreviewed prod edits.** Breaks SOX SoD compliance and creates an unreproducible estate.
