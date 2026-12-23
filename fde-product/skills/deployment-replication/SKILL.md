---
name: deployment-replication
description: "Adapt a proven deployment for a new site, region, or tenant using a 10-Dimension Site Delta Audit, Tenant-A Leakage Check, and N-th Site Productization Trigger. Use when repeating a rollout in another country, office, or customer with fresh portability tests. Not for in-place legacy replacement (cutover-plan), building shared code (reusable-pattern-extraction), or deciding config vs fork (customization-boundary)."
---

# Deployment replication

**Maturity:** Stable procedure for adapting proven deployments across sites, regions, or tenants. Verify every local constraint, leakage check, and target approval before provisioning.

## Why this exists

"It already works in France, just clone it for Canada" is one of the fastest ways to trigger a cross-region incident. Cloned deployments silently carry Tenant-A URLs, hardcoded timezones, US-only tax/date assumptions, wrong data-residency endpoints, mismatched ERP dialects, unstaffed local shift hours, and degraded AI accuracy on local jargon — and by Site #3, copy-pasted repo forks become unmaintainable. This skill audits all **10 Site Delta Dimensions**, runs a mandatory **Tenant-A Leakage Check**, validates target-specific portability tests, and triggers productization automatically at Site #3+.

## When this applies / when it doesn't

Use when a working reference deployment exists and must be rolled out to an additional site, country, business unit, or customer tenant with fresh local acceptance evidence.

