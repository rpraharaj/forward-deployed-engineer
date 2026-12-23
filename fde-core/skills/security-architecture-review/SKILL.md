---
name: security-architecture-review
description: "Produce a pre-build ARB pack and lightweight threat model (03d-security-architecture.md) with a Mermaid trust-boundary DFD, asset/sub-processor and AI retention disclosures, STRIDE plus OWASP (Web/API and LLM Top 10) threat-to-control matrix, and residual-risk sign-off table. Use before building changes touching sensitive data, auth, external APIs, or LLMs. Not for post-build diff audits (security-compliance-check) or NFR targets (nfr-baseline)."
---

# Security architecture review

Pre-build threat modeling and ARB preparation — catching architectural security blockers before writing code.

## Why this exists

Enterprise Architecture Review Boards (ARBs) and InfoSec teams often reject solutions *after* weeks of engineering because an external sub-processor violated data residency, an LLM endpoint retained customer prompts for training, or a trust boundary lacked tenant isolation. Fixing a structural security defect after implementation costs ten times more than catching it at design time.

This skill produces a crisp, decision-ready pre-build security pack (`03d-security-architecture.md`) that lets InfoSec and Privacy review the **architecture** before coding starts, and hands exact planned controls to `security-compliance-check` to verify once the diff exists.

## When this applies / when it doesn't

Use **before building** any change that introduces or alters:
- External APIs, third-party SaaS/sub-processors, or cross-border data flows
- Authentication, authorization, tenant boundaries, or privileged service accounts
- Personal, financial, payment, health, or regulated data storage/messaging
- LLM, RAG, or autonomous agent workflows (prompt/data retention, tool invocation, untrusted input)

**Boundary vs neighboring skills:**
- **This skill (`03d-security-architecture.md`)** runs **pre-build** on the proposed design (trust boundaries, sub-processors, STRIDE/OWASP controls, residual-risk sign-off).
- **`security-compliance-check`** runs **post-build** on the actual code diff (secrets scan, actual log/event leaks, SQL/SSRF/CVE checks) before release.
- **`nfr-baseline` (`03b-nfrs.md`)** sets measurable non-functional targets and review lead times; **`ai-red-teaming-and-guardrails`** and **`agent-action-safety`** *(fde-ai)* empirically test AI controls once built.

