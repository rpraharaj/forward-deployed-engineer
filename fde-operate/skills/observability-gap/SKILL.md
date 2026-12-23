---
name: observability-gap
description: "Close missing logs, metrics, traces, SLIs/SLOs, and alerts so failures are detectable and cheaper to diagnose while enforcing metric cardinality and PII safety. Use after an incident where diagnosis stalled, before shipping a change whose failure would be silent, or when alerts lack actionable signals. Not for active outage containment (incident-triage), post-release rollout monitoring (post-deploy-watch), or formal postmortems and customer RFOs (post-incident-review)."
---

# Observability gap

Making the next incident cheaper to detect and diagnose than this one.

## Why this exists

After an incident everyone discusses the trigger; almost nobody fixes **why it took forty minutes to detect and diagnose**. That diagnosis friction recurs across every future outage in the same subsystem, while the original bug happens once.

Prospectively, the highest-leverage question before shipping is whether a change's failure would be **silent**. A loud failure pages on-call; a silent failure corrupts data or drops work until a customer or month-end reconciliation discovers it.

## When this applies

- After an incident where detection or diagnosis stalled (or CAPA items from `post-incident-review`)
- Before shipping any change whose failure or data corruption would be silent
- Alerts fire without actionable runbooks, or existing dashboards/monitors have rotted
- `nfr-baseline` *(if `fde-core` is installed)* flagged a silent-failure or SLO gap

## When it doesn't

- During an active outage — stabilize first with `incident-triage` *(if `fde-core` is installed)*
- Executing the post-release rollout watch window — use `post-deploy-watch`
- Writing the blameless postmortem timeline and customer RFO — use `post-incident-review`
- Adding noisy telemetry nobody will act on

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- **Post-incident mode:** `<workspace>/incidents/*.md` (especially "what made this hard" or CAPA detection gaps), if available
- **Pre-release mode:** proposed change/spec and `<workspace>/03b-nfrs.md` *(optional; draft targets are enough—never invent an incident)*

## Procedure

### 1. Anchor in real diagnosis friction or explicit pre-release failure modes

Pick the mode first:
- **Post-incident:** walk the real incident timeline and mark every minute spent guessing, waiting, or SSHing into hosts. Each stall is a gap with a measured cost.
- **Pre-release:** list the changed operation, its downstream/async dependencies, and plausible silent-failure or corruption modes; tag them `[inferred]` until exercised.

### 2. Ask the four diagnostic questions

For each failure mode:
1. **Would we know it broke?** Automated detection vs customer ticket.
2. **Would we know *what* broke?** Per-dependency isolation vs aggregate error blob.
3. **Could we identify affected requests, users, or tenants?** Without violating cardinality limits (see Step 4).
4. **Could we follow one request end to end?** W3C Trace Context (`traceparent`/`tracestate`) or correlation ID across HTTP, async queues, workers, and batch jobs.

### 3. Target silent failures, async queues, and absence detection

Loud crashes are usually monitored; silent failures are the lethal ones:
- **Absence detection:** scheduled/batch jobs that never ran emit zero errors. Alert on *missing completion heartbeat* by deadline.
- **Async/queue observability:** propagate **W3C Trace Context / OpenTelemetry headers** across queue messages; alert on **oldest-message age / consumer lag** (not raw queue depth alone—a deep, fast-draining queue is healthy while a shallow stuck queue is an outage) and **DLQ non-zero / DLQ inflow alerts** so poisoned messages never disappear silently.
- **Correctness invariants:** reconciliation count/sum parity assertions when wrong data can be written with HTTP 200.

### 4. Enforce Metric Cardinality, Cost, and PII/Secret Safety Guardrails

Before adding a single line of telemetry, enforce these non-negotiable safety rules:

- **Metric cardinality guardrail:** **NEVER** attach unbounded labels (`user_id`, `request_id`, `order_id`, `trace_id`, raw URLs, or high-cardinality `tenant_id` in large multi-tenant systems) to Prometheus/time-series metrics. Unbounded labels cause series explosion, collector OOMs, and runaway observability bills.
  - **Metrics:** bounded, low-cardinality dimensions only (`service`, `dep`, `status_class`, `op`, `tenant_tier`).
  - **Structured logs & trace spans:** put high-cardinality IDs (`tenant_id`, `user_id`, `order_id`, `trace_id`) here for exact lookup.
- **PII & secret scrubbing:** strip or hash tokens, auth headers, card numbers, SSNs, and raw payloads at emission before logs/spans leave the process (cross-check `security-compliance-check` if `fde-core` is installed).

### 5. Design SLIs/SLOs and multi-window burn-rate alerts

Prefer fewer, higher-signal alerts tied to user-visible SLIs (availability, latency, freshness, correctness):
- **Fast burn → page** (e.g., >2% of 30-day error budget consumed in 1h, confirmed on a 5m short window): wakes on-call with a linked runbook.
- **Slow burn → ticket** (e.g., >5% of budget consumed over 6h–24h): routes to team queue during business hours.
- **Actionability test:** every alert must name owner (`team:<role>`), runbook action, and consequence of ignoring it. If ignoring it has no immediate consequence, make it a dashboard or ticket, never a page.

### 6. Audit existing monitoring and ship a small verified change

Check existing alerts/dashboards for dead metrics after refactors, broken log-format regexes, unreachable thresholds, or routing to disbanded teams. **Verify at least one new or repaired alert actually fires** in a lower environment (synthetic error/DLQ injection).

