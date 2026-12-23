---
name: decommission-plan
description: "Retire a legacy system or database safely through multi-method consumer discovery, full business-cycle coverage, KMS-backed archival, vendor cancellation windows, dangling-DNS cleanup, IaC/DR resurrection guards, and staged darkening. Use when shutting down a retired platform, turning off an idle system, or cutting audit scope. Not for live switchovers (cutover-plan), deleting code in a live repo (safe-change), or EOL upgrades (dependency-upgrade)."
---

# Decommission plan

Proving nothing still depends on a system, preserving legal obligations, and shutting it down so it stays down.

## Why this exists

Turning a server off takes sixty seconds. Proving you will not break an annual regulatory extract, violate a 7-year retention law, trigger a subdomain takeover, miss a 90-day SaaS auto-renewal deadline, destroy the KMS key needed to read an encrypted archive, or watch Terraform silently resurrect the host next week is the actual work. Systems linger idle for years because nobody gathered multi-signal evidence across a full business cycle and staged darkening while reversal was still instant.

## When this applies / when it doesn't

- **Applies:** Retiring a legacy application, database, or vendor platform; shutting down an old system after `cutover-plan`; evaluating "can we turn this off?"; reducing license, patching, or compliance audit scope.
- **Doesn't apply:** Moving live traffic to a replacement (`cutover-plan` first); removing dead code inside an actively running repository (`safe-change` + `git-archaeology` if `fde-core` is installed); upgrading a runtime/library in place (`dependency-upgrade`).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Runbook`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes — **human recollection is `[inferred]`, never `[confirmed]`, unless backed by a written policy or command output**. Keep personal emails and credentials out of artifacts (use `team:<role>` and `human:<approved-reviewer-id>`). Prepare drafts by default; never revoke DNS, stop production hosts, or delete data without explicit written authorization at each stage gate.
- **Inputs:** `<workspace>/02-system-map.md`, `<workspace>/02b-ownership.md` *(if `fde-core` is installed)*, `<workspace>/runbooks/cutover-*.md` *(if post-migration)*, and access to logs, network flows, DB sessions, IAM/service accounts, IaC repos, and vendor contract dates.

## Procedure

### 1. Discover consumers across independent evidence layers

No single telemetry source sees every caller. Combine **all** applicable layers:
1. **Traffic & LB/API gateway logs** (blind beyond retention window).
2. **Network flow logs / VPC connections** (catches non-HTTP / direct TCP callers).
3. **Database sessions & replication slots** (catches BI tools, scripts, CDC readers).
4. **Org-wide code & config search** (hostnames, queue names, bucket names, DB strings — catches dormant repos).
5. **Issued IAM roles, service accounts, and API keys** (an active credential is a latent caller).
6. **Broad announcement with a hard date** (consistently surfaces quarterly/annual finance or regulatory extracts no technical scan found).

### 2. Account for full business-cycle blind spots

A week of zero traffic proves nothing about monthly close, quarterly board reports, or annual tax/regulatory pulls. State the **exact observed window** (e.g., 90 days), explicitly tag unobserved cycles (`Annual processes [unverified]`), and match the **Dark** wait period to cover unobserved cycles — or record an explicit risk acceptance from the business owner.

### 3. Resolve retention, legal hold vs GDPR erasure, and KMS archive keys

Data outlives the application. Before stopping or deprovisioning:
- **Written retention policy:** Cite the actual policy document (`[confirmed: policy:...]`) — never rely on verbal memory alone — and confirm whether data must be *queryable* (Parquet/SQL export) rather than a raw unreadable DB dump.
- **Legal hold vs GDPR/CCPA erasure conflicts:** Check with Legal whether active litigation holds block deletion, and document how statutory erasure requests apply to immutable cold archives (crypto-shredding or tombstoned archive index).
- **KMS / encryption key retention:** Never delete the KMS/CMK key encrypting retained archives when tearing down app infrastructure. Either retain the key with restricted decrypt-only policy for the full retention duration or re-encrypt the archive under a dedicated `archive-kms` key and **restore-test the archive before deprovisioning**.

### 4. Capture vendor notice windows, DNS hygiene, and IaC/DR resurrection guards

