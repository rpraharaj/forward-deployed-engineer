---
name: trace-the-flow
description: "Walk one concrete business operation end to end across code layers, data mutations, auth/tenant/correlation propagation, process/transaction boundaries, and error/retry paths, producing a cited Execution Trace with a Mermaid sequence diagram. Use before modifying an unfamiliar request path or debugging cross-layer behavior. Not for repo breadth (repo-recon), human processes (workflow-discovery), or history (git-archaeology)."
---

# Trace the flow

Walking one concrete software operation from entry to side effects — citing every hop and refusing to guess.

## Why this exists

`repo-recon` shows where components live; it does not show what actually executes. A single business action ("customer places an order") routinely crosses filters, DI proxies, transactions, data mutations, queues, and error handlers invisible from any single file.

The danger is **plausible reconstruction** — bridging an unseen hop with a confident guess. This skill requires a `path:line` citation at every hop and marks every unseen boundary explicitly `[unverified]`.

## When this applies / when it doesn't

Use before modifying a request/job path you have not walked, when asked "what happens in code when a user does X?", when symptoms and causes span components, or before changing an integration.

Skip for repo-wide cartography (`repo-recon`), mapping human/manual business processes (`workflow-discovery`), deep data-model profiling (`data-archaeology` *(fde-data)*), or historical intent (`git-archaeology`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/02-system-map.md` *(recommended)* — identifies entry points and external dependencies
- `<workspace>/01-environment.md` *(optional)* — running the flow locally upgrades `[inferred]` hops to `[confirmed]`

## Procedure

### 1. Pick one concrete operation in business terms

Name it for the business action, not a class (`traces/customer-places-order.md`, never `traces/OrderController.md`). Pick one concrete variant (*"saved card, EUR, existing customer"*) and note excluded branches rather than tangling every branch into one diagram.

### 2. Find the true entry point (including what runs before the handler)

Check gateways, ingress rules, servlet filters, middleware, auth interceptors, and transaction proxies executing *before* the controller or consumer method — they routinely mutate requests, resolve tenants, and open transactions.

### 3. Follow every hop, citing code, data mutations, and indirection

At each hop record: **where it lives (`path:line`), what it executes, what data it mutates** (tables inserted/updated/deleted, cache keys written, events emitted, external state changed), **and what it passes forward**.

Whenever control disappears (DI, events, reflection, DB triggers/CDC, gateways, feature flags, mainframe/batch), consult `references/following-indirection.md`. If still unresolved, **write the gap into the trace as `[unverified]`** with what resolves it — never bridge with a guess.

### 4. Mark every boundary crossing and context propagation

Flag every boundary explicitly: **Process/network**, **Transaction** (start, commit, rollback, and anything executing *outside* it), **Thread/async**, **Message queue** (delivery semantics + consumer idempotency), and **Team ownership**.

At every thread, async, queue, and network boundary, verify **auth, tenant-context, and correlation-ID propagation**: does the caller's role/tenant context survive async handoffs (or get lost from a thread-local?), is tenant filtering enforced at the data layer, and does a correlation ID travel end to end for debugging?

### 5. Trace unhappy paths, timeouts, and idempotency

For each hop check: where exceptions are caught, retry count/backoff, **whether retries are idempotent**, explicit timeouts (an unset timeout is a finding), circuit breakers/fallbacks, caller error shape, and whether partial failure leaves inconsistent state.

### 6. Verify by running locally (with clean instrumentation hygiene)

Where runnable locally or in a disposable test, execute the flow with a debugger or temporary local log statements to upgrade `[inferred]` hops to `[confirmed]`.

**Local-only instrumentation hygiene:** Keep temporary probes strictly local, never log secrets or real PII, remove all temporary debug lines afterward, and confirm `git status` / `git diff` is clean before finishing. If you cannot run the flow, state so in `x-fde-confidence`.

### 7. Stop at the operation's boundary

Record external/downstream services as endpoints rather than recursively tracing every downstream repo. If a downstream service is where the real problem lives, open a separate trace for it.

**Stop** once the concrete scenario's entry point, every in-scope hop with citations and data mutations, all boundary crossings (including auth/tenant/correlation propagation), unhappy-path/idempotency findings, Mermaid sequence diagram, and `[unverified]` gaps are recorded in `<workspace>/traces/<business-operation>.md`.

## Output template

Write to `<workspace>/traces/<business-operation>.md`:

```markdown
---
type: Execution Trace
title: Execution Trace — Customer Places EUR Order (Saved Card)
description: End-to-end cited control flow, data mutations, boundary crossings, and retry risks for EUR order placement.
tags: [trace, execution-flow, payments, transactions, idempotency]
status: draft
generated:
  by: fde-skills/trace-the-flow
  at: "2026-03-14T14:10:00Z"
sources:
  - id: repo
    resource: "repo:payments-api@a3f9c1"
    title: Payments API Source
  - id: sys-map
    resource: /02-system-map.md
    title: System Map
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Hops 1–7 [confirmed] by reading source and running integration test; OrderPlaced downstream consumers [unverified]."
x-fde-owner: "team:payments-eng"
x-fde-skill: trace-the-flow
---

# Trace — Customer Places EUR Order (Saved Card)

## Executive Verdict
The happy path crosses 7 in-repo hops (verified locally via `OrderFlowIT` with clean `git status`) `[confirmed]`[^repo], and surfaces **two high-risk findings**: hop 4 retries `POST /reserve` 3× with **no idempotency key** (risk of double-reserving inventory on slow responses), and hop 7 publishes `OrderPlaced` **outside the DB transaction** (crash between commit and publish silently drops the event) `[confirmed]`[^repo].

## Sequence Diagram
```mermaid
sequenceDiagram
  participant C as Client
  participant F as AuthFilter
  participant S as OrderService
  participant Inv as inventory-service
  participant DB as payments-db
  participant K as Kafka (OrderPlaced)
  C->>F: POST /api/orders (JWT + X-Correlation-Id)
  F->>S: tenant_id & correlation_id set in MDC/ThreadLocal
  Note over S,DB: Transaction opens (OrderService:88)
  S->>Inv: POST /reserve (2s timeout, 3x retry, NO idempotency key)
  Inv-->>S: 200 OK (reservation_id)
  S->>DB: INSERT orders, order_lines
  Note over S,DB: Transaction commits (OrderService:132)
  S->>K: Publish OrderPlaced (OUTSIDE transaction; X-Correlation-Id header)
```

## Hop-by-Hop Sequence & Data Mutations
| # | Location | Action & Data Mutation | Boundary / Context Propagation | Confidence |
|---|---|---|---|---|
| 1 | `AuthFilter.java:34` | Validates JWT, resolves `tenant_id`, reads `X-Correlation-Id` into MDC | Ingress → App (ThreadLocal) | `[confirmed]`[^repo] |
| 2 | `OrderController.java:44` | Schema-validates payload, maps to `PlaceOrderCmd` | — | `[confirmed]`[^repo] |
| 3 | `OrderService.java:88` | `@Transactional` proxy opens JDBC transaction | **Transaction start** | `[confirmed]`[^repo] |
| 4 | `InventoryClient.java:22` | `POST /reserve` (mutates remote stock); forwards `X-Correlation-Id` & `X-Tenant-Id` | **Network** (2s timeout) | `[confirmed]`[^repo] |
| 5 | `OrderRepository.java:140` | `INSERT` into `orders` & `order_lines` scoped by `tenant_id` | Persistence write | `[confirmed]`[^repo] |
| 6 | `OrderService.java:132` | Commits DB transaction | **Transaction end** | `[confirmed]`[^repo] |
| 7 | `EventPublisher.java:19` | Publishes `OrderPlaced` (carries `tenant_id`, `correlation_id`) — outside tx | **Queue** (at-least-once) | `[confirmed]`[^repo] |
| 8 | External consumer | `OrderPlaced` subscribers outside `payments-api` | **Team / repo boundary** | `[unverified]` |

## Error, Timeout & Idempotency Analysis
| Hop | On Failure | Retry / Backoff | Idempotent? | Caller Sees |
|---|---|---|---|---|
| 4 | `InventoryTimeoutException` | 3×, 100ms fixed | **No** (`InventoryClient.java:29` sends no key) | HTTP 503 |
| 7 | `KafkaTimeoutException` | 2× async (MDC lost on worker thread!) | Consumer unknown `[unverified]` | HTTP 201 (order committed, event lost) |

## Gaps and unknowns
- Consumers of `OrderPlaced` and their idempotency guarantees are `[unverified]` — owner `team:fde-delivery` to inspect `finops-batch` once repo access clears.
- Variant excluded: new-card 3DS challenge flow (separate trace if needed).

## Related concepts
- System map: [02-system-map.md](/02-system-map.md)
- Next: `blast-radius`, `feasibility-probe`

[^repo]: `payments-api@a3f9c1` source inspection + local `OrderFlowIT` run (temporary logs removed; `git status` clean).
```

## Common traps

- **Bridging an indirection gap with a plausible guess** instead of consulting `references/following-indirection.md` or tagging `[unverified]`.
- **Tracing only the happy path**, missing transaction boundaries, or ignoring auth/tenant/correlation-ID loss across async threads.
- **Leaving temporary debug instrumentation in the working tree** or naming the file after a class instead of the business operation.
