---
name: blast-radius
description: "Produce a six-ring blast-radius analysis covering direct callers, type/serialization ripples, published contracts, cross-repo consumers, shared data/cache skew, and operational coupling, ending with a risk rating and concrete verification list. Use before non-trivial or shared-code changes, schema edits, or when asked 'what breaks if we touch this'. Not for tracing how a flow works (trace-the-flow) or final release go/no-go decisions (release-readiness)."
---

# Blast radius

Establishing what a change can break, before it breaks it.

## Why this exists

Incidents rarely come from changes that looked dangerous. They come from one-line additions to a shared DTO, an extra response field, or an "obviously safe" nullable column whose twenty-three downstream consumers nobody enumerated. An FDE lacks five years of tribal flinch-instinct; systematic enumeration is the substitute, and produces a checkable consumer list for `verification-plan` and `release-readiness`.

## When this applies / when it doesn't

**Applies:** Any non-local change; modifying shared libraries, published contracts, or schemas; "what breaks if we touch this?"; supplying the consumer list for `release-readiness`.
**Does not apply:** Private method with one caller and solid tests; net-new unreferenced code; understanding how a path executes (`trace-the-flow`).
**Fast-path / Timeboxed mode (30 min):** For urgent or narrow changes, run Ring 1 (`git grep -l`), Ring 3 contract check, and Ring 5 schema/cache-skew check; explicitly mark unchecked outer rings (4, 6) `[unverified]` — unknown consumers still force a **Critical** rating.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Detect active languages and manifests via `../_shared/stack-detection.md`.

- `<workspace>/02-system-map.md` — integration surface and module boundaries
- `<workspace>/04-feasibility.md` — target change sites

## Procedure

Work outward ring by ring; outer rings are where incidents hide.

### Ring 1 — Direct callers (in-repo)

Count before reading (see `context-strategy`), using `git grep` to avoid scanning `.git`, `node_modules`, or build outputs:

```bash
git grep -l "<SymbolName>" -- "*.<ext>" | wc -l
git grep -n "<SymbolName>" -- "*.<ext>" | head -40
```

Stop reading Ring 1 hits after ~40; record the count, sample the rest, and move outward. **Grep is necessary and not sufficient:** it misses reflection, DI, dynamic dispatch, and string-built SQL. Where those exist — see `../trace-the-flow/references/following-indirection.md` — tag "no other callers" `[inferred]` and state what grep could not see.

### Ring 2 — Interface, type, and serialization ripple

Follow changed types through DTOs, mappers, serializers, interfaces, and test builders. Pay special attention to **serialization surfaces**: a field added to a serialized type leaks into HTTP responses, Redis/Memcached entries, persisted JSON documents, event payloads, and structured logs.

### Ring 3 — Published contracts

Locate every schema or contract file with a pruned search:

```bash
find . \( -name .git -o -name node_modules -o -name vendor -o -name .venv -o -name target -o -name dist -o -name build \) -prune -o \
  -type f \( -name "*.proto" -o -name "openapi*.y*ml" -o -name "swagger*.json" -o -name "*asyncapi*.y*ml" \
  -o -name "*.avsc" -o -name "*schema*.json" -o -name "*.thrift" -o -name "*.graphql" -o -name "*.wsdl" \) -print | head -30
```

Check consumers (internal, external partners, unforceable mobile clients), versioning strategy, and wire compatibility:

| Contract format | Usually safe | Frequently breaking |
|---|---|---|
| **OpenAPI / JSON** | Optional response field (if parsers ignore unknowns) | Renaming/removing fields; new required request field; strict `additionalProperties: false` |
| **Protobuf / Thrift** | New optional field with unused tag number | Reusing/changing tag numbers; changing scalar type; changing `optional`/`repeated` |
| **Avro / JSON Schema** | New field *with default* (backward/forward rules checked) | Missing default; narrowing union/enum; changing field order for positional readers |
| **GraphQL** | Nullable output field; optional input arg with default | Non-null output -> nullable; adding required arg; removing enum value |

### Ring 4 — Cross-repository consumers

Cheapest checks first: org-wide code search -> service catalogue / dependency graph -> artifact registry downstream dependents -> local package cache -> ask owners from `02b-ownership.md` or `knowledge-interview`. If you cannot check Ring 4, **say `not checked` `[unverified]` prominently** — never write "no cross-repo consumers found" when you could not look.

### Ring 5 — Shared data, caches, and rolling-deploy skew

- **Shared DB objects:** Reports, ETL/warehouse syncs, partner extracts, triggers, materialized views, positional CSV/SQL parsers. Large-table locks belong in `db-change-management` *(fde-data; if unavailable, tag lock risk `[unverified]`)*.
- **Rolling-deploy skew & shared cache deserialization:** During a rolling deploy or rollback, version `N` and version `N+1` run concurrently against the **same DB rows, queues, and Redis/Memcached keys**. Check whether old pods crash deserializing new payloads (strict JSON/Java serialization, changed enum, new cache key version needed) or whether new pods misread old in-flight messages.

### Ring 6 — Behavioral and operational coupling

Check latency/ordering assumptions, message/row volume amplification, retry idempotency, untested feature-flag combinations, alert/dashboard queries tied to log/metric field names, and out-of-band environment config.

### 7. Rate risk, list verifications, and stop

