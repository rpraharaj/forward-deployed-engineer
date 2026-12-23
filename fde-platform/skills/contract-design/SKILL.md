---
name: contract-design
description: "Design a published API, event, outbound webhook, or schema contract as the producer—covering compatibility rules, versioning lifecycle, async/webhook semantics, rate limits, idempotency, and CI breaking-change gates. Use when publishing or changing an interface consumed outside your repo, adding fields to shared payloads, or planning API deprecation. Not for consuming an external system you do not control (integration-adapter) or caller mapping only (blast-radius)."
---

# Contract design

Designing a published interface other teams and external consumers depend on.

## Why this exists

An internal interface changes in one PR; a published contract becomes a coordination problem the moment consumers live outside your repository. You no longer control when—or whether—they upgrade. Designing a contract around internal domain models without versioning, operational guarantees, or automated compatibility checks locks in permanent technical debt or silently breaks partners.

## When this applies

- Publishing or modifying a REST/gRPC API, event topic, outbound webhook, or shared schema as the **producer/publisher**
- Adding fields, enum values, or endpoints consumed outside your repository
- Defining a versioning, deprecation, and retirement lifecycle

## When it doesn't

- Consuming an external, partner, or legacy system you do not control — use `integration-adapter`
- Internal interfaces with all callers in one repository — refactor directly
- Mapping existing callers without changing the contract — use `blast-radius` *(if `fde-core` is installed)*

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/06-blast-radius-*.md` *(optional)* — ring 3/4 consumer inventory; if unchecked, assume consumers are uncontrollable
- `<workspace>/03b-nfrs.md` & `<workspace>/02b-ownership.md` *(optional)* — data classification and coordination owners

## Procedure

### 1. Classify consumer control before choosing compatibility rules

| Consumer type | Control | Design implication |
|---|---|---|
| Other team, same org | Coordinated | Breaking changes possible with notice and telemetry |
| External partner | Contractual | Breaking changes require SLA/contractual notice |
| Mobile / embedded client | **None** | Old versions call indefinitely; design additive-forever |
| Unknown (unchecked ring 4) | **None** | Treat as uncontrollable until telemetry proves otherwise |

Never assume additive changes are automatically safe: strict JSON validators, positional parsers, and exhaustive enum switches break on new fields or enum values. Document "consumers MUST ignore unknown fields and handle unknown enum values" explicitly.

### 2. Define versioning lifecycle and RFC 8594 deprecation headers

Pick one strategy (additive-only, URI `/v2/`, header negotiation, Protobuf/Avro schema evolution, or event-type versioning) and define its **end-of-life contract** up front: overlap duration, retirement traffic gate (e.g., `< 0.1%` for 30 days), per-consumer version observability (`consumer_id` + `api_version` logged), and **RFC 8594 HTTP headers** (`Deprecation`, `Sunset`, and `Link: <migration-url>; rel="sunset"`). Without version telemetry, retiring v1 becomes a blind discovery project (`decommission-plan` if `fde-migration` is installed).

### 3. Specify synchronous operational surfaces & failure semantics

Define these explicitly so consumers do not guess differently:
- **Pagination:** prefer opaque **cursor pagination** over `offset`/`limit` on mutating datasets (offset drifts and duplicates/skips rows under concurrent writes).
- **Rate limiting:** return `429 Too Many Requests` with `Retry-After` and `X-RateLimit-Limit` / `X-RateLimit-Remaining` / `X-RateLimit-Reset`.
- **Idempotency:** specify `Idempotency-Key` header, **TTL** (e.g., 24h), replay behavior (`200`/`201` original result), and **`409 Conflict` or `422 Unprocessable Entity` when the same key is reused with a different request payload**.
- **Error taxonomy:** distinguish retryable (`429`, `502`/`503`/`504`) from terminal (`400`, `401`, `403`, `409`, `422`), plus timeout budgets and partial-success rules.

### 4. Specify async/event and outbound webhook contracts

When publishing asynchronous interfaces, specify both planes explicitly:
- **Async/event contracts:** delivery guarantee (**at-least-once** requiring consumer idempotency), **ordering & partition key** (e.g., `order_id`), **Schema Registry compatibility mode** (`BACKWARD`, `FORWARD`, or `FULL` transitive), **thin vs fat event** choice (ID + pointer vs self-contained snapshot—watch PII/retention in fat events), and **DLQ / poison-pill contract** (max retries, dead-letter envelope, replay policy).
- **Outbound webhooks:** **HMAC-SHA256 signature** over raw body + timestamp with **dual-secret rotation window**, replay timestamp tolerance (e.g., `±5 min`), exponential backoff retry schedule (e.g., 24h cap), **receiver fast-ack timeout** (e.g., `2xx` within 5s), and endpoint circuit/auto-pause policy.

### 5. Enforce compatibility with automated CI breaking-change linters

A contract documented only in prose drifts immediately. Commit the machine-readable schema (OpenAPI, `.proto`, Avro/JSON Schema) decoupled from internal domain models (never leak internal ORM entities) and gate PRs with automated linters:
- **OpenAPI:** `oasdiff breaking`
- **Protobuf / gRPC:** `buf breaking --against '.git#branch=main'`
- **Avro / JSON Schema:** Schema Registry compatibility check in CI
- **Consumer-driven:** Pact broker verification where coordinated consumers exist

Check data classification with `security-compliance-check` *(if `fde-core` is installed)* so PII never leaks across boundaries.

**Stop** when consumer control is classified, compatibility/versioning/operational/async-or-webhook semantics are specified, CI breaking-change enforcement is chosen, and the ADR is written to `<workspace>/adr/NNNN-contract-<name>.md` alongside the machine-readable schema draft.

## Output

Write `<workspace>/adr/NNNN-contract-<name>.md` (`type: Decision Record`) plus the repo schema:

````markdown
---
type: Decision Record
title: ADR-0004 — Refunds API, Event & Webhook Contract
description: Producer compatibility commitment, versioning lifecycle, async/webhook semantics, and CI breaking-change gates for Refunds v2.
tags: [contract-design, api, events, webhooks, adr]
status: draft
generated:
  by: fde-skills/contract-design
  at: "2026-04-12T15:00:00Z"
sources:
  - id: blast
    resource: "/06-blast-radius-refunds.md"
    title: "Refunds blast-radius consumer ring inventory"
  - id: openapi
    resource: "api/refunds-v2.openapi.yaml"
    title: "Draft OpenAPI 3.1 contract specification"
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-svc@e4b91a2
x-fde-confidence: "Internal callers and OpenAPI schema [confirmed]; external partner strict-parser tolerance [unverified]."
x-fde-owner: "team:payments-api"
x-fde-skill: contract-design
---

# ADR-0004 — Refunds API, Event & Webhook Contract

**Executive verdict:** Publish `/v2/refunds` as an additive-within-major OpenAPI 3.1 contract paired with `refund.settled.v1` Avro events (`FULL_TRANSITIVE`) and HMAC-signed outbound webhooks `[confirmed]`[^openapi]. Because mobile and unknown consumers cannot be force-upgraded `[confirmed]`[^blast], v1 remains supported for 12 months with RFC 8594 `Deprecation`/`Sunset` headers and `oasdiff` CI blocking breaks.

```mermaid
sequenceDiagram
  participant C as Consumer
  participant API as Refunds API v2
  participant Bus as Kafka + Schema Registry
  participant WH as Partner Webhook
  C->>API: POST /v2/refunds (Idempotency-Key)
  API-->>C: 201 Created (or 409 payload mismatch / 429 Retry-After)
  API->>Bus: refund.settled.v1 (key=order_id, FULL_TRANSITIVE)
  API->>WH: POST webhook (HMAC-SHA256 + Timestamp, 5s ack timeout)
