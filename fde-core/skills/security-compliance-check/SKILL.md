---
name: security-compliance-check
description: "Run a post-build, pre-release security and data-handling review on the actual code diff — sensitive data destinations, secrets/history, TLS/encryption, input validation/SSRF/injection, new dependency CVEs/licenses, erasure/residency, audit trail, and authorization — appending to 08-release-readiness.md. Use before release on regulated or sensitive diffs. Not for pre-build threat modeling (security-architecture-review) or runtime log-sample NFR validation (nfr-validation)."
---

# Security and compliance check

The post-build, pre-release pass on what the actual diff does with data, secrets, inputs, and permissions.

## Why this exists

Formal security reviews often carry multi-week lead times and happen right before launch. Equally common, serious leaks enter casually — a sensitive field added to an exception log, an error tracker capturing request bodies, a new event copying PII to downstream consumers, or a missing tenant filter.

This skill prepares a complete, cited evidence pack on the **built diff** so formal review confirms quickly instead of discovering surprises at go-live. It prepares for — never replaces — the organization's security sign-off.

## When this applies / when it doesn't

Use pre-release on any change touching personal, financial, health, auth, or audit data; adding a new field, outbound call, storage destination, or dependency; or operating inside SOX/PCI/HIPAA/GDPR scope.

**Boundary vs neighboring skills:**
- **Pre-build architecture, trust-boundary DFD, sub-processor disclosures, and STRIDE/OWASP threat modeling** → `security-architecture-review` (`03d-security-architecture.md`).
- **Runtime log-sample verification and audit-field NFR checks in staging** → `nfr-validation` Step 4.
- **This skill** audits the **actual post-build diff** before release and appends to `08-release-readiness.md`.

Skip for changes touching no data, external surface, dependencies, or permissions, and never represent this check as a penetration test.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/03b-nfrs.md` — data classifications, residency, erasure, and audit rules
- `<workspace>/03d-security-architecture.md` *(optional)* — pre-build controls to verify in the diff
- `<workspace>/06-blast-radius-*.md` & `<workspace>/06b-change-log.md` — diff scope and data flows
- Read `../_shared/change-review.md` and `../_shared/enterprise-constraints.md`
- **Start formal review early:** confirm review process and lead time via `change-control-navigation` well before release.

## Procedure

### 1. Classify every touched field (including indirect PII)

List every new or modified field (`personal`, `financial`, `health`, `auth`, `none`). Flag indirect identifiers and re-identification combos (order ID + timestamp + postcode). Where classification belongs to Security/Legal, tag your assessment `[inferred]` and name the confirming role.

### 2. Trace data destinations, erasure, and cross-border residency

Follow each sensitive field across every destination the diff touches:
- **Logs, metrics, traces, support/error-tracker payloads** (including exception messages and stack traces)
- **Caches** (in-memory, Redis, CDN, browser — check TTL and encryption)
- **Events & queues** (adding a field copies it into every consumer's retention boundary)
- **External APIs, persistence, backups, and replicas**
- **Right-to-erasure & cross-border residency:** Confirm new tables, buckets, caches, or event streams participate in existing deletion/anonymization workflows and keep regulated data inside approved geographic regions.

### 3. Scan secrets, history, TLS, and encryption at rest

Use `../_shared/change-review.md` across branch commits plus staged, unstaged, and untracked files. Run the approved local scanner with redacted output — **never print secret values or raw credential hunks into chat or artifacts**. Check git history for removed secrets using key names only:

```bash
git log --format=%h -S '<non-secret-key-name>' -- '<changed-path>'
```

If a real secret hit history, escalate immediately for **rotation** (deletion alone does not remove exposure). Verify TLS certificate verification is **enabled** on all outbound calls (watch for proxy bypasses per `../_shared/enterprise-constraints.md`) and cite platform encryption at rest.

### 4. Check input validation, SSRF, injection, and new dependencies

Inspect the actual diff for common high-severity defects:
- **Injection & input validation:** Parameterized SQL/ORM bindings (no string concatenation), strict schema/allow-list validation on untrusted input, safe HTML/CSV/command encoding, and safe deserialization.
- **SSRF & outbound calls:** Any user-influenced URL/host/webhook must enforce allow-lists and block link-local/metadata IPs (`169.254.169.254`, internal RFC1918 ranges).
- **New dependencies (CVE & license):** For any new library or container image in the diff, verify CVE scan status (Critical/High = 0 or approved waiver) and OSS license compliance against `03b-nfrs.md`.

### 5. Verify authorization, audit trail, and conditional AI controls

- **Authorization (not just authentication):** Verify role/scope checks **and** data-layer tenant filtering on every new endpoint, query, or field (presentation-layer filtering is bypassable).
- **Audit trail:** Confirm actor, timestamp, before/after state, retention, and tamper-evidence match `03b-nfrs.md` and `03d-security-architecture.md`.
- **Conditional AI/Agent check:** If the diff invokes an LLM, retrieval pipeline, or autonomous tool call, verify prompt-injection guardrails, data-retention/zero-training settings, and exercised action boundaries via `agent-action-safety` *(fde-ai)* and `ai-red-teaming-and-guardrails` *(fde-ai)* (or record equivalent evidence/gaps if `fde-ai` is unavailable).

### 6. Append to `08-release-readiness.md` (with missing-file bootstrap)

Write a 20-minute reviewer-ready pack under `## Security and compliance check` in `<workspace>/08-release-readiness.md`, recording the exact **`Revision` SHA**.