- **60–90 day vendor contract auto-renewal notice windows:** Pull exact SaaS, hosting, support, and third-party license renewal dates and notice deadlines immediately so decommission stops billing instead of auto-renewing for another year.
- **Dangling DNS CNAME & subdomain-takeover cleanup:** Delete DNS `CNAME`/`A`/`ALIAS` records, CDN origins, and TLS certificates **before or atomically with** releasing cloud IPs, load balancers, or object buckets so attackers cannot claim abandoned endpoints.
- **IaC, Terraform, and DR resurrection prevention:** Remove the retired stack from Terraform/CloudFormation/Helm/ArgoCD manifests, autoscaling policies, backup/DR failover runbooks, monitoring alerts, and CMDB so automated reconciliation or a DR test does not silently re-create it.

### 5. Stage darkening with instrumented waits and explicit gates

Step sequentially through **Announce → Read-Only → Dark → Stopped → Archive & Restore-Test → Deprovision (DNS/IAM/IaC/Vendor) → Delete (post-retention)** — ensuring every stage date and wait duration is mathematically consistent. Instrument rejected writes at Read-Only and attempted connections while Dark to alert loudly rather than letting retrying batch jobs fail silently. Keep a written notification & sign-off log.

**Stop** when all consumers are migrated or resolved, retention/KMS/legal-hold/vendor/DNS/IaC controls are documented, and a mathematically consistent staged darkening schedule with named gate owners is ready — or unresolved blockers are logged `[unverified]`.

## Output

Write to `<workspace>/runbooks/decommission-<system>.md`:

```markdown
---
type: Runbook
title: "Decommission Plan — Legacy Billing v1 (Synthetic Example)"
description: "Multi-signal consumer discovery, 12-month staged darkening, verified KMS-backed archive, DNS/IaC cleanup, and vendor notice dates."
tags: [decommission-plan, retirement, retention, dns-cleanup, runbook]
status: draft
generated:
  by: fde-skills/decommission-plan
  at: "2026-04-10T17:00:00Z"
sources:
  - id: retention-policy
    resource: "policy:RET-2024-FIN §3.2"
    title: "Corporate Financial Records Retention Policy (7 years)"
  - id: telemetry-audit
    resource: "ops:audit-legacy-billing-2026-03-10"
    title: "90d LB/VPC/DB/IAM consumer discovery export"
x-fde-engagement: acme-billing-modernization
x-fde-source-revision: acme/infra-terraform@d4e5f6a
x-fde-confidence: "90d telemetry & written 7y retention policy [confirmed]; annual regulatory extract & unknown host 10.24.8.14 [unverified]."
x-fde-owner: "team:platform-ops"
x-fde-skill: decommission-plan
---

# Decommission plan — Legacy Billing v1

## Executive verdict
Legacy Billing v1 (replaced by Cloud Billing on 2026-02-15) cannot enter Read-Only yet because **two blockers remain**: an unmigrated quarterly Finance extract surfaced by announcement and an unresolved TCP caller (`10.24.8.14`) `[confirmed]`[^telemetry-audit]. Once resolved, a consistent 12-month Dark period (`2026-05-01` → `2027-05-01`) covers unobserved annual jobs while preserving the 90-day vendor cancellation window and a verified, dedicated-KMS 7-year archive (`Delete: 2034-07-01`).

```mermaid
stateDiagram-v2
  [*] --> Announced: 2026-03-01 (4w)
  Announced --> ReadOnly: 2026-04-01 (4w, blockers cleared)
  ReadOnly --> Dark: 2026-05-01 (12m full annual cycle)
  Dark --> Stopped: 2027-05-01 (30d soak)
  Stopped --> Archived: 2027-06-01 (KMS re-encrypt + restore test)
  Archived --> Deprovisioned: 2027-07-01 (DNS/IaC/DR/Vendor closed)
  Deprovisioned --> Deleted: 2034-07-01 (7y retention + legal-hold check)