```

## Consumers & control
| Consumer | Type | Control | Coordination & Telemetry |
|---|---|---|---|
| `billing-web` | Internal | Coordinated | Same-quarter migration; `consumer_id` logged `[confirmed]`[^blast] |
| Partner X | External | Contractual | 90-day notice + `Sunset` header `[confirmed]`[^blast] |
| Mobile v1.x | Uncontrollable | None | Indefinite additive compatibility required `[confirmed]`[^blast] |

## Contract surfaces & CI enforcement
| Surface | Semantics & Rules | Automated CI Gate |
|---|---|---|
| REST `/v2/refunds` | Cursor pagination; `429` + `Retry-After`/`X-RateLimit-*`; `Idempotency-Key` 24h TTL (`409` on payload mismatch); RFC 8594 `Deprecation`/`Sunset` | `oasdiff breaking` on PR |
| Event `refund.settled.v1` | At-least-once; partition key `order_id`; **thin event** (ID + currency/amount, no PII); Schema Registry `FULL_TRANSITIVE`; DLQ after 5 retries | Schema Registry CI check |
| Outbound Webhook | `X-Signature-256` HMAC-SHA256 (dual-secret 7d rotation); `±5m` replay window; 5s receiver ack; exp backoff 24h → auto-pause | Contract fixture tests |

## Migration & retirement path
- Log `consumer_id` + `api_version` on every request; emit `Deprecation: true` and `Sunset: Sat, 01 May 2027 00:00:00 GMT` on `/v1/*`. Retirement gate: `< 0.1%` traffic for 30 consecutive days.

## Gaps and unknowns
- Partner X JSON parser strictness on additive fields is `[unverified]` — owner: `team:partner-eng`.

## Related concepts
- [Blast radius](/06-blast-radius-refunds.md)
- [NFR baseline](/03b-nfrs.md)
````

## Common traps

- **Assuming additive fields or enum values never break consumers.** Strict validators and exhaustive switches crash unless consumer tolerance is verified.
- **Skipping idempotency payload-mismatch rules.** Reusing an `Idempotency-Key` with a different amount must return `409`/`422`, never silently return the old success.
- **Using offset pagination on live write tables.** Causes skipped or duplicated items under concurrent inserts.
- **Relying on prose instead of CI breaking-change linters.** Without `oasdiff`/`buf breaking`/Schema Registry checks in CI, breaking changes will slip through review.
- **Sending unsigned webhooks or synchronous long timeouts.** Always enforce HMAC + replay timestamps + dual-secret rotation + fast-ack receiver budgets.
