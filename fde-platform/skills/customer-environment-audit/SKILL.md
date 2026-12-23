---
name: customer-environment-audit
description: "Audit a customer's deployment and runtime infrastructure topology—VPCs, subnets, ingress/egress proxies, private endpoints, firewall allowlist lead times, air-gapped registries, compute/K8s/GPU quotas, KMS/secrets, DNS/TLS/mTLS trust chains, data residency, and IAM boundaries. Use before architecture or deployment so infra constraints do not stall delivery in week five. Not for mapping app code (repo-recon) or local dev setup (env-bootstrap)."
---

# Customer environment audit

Mapping the customer's runtime and network reality before architecture or deployment stalls in week five.

## Why this exists

Forward-deployed deliveries rarely slip because of business logic—they slip in week five when a finished service meets an air-gapped container registry, an SSL-inspecting corporate egress proxy, a 6-week firewall ticket, or zero GPU quota in the approved region. Auditing the customer's deployment topology on day one turns hidden infrastructure surprises into lead-time items on the critical path.

## When this applies

- Starting delivery, architecture, or deployment into a customer-hosted cloud, VPC, on-prem, or hybrid environment
- Before `solution-design`, `security-architecture-review` *(if `fde-core` is installed)*, or `deployment-replication` *(if `fde-product` is installed)*
- When moving from a vendor sandbox/prototype into a regulated customer runtime

## When it doesn't

- Mapping application source code and modules inside a repository — use `repo-recon` *(if `fde-core` is installed)*
- Getting a local developer workstation build and test suite running — use `env-bootstrap` *(if `fde-core` is installed)*
- Designing SSO/SCIM user auth and RBAC rules — use `auth-and-identity-integration`

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/00-engagement.md` & `<workspace>/00b-access.md` *(optional)* — target environments and access posture
- Read-only cloud/K8s/IaC access or customer platform architecture docs (never store raw secrets or sensitive unapproved IPs—use approved placeholders where restricted)

## Procedure

### 1. Audit network perimeter, proxies, private endpoints, and ticket lead times

Map every hop traffic must cross and **capture change-ticket lead times** for each:
- **VPC / VNet & subnets:** CIDR sizing (watch IP exhaustion in K8s pods/ENIs), public vs private vs isolated tiers, peering/Transit Gateway/Direct Connect or ExpressRoute to on-prem.
- **Ingress & egress:** load balancers/WAF, outbound NAT static IPs, mandatory `HTTP_PROXY`/`HTTPS_PROXY` (and whether the proxy performs **TLS/SSL inspection** requiring custom corporate CA certs!).
- **Private endpoints & firewall allowlists:** PrivateLink / Private Service Connect / VPC Endpoints for storage, DBs, and LLM/SaaS APIs; exact firewall-change lead time (e.g., 10–30 business days).

### 2. Audit air-gapped registries and artifact supply chain

Check whether build runners and runtime nodes can reach public registries (`docker.io`, `pypi.org`, `npmjs.org`, `ghcr.io`):
- Internal container/package registry (Artifactory, Nexus, ECR/ACR/Artifact Registry) and **mirror/approval lag** for new images or packages.
- Mandatory vulnerability scanning, SBOM, or image-signing admission gates (e.g., Kyverno/OPA/Binary Authorization).

### 3. Audit compute, orchestration, and GPU quotas

Verify hard runtime constraints and capacity before designing workloads:
- **Kubernetes / runtime policy:** Pod Security Standards (non-root UID, read-only rootfs, dropped capabilities), service mesh sidecars, ingress controllers, persistent volume classes.
- **Quotas & reservations:** vCPU, RAM, disk IOPS, and **GPU instance quotas** (A100/H100/L4 availability and reservation lead time in the approved region).

```bash
# Read-only runtime & egress probes (run from an approved jump host or CI runner)
env | grep -iE '^(http_proxy|https_proxy|no_proxy|ssl_cert|requests_ca_bundle)='
openssl s_client -connect registry.internal.corp:443 -showcerts </dev/null 2>/dev/null | grep -E 's:|i:'
kubectl get ns -o custom-columns=NAME:.metadata.name,PSA:.metadata.labels.'pod-security\.kubernetes\.io/enforce'
kubectl get resourcequota,limitrange -A
```

Never dump secret values (`kubectl get secret -o yaml`) or commit raw internal IPs where customer policy treats them as sensitive.

### 4. Audit KMS, secrets, DNS, TLS/mTLS, residency, and IAM boundaries

- **KMS & secrets:** customer-managed keys (CMEK/HSM), rotation cadence, secrets manager (Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager), and secret-injection mechanism.
- **DNS & TLS/mTLS trust chains:** split-horizon internal DNS, internal PKI / private root CA bundle distribution, mTLS enforcement between zones, and cert issuance/renewal automation (cert-manager/ACM vs manual ticket).
- **Data residency & IAM boundaries:** legally permitted cloud regions (e.g., `eu-central-1` only—no cross-region LLM or log failover!), account/project/subscription isolation, workload identity (IRSA / Workload Identity Federation) vs forbidden static keys, and IdP/IAM trust boundaries.

### 5. Flag critical-path blockers and feed downstream skills

Convert every multi-week constraint (firewall allowlists, GPU quota increases, registry onboarding, private CA certs, CMEK grants) into explicit lead-time rows feeding `access-and-onboarding`, `security-architecture-review`, `solution-design` *(if `fde-core` is installed)*, and `deployment-replication` *(if `fde-product` is installed)*.

**Stop** when all five topology domains are mapped with `[confirmed]`/`[inferred]`/`[unverified]` evidence, a trust-zone Mermaid diagram is drawn, lead-time blockers have owners, and `<workspace>/02c-environment-topology.md` is written. Do not modify cloud infrastructure or submit live firewall requests without explicit authorization.

## Output

Write `<workspace>/02c-environment-topology.md` (`type: Environment Guide`):

````markdown
---
type: Environment Guide
title: Customer Environment Topology — Regulated EU Production VPC
description: Runtime network, air-gapped registry, K8s/GPU quotas, KMS/TLS trust chains, data residency, and IAM boundaries.
tags: [environment, topology, networking, cloud, quotas]
status: draft
generated:
  by: fde-skills/customer-environment-audit
  at: "2026-04-12T17:30:00Z"
sources:
  - id: tf-net
    resource: "infra/network/vpc.tf:1-140"
    title: "Customer VPC and PrivateLink Terraform module"
  - id: k8s-pol
    resource: "infra/k8s/kyverno-policies.yaml"
    title: "Cluster admission and registry signing policies"
x-fde-engagement: eu-claims-platform
x-fde-source-revision: customer-infra@5f2b81a
x-fde-confidence: "VPC, PrivateLink, and Kyverno policies [confirmed] from IaC; GPU reservation ETA and firewall SLA [unverified] pending NetOps."
x-fde-owner: "team:customer-cloud-platform"
x-fde-skill: customer-environment-audit
---

# Customer Environment Topology — Regulated EU Production VPC

**Executive verdict:** Production runs in an air-gapped `eu-central-1` EKS cluster with **zero direct public internet egress** `[confirmed]`[^tf-net], mandatory corporate SSL-inspecting proxy, and Kyverno-signed images from internal ECR only `[confirmed]`[^k8s-pol]. Two multi-week lead-time blockers—GPU quota reservation (3–4 weeks) and firewall allowlisting for Partner SFTP (15 business days)—must open immediately to avoid a week-five stall.

```mermaid
flowchart TB
  subgraph Edge["Ingress / Perimeter"]
    WAF["Internal ALB + WAF (mTLS)"]
  end
  subgraph VPC["Customer VPC (eu-central-1, Data Residency Boundary)"]
    subgraph AppSub["Isolated App Subnets (EKS)"]
      Pods["Workloads (Non-Root, RO RootFS, IRSA)"]
    end
    Proxy["Corporate Egress Proxy (TLS Inspection + Private CA)"]
    ECR["Private ECR Mirror (Signed Images)"]
    KMS["CMEK KMS + Secrets Manager"]
    PL["VPC PrivateLink Endpoints"]
  end
  subgraph OnPrem["Customer On-Prem / IdP"]
    IdP["Corporate IdP & AD"]
    DNS["Split-Horizon DNS + Private PKI"]
  end
  WAF --> Pods
  Pods --> ECR & KMS & PL
  Pods --> Proxy
  PL --> IdP & DNS