Ship the targeted PR now (a few metrics, structured log fields, trace propagation, and tested alerts). Record multi-quarter platform gaps (e.g., no tracing backend) separately for handover.

**Stop** when the highest-cost detection gaps are closed (or drafted with cardinality/PII checks and alert verification plan), broken adjacent monitors are audited, and `<workspace>/07c-observability.md` is written. Do not expand into an org-wide observability re-platforming.

## Output

Write `<workspace>/07c-observability.md` (`type: Verification Record`) and link from any triggering incident record:

````markdown
---
type: Verification Record
title: Observability Gaps — Refund & Settlement Pipeline
description: Detection gaps, cardinality-safe telemetry additions, SLI/SLO burn-rate alerts, and async trace propagation for refunds.
tags: [observability, sli-slo, alerting, telemetry]
status: draft
generated:
  by: fde-skills/observability-gap
  at: "2026-04-12T14:00:00Z"
sources:
  - id: inc-0410
    resource: "/incidents/2026-04-10-refund-stall.md"
    title: "Refund queue stall incident record"
  - id: nfrs
    resource: "/03b-nfrs.md"
    title: "Service NFR and SLO baseline"
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-svc@c81a4f0
x-fde-confidence: "Stall timings and broken alerts [confirmed] from incident logs; burn-rate thresholds [inferred] from 30d traffic baseline."
x-fde-owner: "team:payments-sre"
x-fde-skill: observability-gap
---

# Observability Gaps — Refund & Settlement Pipeline

**Executive verdict:** Incident diagnosis stalled for **33 minutes** `[confirmed]`[^inc-0410] because refund worker failures silently entered a dead-letter queue without trace context or lag alerts. Adding W3C trace propagation, oldest-message-age/DLQ alerts, and cardinality-safe structured logs closes all three blind spots without expanding metric series cost.

```mermaid
flowchart LR
  API["Refund API"] -- "W3C traceparent" --> Q["Refund Queue"]
  Q -- "Metric: oldest_msg_age_sec" --> Worker["Refund Worker"]
  Worker -- "Poison / >3 retries" --> DLQ["Refund DLQ"]
  DLQ -- "Alert: dlq_inflow > 0 (Page)" --> OnCall["team:payments-sre"]
  Worker -- "Structured Log: tenant_id, order_id (scrubbed)" --> Logs["Log Store"]
```

## Diagnosis stalls & silent failures
| # | Gap / Silent Failure | Observed Cost / Risk | Telemetry Added | Placement & Cardinality Check |
|---|---|---|---|---|
| 1 | Worker silently dead-lettering EUR refunds | 18 min blind `[confirmed]`[^inc-0410] | `refund_dlq_messages_total{reason}` + alert | Metric: bounded `reason` (5 values) |
| 2 | Stuck consumer masked by low queue depth | 10 min `[confirmed]`[^inc-0410] | `refund_queue_oldest_age_seconds` | Metric: bounded `queue` label |
| 3 | Could not isolate affected tenants/orders | 5 min `[confirmed]`[^inc-0410] | Structured log + OTel span `tenant_id`, `order_id` | **Log/Span only** (never Prometheus label); PII scrubbed |
| 4 | Nightly settlement job silently skipped | Unbounded `[inferred]`[^nfrs] | Absence alert: no completion by 06:00 UTC | Metric heartbeat + ticket/page |

## SLI/SLO & multi-window burn-rate alerts
| SLI | SLO (30d) | Fast Burn (Page) | Slow Burn (Ticket) | Owner & Runbook |
|---|---|---|---|---|
| Refund completion success | 99.9% | 14.4× burn (1h / 5m) | 3× burn (6h / 30m) | `team:payments-sre` (`/runbooks/deploy-refunds.md`) |
| Async processing freshness | 99% < 120s | `oldest_age > 300s` for 10m | `oldest_age > 120s` for 30m | `team:payments-sre` |

## Existing monitoring audited
| Monitor | Defect Found | Action | Fired in Staging? |
|---|---|---|---|
| `payment_failures` | Routed to disbanded Slack channel `[confirmed]` | Rerouted to `team:payments-sre` | ✅ synthetic 500 |
| `queue_depth` panel | Metric renamed in 2025 refactor `[confirmed]` | Replaced with `oldest_age` | ✅ synthetic delay |

## Gaps and unknowns
- Organization-wide OTel collector sampling rate for >1k RPS spikes is `[unverified]` — owner: `team:platform-observability`.

## Related concepts
- [NFR baseline](/03b-nfrs.md)
- [Post-deploy watch](/runbooks/deploy-refunds.md)
- [Post-incident review](/incidents/2026-04-10-refund-stall-postmortem.md)
````

## Common traps

- **Putting `user_id`, `order_id`, or unbounded `tenant_id` on Prometheus metrics.** Causes cardinality explosions and billing/OOM outages; keep high-cardinality IDs on structured logs and trace spans.
- **Logging raw payloads without scrubbing.** Leaks PII, tokens, or card data into shared log stores.
- **Monitoring raw queue depth instead of oldest-message age and DLQ inflow.** A shallow stuck queue looks "quiet" while customer work silently dies.
- **Paging on slow burns or unactionable thresholds.** Trains on-call to mute alerts; separate fast-burn pages from slow-burn tickets.
- **Shipping unverified alerts.** Always trigger the alert synthetically in staging to prove the query, threshold, and routing actually work.