- **Replacing an old system in place at the same site** → use `cutover-plan` *(fde-migration)*.
- **Packaging shared code/templates for multiple future consumers** → use `reusable-pattern-extraction` (triggered when replicating to Site #3+).
- **Deciding whether a variation belongs in config, hook, adapter, or core** → use `customization-boundary`.
- **Auditing a customer VPC/IAM/network environment from scratch with no reference build** → use `customer-environment-audit` *(fde-platform)*.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Runbook`, `title`, `description`, `tags`, `status` — `draft | reviewed | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Keep Site-A / Tenant-A private data, logs, and credentials strictly isolated from Site-B artifacts. Use roles (`team:<role>`) and approved IDs (`human:<id>`); never store secrets, PII, or colleague remarks.
- **Authority & fallback:** A reference deployment's approval **never transfers implicitly** to a new site or tenant. Do not provision infra or deploy under planning authority; only the target site's authorized owner can accept local risk. If other packs are absent, note missing context in `x-fde-confidence` and continue.

**Skill-specific inputs:** Frozen reference deployment version/config categories, target site constraints, local operators/support hours, and target acceptance authority.

## Procedure

### 1. Freeze the reference baseline and run the Tenant-A Leakage Check

Pin the exact reference release revision, dependencies, operating envelope, and known exceptions. Before copying *any* config, IaC, prompt, or fixture toward Target-B, execute a mandatory **Tenant-A / Site-A Leakage Check**:
- Run targeted grep/diff across deployment manifests, Helm/Terraform vars, prompts, fixtures, and scripts for hardcoded **Tenant-A IDs, hostnames/URLs, S3 buckets/project IDs, email domains, IdP issuer URLs, currency/timezone literals, and customer-specific prompt instructions**.
- Record the exact scan command and result (`[confirmed]` zero leakage, or itemized findings that must be parameterized before provisioning).

### 2. Run the 10-Dimension Site Delta Audit

Compare Reference (Site-A) vs Target (Site-B) across every dimension — never assume parity without evidence:
1. **Data-residency / GDPR & regulatory rules:** Storage region, cross-border transfer limits, LLM zero-retention/regional endpoints, retention/deletion laws.
2. **IdP / SSO / network egress:** Identity provider claims/groups, VPC peering, proxy/firewall allowlists, mTLS/certificates.
3. **Upstream / downstream dialects:** ERP/CRM/warehouse API versions, custom fields, character encodings, status code mappings.
4. **Volume / peak shape / timezone / locale / currency:** Daily peak burst (not just mean), DST rules, decimal/date formats, tax/currency rounding.
5. **Human workflow / operating hours:** Local shift coverage, overnight queue hold paths, local escalation/approval authority.
6. **Infra / runtime / secrets parity:** Cloud region service availability, secret manager paths, KMS keys, quota limits.
7. **Config parameterization:** Every site-specific knob externalized via typed config rather than edited inline.
8. **Data bootstrap / backfill:** Reference tables, master-data mappings, historical cutover window, synthetic test fixtures.
9. **AI corpus / retrieval / eval re-baseline** *(when AI is in scope)*: Local language/jargon, local policy docs, fresh eval set (never rely on Site-A's English/regional eval score).
10. **Local support / monitoring / rollback:** Local alert routing, runbook language, kill-switch owner, and rollback verification.

### 3. Execute target-specific portability tests and design the local pilot

Test Target-B with clean parameterized configuration and synthetic cases covering: (a) baseline parity cases, (b) **at least one target-only edge case** (e.g., overnight close, local tax/locale, regional dialect), (c) a simulated dependency mismatch, and (d) local fallback/recovery. Define a bounded local pilot (link `pilot-design-and-graduation` when installed) with isolated blast radius, local halt triggers, and verified support hours.

### 4. Enforce the N-th Site Productization Trigger

Track cumulative site count explicitly:
- **Site #2:** Parameterize cleanly and document every delta; avoid premature abstraction unless clearly structural.
- **Site #3+ (Productization Trigger):** Stop copying deployment glue. Automatically trigger **`reusable-pattern-extraction`** to package parameterized IaC/adapter templates and/or **`field-to-product`** to fold recurring site config into the shared core product.

### 5. Request target-site go/adapt/hold authorization

Present reused elements, required adaptations, leakage-check proof, and unresolved prerequisites individually to the **target decision owner**. Record `Reuse`, `Adapt`, or `Hold` with remaining approvals and review date.

**Stop** with a completed 10-Dimension Delta Audit, clean Tenant-A Leakage Check (or remediation list), portability test plan, and explicit target-owner decision request. Never provision or deploy without explicit authorization.

## Output template

Write `<workspace>/product/replication-<target>.md` (example populated with synthetic data):

```markdown
---
type: Runbook
title: Deployment replication — France reference to Canada (Site #3)
description: 10-Dimension Site Delta Audit, Tenant-A Leakage Check, portability tests, and Site-#3 productization trigger for Canada rollout.
tags: [product, replication, site-rollout, canada]
status: draft
generated:
  by: fde-skills/deployment-replication
  at: "2026-06-16T10:00:00Z"
sources:
  - id: fr-ref
    resource: "deploy-config@e9f0a1b:sites/fr-paris/"
    title: Frozen France reference config
  - id: leak-scan
    resource: "rg -n 'fr-paris|eu-west-3|EUR|@fr-ops' sites/ca-montreal/"
    title: Tenant-A leakage check scan
x-fde-engagement: global-fulfillment-ca
x-fde-source-revision: deploy-config@e9f0a1b
x-fde-confidence: "France baseline and leakage scan [confirmed]; Canada ERP sandbox schema and French-Canadian AI eval [unverified]."
x-fde-owner: "team:fde-delivery"
x-fde-skill: deployment-replication
---

# Deployment replication — France reference to Canada (Site #3)

**Executive Verdict:** **Adapt before provisioning (Hold pending 3 target checks).** Core workflow from `fr-paris@e9f0a1b` is reusable, but Canada introduces `ca-central-1` residency, bilingual `fr-CA`/`en-CA` AI eval re-baselining, overnight non-24/7 hold queueing, and 2 hardcoded France values caught by the leakage scan [confirmed][^leak-scan]. Because Canada is **Site #3**, this triggers `reusable-pattern-extraction` to replace per-site config copies with a parameterized module.

## Tenant-A leakage check

- **Scan command:** `rg -n 'fr-paris|eu-west-3|EUR|CET|@fr-ops' sites/ca-montreal/ prompts/` `[confirmed]`[^leak-scan]
- **Findings (must fix before deploy):** (1) `prompts/triage.txt:14` hardcodes `"quote prices in EUR"`, (2) `sites/ca-montreal/values.yaml:31` still points to `https://erp-fr.internal/v2`. Zero customer PII or credentials found.

## 10-Dimension Site Delta Audit (Site-A: `fr-paris` → Site-B: `ca-montreal`)

| # | Dimension | Reference (`fr-paris`) | Target (`ca-montreal`) | Adaptation & portability test | Local owner |
|---|---|---|---|---|---|
| 1 | Data residency / GDPR | EU (`eu-west-3`), GDPR | Canada (`ca-central-1`), Law 25 `[inferred]` | Deploy regional bucket + CA model endpoint; verify egress block | `team:ca-sec` |
| 2 | IdP / SSO / egress | Okta EU group `ops-fr` | Entra ID group `ops-ca` `[unverified]` | Map OIDC claims; test 403 for non-member | `team:ca-it` |
| 3 | Upstream/downstream dialects | ERP v2.4 (EU VAT) | ERP v2.2 (GST/QST) `[unverified]` | Contract test against CA sandbox + tax fields | `team:integrations` |
| 4 | Volume / TZ / locale / currency | 24/7 steady; `CET`, `EUR` | Peak 16:00 `America/Toronto`; `CAD` | Replay DST boundary + CAD rounding test | `team:fde-delivery` |
| 5 | Human workflow / hours | 24/7 exception desk | Closes 20:00–07:00 local `[confirmed]` | Replay 21:30 order → overnight hold queue + 07:00 drain | `team:ca-ops` |
| 6 | Infra / secrets parity | Vault `kv/fr/*` | Vault `kv/ca/*` `[unverified]` | Provision isolated KMS + secret paths | `team:platform` |
| 7 | Config parameterization | Per-site YAML copy | Parameterized module (**Site #3**) | Extract shared Helm chart (no site literals) | `team:fde-delivery` |
| 8 | Data bootstrap / backfill | 12k SKUs loaded | 9k CA SKUs + bilingual labels `[unverified]` | Dry-run synthetic SKU load + row-count check | `team:ca-data` |
| 9 | AI corpus / eval re-baseline | `fr-FR` policy docs (96% eval) | `fr-CA` + `en-CA` policies `[unverified]` | Build 50-case bilingual eval; require >=95% pass | `team:fde-ai` |
| 10 | Local support / rollback | `team:fr-ops` 24/7 | `team:ca-ops` business hrs + kill-switch | Run local rollback + manual hold drill pre-pilot | `team:ca-ops` |

```mermaid
flowchart LR
  Ref["Frozen Site-A (fr-paris)"] --> Leak["Tenant-A Leakage Scan"]
  Leak --> Delta["10-Dimension Delta Audit"]
  Delta --> Port["Target Portability Tests & Local Pilot"]
  Delta -->|"Site #3+ Trigger"| Prod["reusable-pattern-extraction / field-to-product"]
```

## N-th site productization trigger & decision

- **Site count:** **#3** (`uk-london` #1, `fr-paris` #2, `ca-montreal` #3) → triggers `reusable-pattern-extraction` for parameterized deployment templates and `field-to-product` for native multi-currency prompt configuration.
- **Target decision:** **Hold provisioning** until Leakage findings (2), Dimensions #2/#3/#9 are verified and `team:ca-ops-director` signs off.

## Gaps and unknowns

- CA ERP v2.2 GST/QST webhook payload schema and Entra ID group claim names are `[unverified]` — owned by `team:ca-it` and `team:integrations`.

## Related concepts

- [Reusable Pattern Extraction](/product/pattern-site-deploy-module.md) *(triggered by Site #3)*
- [Pilot Charter — Montreal](/engage/pilot-ca-montreal.md) *(downstream local pilot)*
```

## Common traps

- **Skipping the Tenant-A Leakage Check:** Copying a working config directory without grepping for tenant IDs, URLs, currencies, and prompt strings leaks Site-A assumptions directly into Site-B.
- **Assuming Site-A sign-off transfers:** Regulatory, security, and operational risk acceptance belongs strictly to Target-B's authorized owner.
- **Reusing AI eval scores across regions:** A prompt or RAG pipeline scoring 96% in France can fail quietly on Quebec terminology, bilingual tickets, or local tax policies.
- **Matching average volume while missing peak shape:** Two sites with identical daily totals can have completely different shift-end burst profiles and overnight hold queues.
- **Ignoring operating-hours asymmetry:** Cloning an assumption of 24/7 human exception review into a business-hours office breaks overnight SLA queues on day one.
- **Copy-pasting past Site #3:** Failing to trigger `reusable-pattern-extraction` or `field-to-product` at Site #3 multiplies upgrade and patch costs linearly with every new deployment.
- **Provisioning under planning authority:** Creating cloud resources or deploying to target environments before Target-B owners approve unresolved delta items violates change control.