```

## Topology & constraint inventory
| Domain | Verified Posture | Constraint / Delivery Impact |
|---|---|---|
| Network & Egress | Private subnets only; TLS-inspecting proxy; static NAT `[confirmed]`[^tf-net] | Must bundle corporate root CA in container trust store |
| Registries | Public `docker.io`/`pypi.org` blocked; Artifactory + ECR mirror `[confirmed]`[^k8s-pol] | 3-day security scan gate per new image/package |
| Compute & Quotas | EKS 1.31, PSA `restricted`, 64 vCPU avail; **0 GPU quota** `[confirmed]` | GPU inference blocked until quota ticket clears |
| KMS / TLS / DNS | CMEK required for S3/RDS/EBS; split-horizon DNS; cert-manager `[confirmed]`[^tf-net] | No AWS-managed default keys permitted |
| Residency & IAM | Strictly `eu-central-1`; IRSA only (no static IAM keys) `[confirmed]`[^tf-net] | Cross-region failover/LLM calls prohibited |

## Critical-path lead-time blockers
| # | Request / Gate | Est. Lead Time | Owner | Downstream Skill Impacted |
|---|---|---|---|---|
| 1 | `eu-central-1` GPU quota (4× L4) | 3–4 weeks `[unverified]` | `team:customer-cloud-platform` | `solution-design`, `delivery-plan` |
| 2 | Firewall allowlist for Partner SFTP | 15 business days `[unverified]` | `team:customer-netops` | `access-and-onboarding`, `integration-adapter` |
| 3 | Internal ECR mirror onboarding | 5 business days `[inferred]` | `team:customer-secops` | `security-architecture-review` |

## Gaps and unknowns
- Exact pod CIDR IP headroom during 2× surge scaling is `[unverified]` — owner: `team:customer-netops`.
- Whether PrivateLink exists for the managed vector DB is `[unverified]` — owner: `team:customer-cloud-platform`.

## Related concepts
- [Access register](/00b-access.md)
- [Security architecture review](/03d-security-architecture.md)
- [Identity integration ADR](/adr/0001-identity-okta.md)
````

## Common traps

- **Discovering TLS-inspecting proxies in week five.** Breaks Python/Node/JVM TLS handshakes until the corporate private CA bundle is explicitly mounted and trusted.
- **Assuming public registries or default cloud quotas are available.** Air-gapped mirrors and GPU reservations routinely carry multi-week lead times.
- **Overlooking data residency on secondary paths.** Logs, traces, backups, and managed LLM endpoints can silently cross borders unless pinned to approved regions.
- **Recording raw IPs, tokens, or private keys in the topology doc.** Reference secret-manager paths and approved network identifiers only.