Skip for pure internal refactors that change no trust boundaries, data classifications, external calls, or permissions.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md` and `../_shared/enterprise-constraints.md`.

- `<workspace>/00-engagement.md` — regulatory scope (SOX, PCI, HIPAA, GDPR, EU AI Act) and constraints
- `<workspace>/02-system-map.md` and/or `02c-environment-topology.md` *(fde-platform)* — existing VPC, egress, IAM, and stores
- `<workspace>/03-requirements.md` & `<workspace>/03b-nfrs.md` — permitted/forbidden actors, data classifications, audit rules
- `<workspace>/adr/*` (`solution-design`) *(optional)* — proposed architecture under review

## Procedure

### 1. Bound the review scope and regulatory posture

Name the exact components, user/service actors, target environments, and applicable regimes (GDPR, PCI-DSS, HIPAA, SOX, ISO 27001, internal AI policy). Confirm ARB lead time and required sign-off authorities (`team:security-arch`, `team:privacy`, `team:ai-governance`) via `change-control-navigation`.

### 2. Draw the trust-boundary Data Flow Diagram (DFD)

Map every component, data store, and external endpoint inside explicit **trust zones** (`Untrusted / External`, `Edge / API Gateway`, `App / Private VPC`, `Data & Secrets`, `Third-Party / LLM Sub-processors`). Label every edge crossing a trust boundary with **protocol, authentication mechanism, and data classification**. Every trust-boundary crossing is an attack surface.

### 3. Complete the asset, sub-processor & AI data-retention inventory

For every sensitive asset and external integration record:
- Data classification, hosting region/residency, encryption in transit/at rest (and who holds KMS keys), retention and right-to-erasure path
- **Sub-processor disclosures:** vendor legal entity, DPA/BAA status, hosting geography, and whether logs/telemetry/error-trackers also transmit payloads to third parties
- **AI / LLM data-retention disclosures** *(when any model or external AI API is in scope)*: exact model provider/region, contractual **zero-data-retention (ZDR) and no-training guarantees**, prompt/completion redaction before egress, vector-store tenant isolation, and human-in-the-loop approval bounds for state-changing actions

### 4. Build the lightweight STRIDE + OWASP threat-to-control matrix

Focus on concrete, high-impact threats at each trust boundary rather than exhaustive boilerplate:
- **STRIDE:** Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege.
- **OWASP Web / API Top 10:** Broken Object/Function Level Authorization (BOLA/BFLA), SSRF, Injection, Misconfiguration, Unsafe API Consumption.
- **OWASP LLM Top 10 *(when AI is in scope)*:** Prompt Injection (LLM01), Sensitive Info Disclosure (LLM02), Supply Chain / Model Provenance (LLM03), Excessive Agency (LLM06), System Prompt Leakage (LLM07).

For every identified threat record: **Affected boundary, Severity, Planned Architectural Control, Verification Skill/Method** (`security-compliance-check`, `nfr-validation`, `verification-plan`, `agent-action-safety` *(fde-ai)*, `ai-red-teaming-and-guardrails` *(fde-ai)*), and **Owner role**.

### 5. Compile the residual-risk sign-off pack

Every architecture leaves residual risks (e.g., third-party SLA, unverified vendor telemetry setting, phased rollout control). State each residual risk plainly with its compensating control, risk rating, expiry/revisit trigger, and **named sign-off authority** (using role aliases or ticket-linked reviewer IDs such as `human:rev-sec-412`, never personal emails).

Draft the ARB submission pack; submit or send only with explicit user authorization (`../_shared/workspace-conventions.md`).

**Stop** once the trust-boundary DFD, asset/sub-processor/AI-retention disclosures, STRIDE + OWASP threat-to-control matrix, residual-risk sign-off table, and open ARB blockers are recorded in `<workspace>/03d-security-architecture.md`. Do not write code or treat this pre-build review as post-build release sign-off.

## Output template

Write to `<workspace>/03d-security-architecture.md`:

```markdown
---
type: Decision Record
title: Security Architecture Review — Multi-Currency Refund & Dispute Assistant
description: Pre-build ARB pack with trust-boundary DFD, sub-processor & AI retention disclosures, STRIDE/OWASP matrix, and residual-risk sign-off.
tags: [security, architecture, threat-model, arb, stride, owasp]
status: draft
generated:
  by: fde-skills/security-architecture-review
  at: "2026-03-15T15:00:00Z"
sources:
  - id: reqs
    resource: /03-requirements.md
    title: Requirements Specification
  - id: nfrs
    resource: /03b-nfrs.md
    title: NFR Baseline
  - id: adr4
    resource: /adr/0004-refund-currency.md
    title: ADR-0004 Refund Currency Design
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Internal VPC boundaries and authz design [confirmed]; vendor FX & LLM ZDR contract attachments [unverified] pending Privacy review."
x-fde-owner: "team:security-arch"
x-fde-skill: security-architecture-review
---

# Security Architecture Review — Multi-Currency Refund Service

## Executive Verdict
The proposed architecture (`ADR-0004`) keeps all cardholder/PII data inside the EU private VPC and enforces repository-layer tenant isolation + TLS 1.3 mTLS to the FX gateway `[confirmed]`[^adr4]. **Two pre-build conditions must clear before ARB approval:** (1) confirm zero request-body capture in the external error-tracker SDK, and (2) verify zero-data-retention (ZDR) terms if the Phase 2 AI dispute assistant enters scope. All planned controls map to post-build checks in `security-compliance-check`.

## Trust-Boundary Data Flow Diagram
```mermaid
flowchart LR
  subgraph Untrusted["Zone 0: External Callers"]
    Web["Billing Web / API Client"]
  end
  subgraph Edge["Zone 1: API Gateway (EU)"]
    GW["Gateway: JWT + Rate Limit"]
  end
  subgraph VPC["Zone 2: Private App VPC (EU)"]
    API["payments-api (ROLE_REFUND_WRITE)"]
    DB[("payments-db (KMS Encrypted)")]
    K[["Kafka: refund.processed (TLS)"]]
  end
  subgraph ThirdParty["Zone 3: External Sub-Processors"]
    FX["FX Rate Gateway (TLS 1.3, No PII)"]
    ERR["Error Tracker SaaS (US/EU?)"]
  end
  Web -->|"HTTPS + OAuth2 JWT"| GW
  GW -->|"mTLS + X-Tenant-Id"| API
  API -->|"TLS JDBC (tenant_id scoped)"| DB
  API -->|"TLS + SASL (currency only)"| K
  API -->|"HTTPS (currency pair, no PII)"| FX
  API -.->|"HTTPS stack traces [check scrub]"| ERR
```

## Asset, Sub-Processor & AI Data-Retention Disclosures
| Asset / Sub-Processor | Classification | Region / Residency | Encryption & KMS | Retention / Erasure | AI Training / ZDR |
|---|---|---|---|---|---|
| `payments-db` (`refunds`) | Indirect PII (`customer_id`), Financial | EU-West (private VPC) | AES-256 CMK (`team:platform-sre`) | 7y SOX; linked to GDPR erasure job | n/a |
| FX Rate Gateway (Vendor A) | Non-PII (`currency`, rate) | EU-Central (DPA signed) | TLS 1.3; static allow-listed host | Vendor access logs 30d | n/a |
| Error Tracker (Vendor B) | **Risk: stack traces / bodies** | **Unverified** (US vs EU) | TLS 1.3 | 90d vendor-controlled | Confirm body scrubbing |
| *(Conditional)* LLM Provider | N/A in Release 1 | Must be EU endpoint if Phase 2 enabled | TLS 1.3 | Contractual ZDR required | **No training; PII redacted pre-egress** |

## STRIDE + OWASP Threat-to-Control Matrix
| ID | Threat (STRIDE / OWASP) | Boundary | Sev | Planned Control | Verified By | Owner |
|---|---|---|---|---|---|---|
| T1 | **EoP / OWASP API1 (BOLA):** Cross-tenant refund via forged `order_id` | Zone 1 → 2 | High | Enforce `WHERE tenant_id = :jwt_tid` at repository layer + `ROLE_REFUND_WRITE` | `verification-plan` (AC-4), `security-compliance-check` | `team:payments-eng` |
| T2 | **Info Disclosure:** PII leaked into error tracker or app logs | Zone 2 → 3 | High | Strip request bodies in SDK; log allow-listed IDs only | `security-compliance-check`, `nfr-validation` | `team:platform-sre` |
| T3 | **Tampering / SSRF (OWASP A10):** Attacker redirects FX call | Zone 2 → 3 | Med | Static allow-listed FX base URL; reject dynamic host config; strict TLS cert verify | `security-compliance-check` | `team:payments-eng` |
| T4 | **Repudiation:** Unattributed refund or altered audit rows | Zone 2 | High | Append-only `refund_audit` (actor, timestamp, before/after); revoke app `DELETE` | `security-compliance-check`, `nfr-validation` | `team:dba` |
| T5 | **DoS:** Slow FX gateway exhausts shared pool | Zone 2 → 3 | High | Explicit 2s FX timeout + circuit breaker + original-currency fallback | `nfr-validation` (N5) | `team:payments-eng` |
| T6 | *(If AI added)* **OWASP LLM01/06:** Prompt injection / unauthorized refund tool call | Zone 2 → LLM | High | Deterministic allow-listed actions; human approval gate; no raw write tools | `agent-action-safety` & `ai-red-teaming-and-guardrails` *(fde-ai)* | `team:ai-platform` |

## Residual-Risk Sign-Off Pack
| Risk ID | Residual Risk | Compensating Control | Revisit Trigger | Authority & Status |
|---|---|---|---|---|
| RR-1 | Existing `refund.processed` consumers inherit new optional field under their own retention | Field `currency` classified non-PII; additive optional schema | If any PII field added to event | `human:rev-sec-412` (`team:security-arch`) — Pending ARB |
| RR-2 | Error-tracker vendor residency/scrubbing unconfirmed | Block prod flag enablement until scrubbing verified | Before Release 1 CAB | `team:privacy` — **Open blocker** |

## Gaps and unknowns
- Vendor B error-tracker DPA residency and request-body scrubbing configuration are `[unverified]` — owner `team:platform-sre` to confirm before `security-compliance-check`.
- Phase 2 AI dispute assistant ZDR/no-training addendum is `[unverified]` — required before any AI prototype leaves sandbox (`team:privacy`).

## Related concepts
- Requirements: [03-requirements.md](/03-requirements.md) · NFRs: [03b-nfrs.md](/03b-nfrs.md) · Design: [0004-refund-currency.md](/adr/0004-refund-currency.md)
- Post-build verification: `security-compliance-check`, `nfr-validation`, `release-readiness`

[^adr4]: ADR-0004 Refund Currency Design (`/adr/0004-refund-currency.md`).
```

## Common traps

- **Running this review after code is written** (turning architecture risk reduction into a late launch blocker).
- **Drawing a component box diagram without explicit trust boundaries** or omitting external logging/error-tracker sub-processors.
- **Skipping AI data-retention, ZDR, and OWASP LLM Top 10 checks** when an LLM or agent tool is anywhere in the design.
- **Confusing this pre-build review with post-build `security-compliance-check`** or failing to get explicit sign-off on open residual risks.