```

## Consumer discovery & blockers
| Method | Coverage | Findings | Status |
|---|---|---|---|
| LB / API logs + DB sessions | 90 days | 3 services migrated; 2 BI roles active | `[confirmed]`[^telemetry-audit] |
| VPC flow logs | 30 days | Unknown caller `10.24.8.14` (port 5432) | **Blocker — unresolved** (`team:netops`) |
| Org code/config + IAM keys | Full | 4 dormant refs; 6 service accounts (4 idle 12m+) | `[confirmed]`[^telemetry-audit] |
| Broadcast announcement (40 roles) | Sent 2026-03-01 | **Quarterly Finance extract (unmigrated)** | **Blocker — migrating** (`team:finance-ops`) |

**Cycle caveat:** Only 90 days observed; annual processes are `[unverified]` and covered by the 12-month Dark stage (`2026-05-01` → `2027-05-01`).

## Retention, legal hold, KMS, vendor & cleanup controls
- **Retention:** 7 years, queryable Parquet export in `s3://acme-fin-archive/billing-v1/` `[confirmed]`[^retention-policy] (confirming verbal guidance `[inferred: per Compliance Lead (team:compliance), 2026-03-12]`).
- **KMS & restore test:** Re-encrypt under dedicated `alias/fin-archive-7y` (app KMS key NOT relied upon); restore-test query executed before Stage 6.
- **Legal hold vs GDPR:** Confirm zero active litigation holds with `team:legal` before Stage 7; GDPR erasure requests recorded in companion tombstone ledger (`archive_erasure_log`).
- **Vendor contract notice:** Hosting/DB license renews `2027-08-31` with **90-day written notice deadline (`2027-06-01`)** — owner: `team:procurement`.
- **Dangling DNS & IaC/DR guards:** Delete `legacy-billing.example.com` CNAME & TLS cert *before* releasing ALB/EIP; remove module from `infra-terraform/prod/` and DR failover runbook so automation cannot resurrect it.

## Staged darkening schedule (mathematically reconciled)
| # | Stage | Target Date | Wait / Soak | Reversal | Gate & Instrumentation |
|---|---|---|---|---|---|
| 1 | Announce | 2026-03-01 | 4w | — | Broadcast sent & logged |
| 2 | Read-only | 2026-04-01 | 4w | Instant | All known consumers + `10.24.8.14` resolved; rejected writes alert `#plat-ops` |
| 3 | Dark | 2026-05-01 | **12m** | Instant | 0 rejected writes in Stage 2; any connection attempt pages `team:platform-ops` |
| 4 | Stopped | 2027-05-01 | 30d | ~1h | Full 12m annual cycle elapsed with 0 legitimate hits |
| 5 | Archive + verify | 2027-06-01 | 30d | ~1d | Parquet exported, dedicated KMS key verified, restore-query passed; **vendor cancel notice sent** |
| 6 | Deprovision | 2027-07-01 | 7y retention | Archive only | DNS CNAME deleted first; IAM revoked; Terraform/DR modules removed |
| 7 | Delete | 2034-07-01 | — | **Never** | 7 years post-deprovision elapsed + `team:legal` zero-litigation-hold sign-off |

## Gaps and unknowns
- Owner of TCP caller `10.24.8.14` is `[unverified]` — owner: `team:netops` (blocks Stage 2).
- Confirmation of active litigation holds on 2021–2024 invoices is `[unverified]` — owner: `team:legal`.

## Related concepts
- Preceding cutover: [/runbooks/cutover-billing.md](/runbooks/cutover-billing.md) (`cutover-plan`)
- Ownership map: [/02b-ownership.md](/02b-ownership.md) *(if `fde-core` installed)*

[^retention-policy]: `policy:RET-2024-FIN §3.2`
[^telemetry-audit]: `ops:audit-legacy-billing-2026-03-10`
```

## Common traps

- **Contradictory dates in the darkening table.** Ensure every wait duration adds up accurately from `Announce` through `Delete` (`Stopped` cannot occur 1 month after a `12m` Dark stage).
- **Marking verbal compliance advice `[confirmed]`.** Cite the written retention policy document; verbal recollection is `[inferred]`.
- **Releasing cloud endpoints before deleting DNS CNAMEs.** Leaves dangling subdomains vulnerable to takeover.
- **Deleting the application KMS key needed to decrypt archives.** Turns a compliant 7-year backup into unreadable ciphertext.
- **Forgetting Terraform/ArgoCD and DR runbooks.** Automation or an annual DR drill silently resurrects the retired system.
- **Missing 60–90 day SaaS/vendor auto-renewal notice deadlines.** Locks the customer into another full year of licensing fees.
- **Deleting without checking legal-hold vs GDPR erasure conflicts.** Violating a litigation hold carries severe legal penalties.