| Rating | Criteria |
|---|---|
| **Low** | Local, well covered, quickly reversible, zero unknown consumers |
| **Medium** | Multiple internal consumers, all identified, testable, skew-safe |
| **High** | Published contract, cross-team consumers, shared DB/cache skew risk |
| **Critical** | External/uncoordinatable consumers, irreversible data change, or **unidentified consumers** |

**Unknown consumers = Critical, never Low.** List the exact verification required for each ring (feeds `verification-plan` and `release-readiness`).

**Stop** when all 6 rings have a status (including explicit `not checked` / `[unverified]`), the risk rating is justified, rolling-deploy/cache skew is assessed, and the ring-by-ring verification list is recorded.

## Output template

Write to `<workspace>/06-blast-radius-<change>.md`:

````markdown
---
type: Blast Radius
title: Blast radius — <change>
description: Six-ring impact analysis, rolling-deploy skew check, risk rating, and verification list for <change>.
tags: [blast-radius, risk, contracts]
status: draft
generated:
  by: fde-skills/blast-radius
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: sysmap
    resource: ./02-system-map.md
    title: System map
  - id: feas
    resource: ./04-feasibility.md
    title: Feasibility probe
  - id: grep-r1
    resource: "git grep -l RefundResponse -- '*.java' (12 files)"
    title: Ring 1 caller scan
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Rings 1-3, 5-6 confirmed in-repo; Ring 4 cross-repo consumers unverified (no org search access)"
x-fde-owner: "team:payments-eng"
x-fde-skill: blast-radius
---

# Blast radius — <change>

## Executive verdict
Rating: **Critical** `[confirmed]`[^feas]. Adding `currency` to `RefundResponse` and `refunds` is additive in-repo, but Ring 4 cross-repo consumers are `[unverified]` and the nightly warehouse sync reads `refunds` directly `[confirmed]`[^sysmap]. Rating drops to **High** once org code search and FinOps schema tolerance are verified.

## Impact map

```mermaid
flowchart LR
  C["Change: RefundService + RefundResponse"] --> R1["Ring 1: 12 in-repo callers (confirmed)"]
  C --> R2["Ring 2: 4 DTOs, Redis cache key v1 (confirmed)"]
  R2 --> R3["Ring 3: openapi.yml v2 (confirmed)"]
  R3 --> R4["Ring 4: Cross-repo consumers (UNVERIFIED)"]
  C --> R5["Ring 5: refunds table 40M rows + warehouse sync (confirmed)"]
  C --> R6["Ring 6: refund.processed metric + rolling skew (confirmed)"]
```

## Ring summary
| Ring | Finding | Confidence | Evidence / Notes |
|---|---|---|---|
| 1 Direct callers | 12 in-repo files | `[confirmed]`[^grep-r1] | Dynamic DI handlers not caught by grep `[inferred]` |
| 2 Type & serialization | 4 DTOs, 2 mappers, Redis `refund:{id}` | `[confirmed]` | Bump cache prefix to `refund:v2:{id}` to prevent N/N+1 skew |
| 3 Published contracts | `api/openapi.yml` (`RefundResponse`) | `[confirmed]` | Optional field; verify consumers do not enforce `additionalProperties: false` |
| 4 Cross-repo consumers | **Not checked** | `[unverified]` | Org code search pending (`00b-access.md`) |
| 5 Shared data & skew | `refunds` (40M rows); nightly ETL | `[confirmed]`[^sysmap] | Nullable column additive; verify ETL is non-positional |
| 6 Operational & flags | Metric `refund.processed` unchanged | `[confirmed]` | Flag `refund-currency` defaults OFF; rolling deploy safe once cache key bumped |

## Consumers
| Consumer | Type | Owner | Impact | Coordinated? |
|---|---|---|---|---|
| `billing-web` | Internal service | Checkout Team (`team:checkout`) | Additive optional field | Notified 2026-03-12 |
| Nightly warehouse sync | Shared DB reader | FinOps Data (`team:finops-data`) | Reads `refunds` directly | **Not yet contacted** |

## Required verifications
| # | Ring | Verification | Method |
|---|---|---|---|
| 1 | 1-2 | 12 callers + N/N+1 Redis cache deserialization pass | Full test suite + mixed-version serialization test |
| 2 | 3 | Contract diff is backward-compatible | OpenAPI diff + strict-parser check |
| 3 | 4-5 | Enumerate external consumers; confirm ETL tolerates new column | Org code search + staging ETL dry-run |

## Mitigations
- Gate behavior behind `refund-currency` (default OFF); bump Redis cache key namespace (`v2`) before rollout.

## Gaps and unknowns
- Cross-repo consumers of `RefundResponse` are `[unverified]` — owner: Platform Lead (`team:platform`) to grant org search.
- Whether `refunds` migration takes an `ACCESS EXCLUSIVE` lock on 40M rows is `[unverified]` — verify via `db-change-management`.

## Related concepts
- [System map](./02-system-map.md)
- [Feasibility probe](./04-feasibility.md)
- [Verification plan](./07-verification.md)
````

## Common traps

- **Writing "no consumers found" when you mean "not checked"** — always mark unchecked Ring 4 `[unverified]` and Critical.
- **Ignoring N/N+1 rolling-deploy and shared cache deserialization skew** — a single poisoned Redis entry can crash-loop old pods during rollback.
- **Assuming additive is always safe** against positional CSV/SQL parsers, strict JSON validators, or Avro schemas without defaults.
