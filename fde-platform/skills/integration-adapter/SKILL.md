---
name: integration-adapter
description: "Build a resilient client adapter for an external or legacy system you do not control—observed contract discovery, defensive parsing, auth rotation, rate limits, webhooks, SFTP drops, and recorded fakes. Use when consuming a partner API, SOAP, mainframe, or batch feed whose docs disagree with reality. Not for publishing your own contract (contract-design), SSO/SCIM auth (auth-and-identity-integration), or read-only tracing (trace-the-flow)."
---

# Integration adapter

Talking defensively to an external system you cannot change.

## Why this exists

Enterprise integrations target systems that are undocumented, documented inaccurately, or owned by third parties. Two working assumptions prevent 3am outages: **observed traffic beats documentation** whenever they disagree, and **the remote interface will misbehave**—timing out, returning HTTP 200 with an error body, throttling without warning, or drifting schemas silently.

## When this applies

- Consuming a partner, vendor, mainframe, SOAP, legacy REST, inbound webhook, or SFTP/flat-file interface you do not control
- Existing vendor documentation disagrees with observed sandbox/production traffic
- Wrapping an unstable dependency behind a domain-shaped anti-corruption boundary

## When it doesn't

- Designing or versioning a contract *you* publish to external consumers — use `contract-design`
- Integrating enterprise SSO, SCIM provisioning, or RBAC/tenant ACLs — use `auth-and-identity-integration`
- Read-only tracing of an existing call flow — use `trace-the-flow` *(if `fde-core` is installed)*

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/02-system-map.md` & `<workspace>/03b-nfrs.md` *(optional)* — integration location, latency budgets, and data classification
- Access to existing callers in the repo plus sandbox traffic or redacted sample payloads

## Procedure

### 1. Mine existing callers and observe live traffic first

Before trusting any vendor PDF/WSDL, find existing callers in the repo—every sleep, retry, or weird cast encodes a past incident:

```bash
# Use git grep so .git, node_modules, vendor, and build outputs are skipped automatically
git grep -n -E "<hostname>|<ServiceName>|<distinctive-field>" | head -20
```

Trace workaround history with `git-archaeology` *(if `fde-core` is installed)*. Then capture real sandbox/recorded traffic and diff against docs: extra/missing fields, stringified numbers, locale commas, **HTTP 200 with error-in-body**, undocumented enums, and character encoding (UTF-8 BOM, ISO-8859-1, EBCDIC).

### 2. Isolate behind one anti-corruption adapter & parse defensively

Route all contact through one adapter exposing *your* domain interface so foreign types (`CUST_REC_TYPE_CD`) never leak into business logic:
- Treat every incoming field as optional; validate types and inspect HTTP 200 bodies for embedded `<fault>`/`errorCode` indicators.
- Map unknown enum values safely (e.g., `UNKNOWN`) and emit a **production schema-drift metric/alert** (bounded dimensions only—never raw payloads or unbounded IDs on metrics!) so silent upstream changes surface immediately.
- **Never log raw unredacted payloads** on parse failure; redact PII/PCI/tokens before logging (`security-compliance-check` if `fde-core` is installed).

### 3. Configure auth lifecycle, rate limiting, bulkheads, and pagination safety

Every operational parameter must be explicit:
- **Auth lifecycle & rotation:** for OAuth2 client credentials, implement **proactive single-flight token refresh** before expiry (avoids thundering herd on 401); support dual-key/cert rollover without downtime, clock-skew tolerance (`±60s`), and track static **egress IP allowlisting** lead times with the partner.
- **Timeouts, retries, `429` & bulkheads:** always set connect + read timeouts; retry transient errors only when idempotent (use partner idempotency keys or retry reads only) with exponential backoff + jitter; **enforce client-side rate limiting, honor `429` + `Retry-After` headers** (seconds or HTTP-date), isolate calls in a dedicated **bulkhead** (bounded pool/semaphore), and wrap with a circuit breaker + fallback.
- **Cursor pagination safety:** persist opaque cursors verbatim, guard against empty/duplicate pages on unstable upstream sorts, and cap max pages per sync to prevent infinite loops.

### 4. Handle inbound webhooks and SFTP / flat-file batch drops safely

When the partner pushes data instead of serving synchronous APIs:
- **Inbound webhooks:** verify **HMAC signature over raw request bytes** (constant-time compare), check timestamp replay window (`±5 min`), **fast-ack (`200`/`202` within partner timeout) after durably enqueueing** for async processing, and deduplicate by partner event ID.
- **SFTP / flat-file drops:** consume only after **atomic rename or `.done`/`.ok` marker file** (never read a half-written upload); validate file checksums and header/trailer row counts; pin explicit character encoding and EOL conventions; make ingestion **idempotent on re-delivery** (same batch filename/hash dropped twice must not double-post).

### 5. Build a behavior-rich fake from redacted fixtures

Build a fake implementing your adapter interface—not a brittle interaction mock—backed by redacted real response fixtures including timeouts, `429 Retry-After`, malformed payloads, and HTTP-200 error bodies.

**Stop** when observed-vs-documented divergences are recorded, the adapter boundary/resilience/auth/drift-alerting design is verified with recorded fakes, and `<workspace>/traces/<external-system>.md` is written. Do not send live production traffic or rotate credentials without explicit authorization.

## Output

Write `<workspace>/traces/<external-system>.md` (`type: Execution Trace`):

````markdown
---
type: Execution Trace
title: Integration Adapter — Legacy FX & Settlement Partner
description: Traffic-observed contract, defensive parsing, auth lifecycle, rate-limiting/bulkhead posture, and SFTP drop rules for Partner FX.
tags: [integration, adapter, resilience, sftp, webhooks]
status: draft
generated:
  by: fde-skills/integration-adapter
  at: "2026-04-12T17:00:00Z"
sources:
  - id: sandbox-cap
    resource: "capture://partner-fx-uat/2026-04-09-redacted"
    title: "Redacted UAT traffic capture (42 requests + 2 SFTP drops)"
  - id: existing-caller
    resource: "src/legacy/FxLegacyClient.java:41-95"
    title: "Existing legacy caller workarounds"
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-svc@e4b91a2
x-fde-confidence: "SOAP 200-faults, OAuth2 limits, and SFTP trailer rules [confirmed] in UAT; Sunday unannounced maintenance [inferred] from legacy comments."
x-fde-owner: "team:payments-integrations"
x-fde-skill: integration-adapter
---

# Integration Adapter — Legacy FX & Settlement Partner

**Executive verdict:** Partner FX's 2019 SOAP spec disagrees with live UAT behavior on four critical points—most dangerously HTTP `200` error bodies and locale-comma decimals `[confirmed]`[^sandbox-cap]. Isolating all calls behind `FxRateProvider` with a single-flight OAuth2 refresher, client-side rate limiter (`429`/`Retry-After`), bulkhead, and `.done`-gated SFTP ingestion protects core payments from partner instability.

```mermaid
flowchart LR
  Domain["Core Domain (FxRateProvider)"] --> Adapter["FxPartnerAdapter (Anti-Corruption)"]
  Adapter --> Auth["Single-Flight OAuth2 + mTLS"]
  Adapter --> Guard["Rate Limit + Bulkhead + CB"]
  Guard --> Partner["Partner FX API / SFTP"]
  Adapter -- "Unknown Enum / Parse Spike" --> Drift["Schema-Drift Counter & Alert"]