**Missing-file bootstrap rule:** If `<workspace>/08-release-readiness.md` does **not** exist yet, create it with valid OKF v0.3 frontmatter (`type: Verification Record`, `x-fde-skill: security-compliance-check`, `x-fde-source-revision: <repo>@<SHA>`, and `x-fde-confidence` explicitly noting `release-readiness` has not yet run), then append `## Security and compliance check`. If it exists, preserve all existing sections and `x-*` keys and update `generated.at` and `sources`.

**Stop** once every touched field, destination, erasure/residency check, secret/TLS/injection/dependency check, authz/audit verification, and open formal-review question is recorded against the exact revision SHA. Do not treat this pre-check as formal security approval.

## Output template

Append to `<workspace>/08-release-readiness.md` (bootstrapping OKF v0.3 frontmatter if the file is absent):

```markdown
## Security and compliance check

**Date:** 2026-03-18 · **Revision:** `payments-api@a3f9c1` · **Pre-check by:** FDE · **Formal review:** SEC-882 (`human:rev-sec-412`, pending)

### Executive Verdict
Diff `payments-api@a3f9c1` introduces one non-personal field (`currency`), zero new external dependencies, parameterized queries, and repository-layer tenant isolation `[confirmed]`[^diff-scan]. **One open question blocks formal sign-off:** whether the third-party error tracker scrubs full HTTP request bodies (`[unverified]`). Pre-build controls from `/03d-security-architecture.md` are verified in code except the error-tracker config.

### Data Classification, Destinations & Residency
| Field | Classification | Destination | Encrypted | Erasure / Residency | Confidence |
|---|---|---|---|---|---|
| `currency` | Non-personal (`team:security-arch`) | `refunds` table | Platform KMS at-rest ✅ | Inherits EU DB residency & 7y policy | `[confirmed]`[^diff-scan] |
| `currency` | Non-personal | `refund.processed` Kafka | TLS in-transit ✅ | 4 consumers inherit retention | `[confirmed]`[^diff-scan] |
| `customer_id` | Indirect PII (existing) | Error tracker SDK | TLS ✅ | **Unverified** if full body sent to US vendor | `[unverified]` |

### Diff Security Controls
| Control Area | Finding & Citation | Verdict |
|---|---|---|
| Secrets & git history | Approved scanner run on `a3f9c1` (0 hits; sample limitations noted); key-name history clean | ✅ `[confirmed]`[^diff-scan] |
| Transit & TLS | `FxClient.java:22` enforces TLS 1.3 + default cert verification | ✅ `[confirmed]`[^diff-scan] |
| Input validation / SSRF / Injection | Enum allow-list on `currency` (`RefundController.java:41`); parameterized JPA; static FX base URL (no SSRF) | ✅ `[confirmed]`[^diff-scan] |
| New dependencies (CVE / license) | Zero lockfile/dependency additions in diff (`git diff --stat`) | ✅ `[confirmed]`[^diff-scan] |
| Authorization & tenant isolation | `@PreAuthorize("hasRole('REFUND_WRITE')")` + repo-layer `WHERE tenant_id = :tid` (`RefundRepository.java:88`) | ✅ `[confirmed]`[^diff-scan] |
| Audit & tamper-evidence | Actor, timestamp, before/after written to append-only table (`RefundAudit.java:44`; no delete grant `[inferred]`) | ⚠️ `[inferred]` |
| AI/Agent safety *(conditional)* | Not applicable (no LLM or tool-calling paths in diff) | n/a |

### Open Items & Gaps for Formal Review
| # | Question / Gap | Risk if Unresolved | Owner |
|---|---|---|---|
| 1 | Does the error-tracker SDK scrub HTTP request bodies before shipping to vendor? | Potential PII leakage + cross-border residency breach | `team:platform-sre` |
| 2 | Confirm DB role lacks `DELETE`/`UPDATE` grant on `refund_audit` | Audit trail tamper-evidence requirement (`N3`) | `team:dba` |

[^diff-scan]: Local diff inspection and redacted secret scan on `payments-api@a3f9c1` (2026-03-18).
```

## Common traps

- **Checking only code lines instead of data destinations** (error trackers, event payloads, caches, backups).
- **Deleting a committed secret instead of triggering rotation** (it remains in git history).
- **Checking authentication without data-layer authorization/tenant filtering**, or skipping SSRF/injection and new-dependency checks.
- **Confusing this post-build diff check with pre-build `security-architecture-review` or runtime `nfr-validation`, or presenting it as formal sign-off.**
