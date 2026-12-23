# Extended NFR Categories

Use this reference alongside Step 2 of `nfr-baseline` when an engagement touches user interfaces, multi-region markets, LLM/cloud unit economics, third-party open-source governance, stateful disaster recovery, or asynchronous/distributed pipelines. Record "Not applicable" in one line for categories outside scope rather than skipping the check silently.

## 1. Accessibility (WCAG / a11y)

Applies to any customer-facing or internal web/mobile UI, generated PDF/HTML report, or public-sector portal.

- **Standard & level:** e.g., WCAG 2.2 AA (often legally mandated for EU EAA, ADA, Section 508).
- **Testable statements:**
  - Zero critical/serious axe-core violations across primary flows in CI.
  - Full keyboard-only navigation and visible focus order for checkout/approval forms.
  - Color contrast >= 4.5:1 (normal text) and screen-reader announcements for async validation errors.
- **Holder:** Product / UX Accessibility Lead (`team:design-systems`) or Legal/Compliance.

## 2. Internationalization & Localization (i18n / l10n)

Applies to multi-country products, multi-currency finance, or non-ASCII user data.

- **Scope checks:** Character encoding (UTF-8 end-to-end, including DB collation and CSV/Excel exports), RTL layout support, locale-specific number/date/currency formatting, timezone storage (UTC at rest, explicit zone on display), and translation-workflow freeze windows.
- **Testable statements:**
  - All user-visible strings externalized to resource bundles; zero hardcoded locale assumptions in currency rounding (e.g., JPY 0 decimals, KWD 3 decimals).
  - Non-ASCII names (`O'Brien`, `Müller`, CJK, Arabic) round-trip intact across API, DB, and downstream batch exports.
- **Holder:** Product Localization (`team:product`) and Finance Operations (`team:finops`).

## 3. FinOps & LLM / Cloud Unit Economics

Applies to high-volume APIs, data pipelines, egress-heavy cross-region flows, and all LLM/AI workloads.

- **Scope checks:** Cost per transaction/1k requests/1k cases, token budgets (input/output/cached ratio), model-tier fallback caps, egress/NAT gateway fees, warehouse query scan limits, and runaway-loop hard ceilings.
- **Testable statements:**
  - Blended LLM + retrieval cost <= \$0.04 per resolved ticket at p95 prompt length, enforced by a per-request token ceiling and daily spend circuit breaker.
  - Warehouse incremental job scans <= 50 GB/run (hard query-bytes cap enabled).
- **Holder:** FinOps (`team:finops`) or Engineering Sponsor (`team:platform`). For AI workloads, pair with `ai-economics-and-latency` *(fde-ai)*.

## 4. Open-Source License, SBOM & CVE SLAs

Applies whenever new dependencies, container base images, or vendor SDKs are introduced.

- **Scope checks:** Permitted license allow-list (e.g., MIT/Apache-2.0 allowed; AGPL/GPL restricted), CycloneDX/SPDX SBOM generation in CI, remediation SLAs by CVSS severity (e.g., Critical <= 48h, High <= 14d), and private mirror/artifact registry rules.
- **Testable statements:**
  - Zero prohibited licenses and zero unwaived Critical/High CVEs in container + lockfile scan on release candidate digest.
  - SBOM generated and attached as a release artifact in CI.
- **Holder:** AppSec / Supply-Chain Security (`team:appsec`) and Legal (`team:legal`).

## 5. Disaster Recovery, BCP & Backup/Restore

Applies to any stateful database, object store, queue, or business-critical service.

- **Scope checks:** Explicit **RPO** (maximum acceptable data loss window), **RTO** (maximum acceptable restore duration), cross-region replication vs point-in-time recovery (PITR), backup encryption/immutability, and **last rehearsed restore date** (an untested backup is an assumption).
- **Testable statements:**
  - PITR restore to a clean staging cluster completes within RTO <= 30 min with RPO <= 5 min, verified quarterly.
  - Regional failover runbook rehearsed without manual secret recreation.
- **Holder:** Platform SRE / DBA (`team:sre`, `team:dba`) and Business Continuity (`team:bcp`).

## 6. Eventual-Consistency & Data-Freshness Budgets

Applies to event-driven architectures, CQRS read replicas, caches, search/RAG indexes, and analytics pipelines.

- **Scope checks:** Maximum tolerated staleness between write and read, out-of-order event handling, idempotency window, read-your-own-writes guarantees for the acting user, and reconciliation lag bounds.
- **Testable statements:**
  - Read replica / search index reflects committed order updates within <= 5s at p99; acting user sees read-your-own-writes immediately via primary/session token.
  - CDC-to-warehouse pipeline freshness <= 15 min, with automated lag alert > 20 min.
- **Holder:** Domain Engineering (`team:domain-eng`) and Data Platform (`team:data-platform`).