```

## Observed vs documented contract
| Aspect | Documented | Observed in UAT | Built Against |
|---|---|---|---|
| `rate` | decimal | String with comma decimal in `de-DE` `[confirmed]`[^sandbox-cap] | Observed (strict locale parser) |
| `status` | 3 values | 5 values (2 undocumented) `[confirmed]`[^sandbox-cap] | Observed → `UNKNOWN` + drift alert |
| Faults | HTTP 500 | **HTTP 200 with `<fault>` XML body** `[confirmed]`[^sandbox-cap] | Observed body inspection |
| SFTP nightly file | Plain CSV | UTF-8 BOM + `TRAILER\|<row_count>\|<sha256>` + `.done` `[confirmed]`[^sandbox-cap] | Atomic `.done` + checksum + idempotent hash |

## Resilience, auth & ingestion posture
| Control | Setting | Rationale |
|---|---|---|
| Timeout / Bulkhead | 3s connect, 10s read; max 16 concurrent | Observed p99 3.2s; prevents pool starvation `[confirmed]`[^sandbox-cap] |
| Rate limit / Retry | 20 RPS client cap; honor `429` + `Retry-After`; 2× reads only | No idempotency key on writes `[confirmed]`[^existing-caller] |
| Auth & egress | OAuth2 proactive refresh at 80% TTL (single-flight); mTLS cert expires 2026-09-01; static NAT IP allowlisted | Prevents 401 stampede; renewal owner `team:payments-integrations` |
| Inbound webhook | HMAC-SHA256 raw-body check, `±5m` replay guard, `202` fast-ack to durable queue | Partner aborts after 5s `[confirmed]`[^sandbox-cap] |
| Schema-drift alert | `partner_fx_schema_drift_total{field}` > 0 → ticket | Surfaces silent upstream changes without raw-payload logs |

## Adapter & fake coverage
- **Domain boundary:** `FxRateProvider` (`src/fx/FxPartnerAdapter.java:18-112`) — zero partner DTOs escape `[confirmed]`.
- **Fake:** `FakeFxRateProvider` with 14 redacted fixtures (timeouts, `429 Retry-After`, 200-fault, unknown enum, duplicate SFTP batch).

## Gaps and unknowns
- Production Sunday 02:00–04:00 UTC maintenance window is `[inferred]` from legacy comments[^existing-caller] and `[unverified]` with vendor TAM — owner: `team:payments-integrations`.

## Related concepts
- [System map](/02-system-map.md)
- [NFR baseline](/03b-nfrs.md)
- [Environment topology](/02c-environment-topology.md)
````

## Common traps

- **Running unpruned `grep -rn` across the repo.** Always use `git grep` so `node_modules`, `.git`, and build trees don't drown real callers.
- **Refreshing OAuth tokens reactively per thread on 401.** Triggers a thundering herd that locks out the client credential; refresh proactively via a single-flight lock.
- **Doing heavy work synchronously inside an inbound webhook handler.** Partner times out and retries repeatedly; verify HMAC, fast-ack, and enqueue.
- **Reading SFTP drops without a `.done` marker or idempotent file hash.** Consumes half-written files and double-posts on partner re-drops.
- **Ignoring `429 Retry-After` or schema drift.** Hammering a throttled partner triggers IP bans; unalerted unknown fields fail silently until finance notices.
