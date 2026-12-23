# Production Hardening Checklist (8+1 Planes)

Use this checklist during `prototype-to-production` to audit every prototype boundary systematically before scoping pilot vs full-scale engineering work. Mark each item `Pass`, `Pilot-Required`, `Scale-Required`, `N/A`, or `Unverified (needs inspection)`.

## Plane 1 — AuthN, AuthZ, and Tenancy

- [ ] **Identity verification:** Replace hardcoded user/tenant IDs or bypass flags with real customer IdP / SSO / service-account AuthN.
- [ ] **Object-level authorization:** Enforce tenant and role checks on every read, write, webhook, and background job (no implicit trust of UI state or client-supplied IDs).
- [ ] **Tenant isolation:** Confirm database queries, caches, object storage prefixes, and vector/search indexes filter strictly by authenticated tenant context.
- [ ] **Least privilege:** Separate runtime credentials from deploy/admin credentials; remove wildcard scopes used during prototyping.

## Plane 2 — Durable State, Concurrency, and Idempotency

- [ ] **Durable persistence:** Replace in-memory dicts, local SQLite/JSON files, or container-local state with durable, backed-up storage.
- [ ] **Concurrency control:** Prove behavior under simultaneous writes to the same entity (optimistic locking, DB unique constraints, or advisory locks).
- [ ] **Idempotency keys:** Ensure retried API requests, webhooks, and message deliveries produce at-most-once business side effects.
- [ ] **Partial-failure state machine:** Define explicit states for mid-flight interruption (e.g., `pending_external`, `reconcile_required`) instead of silent half-writes.

## Plane 3 — Retries, Backpressure, and Dead-Letter Queues (DLQ)

- [ ] **Bounded timeouts:** Set explicit connect and read timeouts on every outbound HTTP, DB, and model call (never rely on infinite client defaults).
- [ ] **Retry discipline:** Retry only transient errors (`429`, `502/503/504`, network resets) with exponential backoff + jitter; fail fast on `4xx` contract errors.
- [ ] **Backpressure & circuit breaking:** Cap queue depth, worker concurrency, and outbound QPS so an upstream slowdown cannot exhaust memory or starve sibling services.
- [ ] **DLQ & replay path:** Route poison messages to a dead-letter queue with correlation IDs, alerting, and a tested operator replay/skip procedure.

## Plane 4 — Privacy, Secrets, and Audit Trail

- [ ] **Secret management:** Move all API keys, DB passwords, and signing secrets out of `.env` files, source code, and logs into the approved secret store with rotation ownership.
- [ ] **PII & data minimization:** Strip or redact PII from logs, traces, error payloads, and telemetry; verify retention/deletion rules match customer policy.
- [ ] **Immutable audit log:** Record who triggered every state-changing or privileged action, what changed, timestamp, and correlation ID.
- [ ] **Dependency & license hygiene:** Pin versions, run vulnerability/license scans, and remove throwaway prototype packages.

## Plane 5 — Scale, Performance, and Cost Quotas

- [ ] **Peak vs average sizing:** Verify latency and throughput against peak burst shape (not just daily average) and realistic dataset cardinality.
- [ ] **Hard quotas & rate limits:** Enforce per-tenant rate limits, payload size caps, pagination bounds, and compute/token spend ceilings.
- [ ] **Storage & growth bounds:** Confirm log retention, table indexing, cache eviction, and archival prevent unbounded disk or billing growth.

## Plane 6 — Observability and SLOs

- [ ] **Structured logs + correlation IDs:** Emit structured logs with request/job/tenant IDs across synchronous and async boundaries.
- [ ] **Golden metrics:** Instrument latency percentiles (p50/p95/p99), throughput, error rate by class, queue lag, and saturation.
- [ ] **Actionable alerts:** Tie alerts to customer-visible SLOs and dead-letter growth — avoid noisy non-actionable prototype prints.
- [ ] **Health & readiness probes:** Separate liveness from dependency readiness so orchestrators route traffic cleanly during starts/degradations.

## Plane 7 — CI/CD, IaC, and Rollback

- [ ] **Reproducible build & tests:** Run deterministic unit, contract, and concurrency/integration tests in CI against pinned dependencies.
- [ ] **Infrastructure as Code:** Capture infra, IAM, queues, and environment variables declaratively — zero manual console-only snowflake config.
- [ ] **Safe rollout & rollback:** Support feature-flagged/canary rollout and a tested rollback path (including backward-compatible DB schema migrations).
- [ ] **Environment parity:** Separate dev, staging, and prod credentials, data stores, and outbound endpoints completely.

## Plane 8 — Support, Operations, and Runbooks

- [ ] **Named operational owner:** Assign on-call / business-hours support owner, escalation path, and response SLA before pilot launch.
- [ ] **Operator runbooks:** Document top failure modes, symptom → diagnosis → mitigation steps, DLQ replay, and kill-switch / manual fallback procedure.
- [ ] **Backup & recovery:** Verify RPO/RTO expectations and test restoring state or re-driving missed events.

## Plane +1 — AI / LLM Plane *(apply whenever models, prompts, retrieval, or agents are in scope)*

- [ ] **Offline & regression evaluation:** Replace ad-hoc prompt checks with a versioned eval dataset (including hard/adversarial/abstention cases) and minimum pass thresholds.
- [ ] **Version pinning:** Pin model snapshots, prompt templates, embedding models, and retrieval index schemas; treat prompt/model changes as versioned releases.
- [ ] **Grounding & output validation:** Enforce structured schema validation, citation/grounding checks, and explicit abstention when confidence or evidence is insufficient.
- [ ] **Action safety & human fallback:** Gate irreversible or high-impact tool actions behind deterministic checks or human-in-the-loop approval; verify graceful fallback when the model API degrades.
- [ ] **AI economics & latency bounds:** Enforce per-request token limits, tool-call step caps, caching, and daily spend circuit breakers.
- [ ] **Guardrails & data governance:** Confirm zero-data-retention / customer-approved model endpoints, prompt-injection defenses, and PII redaction before external inference.
