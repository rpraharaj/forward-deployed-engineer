---
name: repo-recon
description: "Build a breadth-first system map (02-system-map.md) and reusable working guide for an unfamiliar codebase — entry points, module boundaries, data/integrations, churn hotspots, test topology, config, and landmines. Use when dropped into an unknown repo or before estimating or changing code. Not for tiny repos (<50–100 files), single-flow depth (trace-the-flow), or implementing changes (safe-change)."
---

# Repo recon

The first structured breadth-first pass over an unfamiliar system.

## Why this exists

Dropped into an unfamiliar codebase, the instinct is to read one file deeply and lose two hours while remaining unable to answer basic architecture questions. This skill trades depth for coverage: *where things live*, *what talks to what*, and *what you would be scared to touch*. Depth belongs to `trace-the-flow` once you know where the work lands.

## When this applies / when it doesn't

Use on any unfamiliar codebase you will work in for more than a day, before estimating/designing/changing code, or when inheriting a system whose authors have left.

Skip when a current system map and working guide already exist, when you need one greppable fact, when the repo is small enough to read outright (**under ~50–100 files**), or when you need deep single-path control flow (`trace-the-flow`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/00-engagement.md` — scopes what you are looking for
- `<workspace>/00c-context.md` / `01-environment.md` *(optional)* — budget and build state
- Read `../_shared/stack-detection.md` before Step 2, including **Searching after detection**
- Read `../_shared/agent-context.md` before Step 11 (working guide placement)
- Over ~5,000 files, run `context-strategy` first to bound your working set

## Procedure

Ordered cheapest to most expensive. **Read Step 10's Stop test before starting.**

### 1. Shape

For unversioned projects, inventory approved files directly (excluding `.agents/` and `.fde/`), skip git commands, and record `"no repository yet"`. Never substitute a parent checkout.

```bash
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' | wc -l
# Extension tally handling extensionless files and folding case
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' \
  | awk -F/ '{f=$NF; ext=(match(f,/\.[^.]+$/)>1 ? tolower(substr(f,RSTART+1)) : "(no-ext)"); c[ext]++} END {for (e in c) printf "%7d %s\n", c[e], e}' \
  | sort -rn | head -20
ls -a
find . \( -name .git -o -name node_modules -o -name vendor -o -name target -o -name dist \) -prune -o -maxdepth 2 -type d -print | sort
git log -1 --format="%ad %an" --date=short
git log --oneline --since="6 months ago" | wc -l
```

### 2. Stack & CI ground truth

Follow `../_shared/stack-detection.md`. Record every stack and root; state which subtree you are scoping to. Read the CI pipeline config now — it is ground truth for real build/test commands, pinned versions, service dependencies, and deploy targets (READMEs rot).

### 3. Entry points

Read `references/entry-points-by-stack.md` **before searching**. Check its three pre-flight questions first: (a) are the files **generated** rather than authored, (b) are entry points **declared** in XML/YAML/JCL/CSD/DB tables rather than code, and (c) does the codebase wrap framework primitives in **house abstractions**? Establish all deployment shapes present (service, SPA/SSR, CLI, library, batch/data/ML, event consumer, serverless), run only matching stack patterns, then run the stack-independent sweep. If a 1,000-file codebase appears to have two entry points, your search is wrong — say so and re-search.

### 4. Boundaries and layering

```bash
find . \( -name .git -o -name node_modules -o -name vendor -o -name target -o -name dist \) -prune -o -maxdepth 3 -type d -print | sort
```

Never assume `src/` or grep `^(import |using |from )` blindly — use the module-reference form for the detected stack in `references/entry-points-by-stack.md`, and flag layering inversions (e.g., `domain` importing `web`).

### 5. Persistence and integration surface

```bash
find . \( -name .git -o -name node_modules -o -name vendor -o -name target -o -name dist \) -prune \
  -o \( -path "*migration*" -o -iname "*schema*" -o -iname "*.sql" -o -iname "*.ddl" -o -iname "*.dbd" -o -iname "*.csd" \) -print | head -30

# Prefer git grep with case-folded pathspecs (skips ignored/vendor dirs automatically)
git grep -n -E "https?://[a-zA-Z0-9.-]+" -- '*.yml' '*.yaml' '*.YML' '*.YAML' '*.properties' '*.json' \
  | grep -vE "schema|xmlns|w3\.org|localhost" | head -30
git grep -n -i -E "topic|queue|exchange|sqs|servicebus|pubsub" -- '*.yml' '*.yaml' "*.$EXT" | head -30
```

Read `docker-compose.yml` if present — it often names every DB, cache, broker, and stubbed downstream in one file.

### 6. Churn hotspots

```bash
git log --format= --name-only --no-renames --since="12 months ago" 2>/dev/null \
  | grep -v '^$' \
  | grep -vE '(^|/)(CHANGELOG(\.md)?|Cargo\.lock|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|go\.sum|poetry\.lock|Gemfile\.lock)$' \
  | grep -vE '(^|/)(Cargo\.toml|pom\.xml|package\.json|build\.gradle(\.kts)?|pyproject\.toml|go\.mod)$' \
  | sort | uniq -c | sort -rn | head -25
```

Exclude generated trees discovered in Step 3. On shallow clones, skip churn and tag `[unverified]`.

### 7. Test topology

Check filenames first (portable across every language), then stack-specific assertions only if needed:

```bash
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' | grep -cE '(^|/)(test|spec)s?/'
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' | grep -cE '_test\.|_spec\.|/test_|^test/'
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' | grep -iE 'test|spec' \
  | sed 's|/[^/]*$||' | sort | uniq -c | sort -rn | head -15
```

Watch for snapshot/fixture directories masquerading as tests. Establish whether tests cover the target change area and whether CI gates merges.

### 8. Config surface

```bash
find . \( -name .git -o -name node_modules -o -name vendor -o -name target -o -name dist \) -prune \
  -o \( -name "*.properties" -o -name "application*.y*ml" -o -name "appsettings*.json" -o -name ".env*" -o -path "*/config/*" \) -print | head -25
```

Record **locations only**, never secret values (`../_shared/workspace-conventions.md`).

### 9. Landmines

```bash
git grep -n -i -E "TODO|FIXME|HACK|XXX|WORKAROUND|DO NOT" -- "*.$EXT" | wc -l
git grep -l -i -E "generated by|do not edit" -- "*.$EXT" | wc -l
git grep -n -i -E "HACK|DO NOT|CAREFUL|WARNING" -- "*.$EXT" | head -25
```

Flag generated trees, `legacy`/`v1` paths still live, arbitrary retry/timeout constants, and incident-fix comments (trace their origin via `git-archaeology` later).

### 10. Stop — the five-question test

**Stop** once you can answer all five without looking anything up — or explicitly record any unanswerable one as an `[unverified]` gap with its resolution owner:
1. Where does a request/job enter this system?
2. Where does its data live?
3. What external systems does it talk to?
4. Where would the requested change land?
5. What would you be scared to touch, and why?

### 11. Write both artifacts

Write `<workspace>/02-system-map.md` (engagement record) and update the reusable working guide per `../_shared/agent-context.md` (preserve existing project instructions; otherwise write `<workspace>/repo-guide.md`).

## Output template

Write to `<workspace>/02-system-map.md`:

```markdown
---
type: System Map
title: System Map — Payments Core (payments-api)
description: Breadth-first architecture, entry-point, persistence, integration, test, and landmine map for payments-api.
tags: [system-map, architecture, recon, payments]
status: draft
generated:
  by: fde-skills/repo-recon
  at: "2026-03-14T09:45:00Z"
sources:
  - id: repo
    resource: "repo:payments-api@a3f9c1"
    title: Payments API Repository
  - id: ci
    resource: "repo:payments-api/.github/workflows/ci.yml"
    title: CI Pipeline Definition
  - id: charter
    resource: /00-engagement.md
    title: Engagement Charter
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "In-repo routes, schema, tests, and churn [confirmed]; external OrderPlaced consumers [unverified] pending finops-batch access."
x-fde-owner: "team:fde-delivery"
x-fde-skill: repo-recon
---

# System Map — Payments Core (`payments-api`)

## Executive Verdict
`payments-api` is a 412-file Java 17 / Spring Boot 3.2 service handling checkout and refund orchestration against PostgreSQL and Kafka (`128` commits / 6mo; CI gates merge) `[confirmed]`[^repo][^ci]. Refund changes land in `services/billing/RefundService.java`, which is well unit-tested, while the highest-risk surface is the unmonitored nightly `ReconJob` and an unverified external consumer of `OrderPlaced`.

## Scope & At a Glance
- **Scope:** `services/billing`, `services/fx-adapter`, `jobs/reconciliation` (excludes `legacy-admin-ui/`).
- **Shape & Stack:** REST API + Kafka consumer/producer + scheduled batch; Java 17, Gradle 8.6, PostgreSQL 15 `[confirmed]`[^ci].
- **Working guide:** `/repo-guide.md`.

## System Topology
```mermaid
flowchart LR
  Client["Billing Web / API Callers"] -->|HTTPS REST| API["payments-api (Spring Boot)"]
  Cron["02:00 UTC Scheduler"] --> Recon["ReconJob"]
  API -->|JDBC| DB[("payments-db (PostgreSQL)")]
  Recon -->|JDBC shared pool| DB
  API -->|HTTPS| FX["External FX Gateway"]
  API -->|Kafka| Topic[["Topic: OrderPlaced"]]
  Topic -.->|"[unverified]"| Ext["finops-batch (external repo)"]
```

## Entry Points, Data & Integrations
| Kind | Entry / Store / System | Location / Handler | Confidence |
|---|---|---|---|
| HTTP | `POST /api/orders`, `POST /api/refunds` | `OrderController.java:44`, `RefundController.java:29` | `[confirmed]`[^repo] |
| Scheduled | Nightly 02:00 UTC recon | `ReconJob.java:19` (`@Scheduled` cron in `application.yml:82`) | `[confirmed]`[^repo] |
| Event (in/out) | In: `payments.settled` / Out: `OrderPlaced` | `SettlementListener.java:31` / `EventPublisher.java:19` | `[confirmed]`[^repo] |
| Persistence | `payments-db` (`orders`, `refunds`) | `db/migration/V1..V218.sql` (Flyway) | `[confirmed]`[^repo] |
| External | FX Gateway (`https://fx.internal/v2`) | `FxClient.java:22`, config `application-prod.yml:14` | `[confirmed]`[^repo] |

## Test Topology, Churn & Landmines
- **Tests:** 184 unit + 22 Testcontainers integration tests (`./gradlew test`, ~3m 10s, gates PR merge) `[confirmed]`[^ci]; `jobs/reconciliation` has 0 tests `[confirmed]`.
- **Top churn (12mo, manifests/locks filtered):** `RefundService.java` (29 commits), `OrderService.java` (24), `FxClient.java` (18).
- **Landmines:** `FxClient.java:31` has no socket timeout `[confirmed]`; `EventPublisher.java:19` publishes outside DB transaction `[confirmed]`; `ReconJob.java:19` carries `// DO NOT PARALLELIZE — shares primary pool` `[confirmed]`.

## The Five Questions
1. **Entry:** REST controllers (`OrderController`, `RefundController`), Kafka `SettlementListener`, and `ReconJob` `[confirmed]`.
2. **Data:** PostgreSQL `payments-db` via Flyway migrations (`V1..V218`) `[confirmed]`.
3. **External:** External FX Gateway (HTTPS) and Kafka topics (`payments.settled`, `OrderPlaced`) `[confirmed]`.
4. **Landing zone:** `services/billing/RefundService.java` + Flyway `V219` migration `[confirmed]`.
5. **Scary to touch:** `jobs/reconciliation` (0 tests, orphaned) and `OrderPlaced` event schema (external consumers unknown) `[confirmed]`.

## Gaps and unknowns
- Consumers of `OrderPlaced` outside `payments-api` are `[unverified]` — owner `team:fde-delivery` to confirm via `knowledge-interview` with `team:platform` and access ticket for `finops-batch`.
- Production secrets/vault keys are referenced in `application-prod.yml` only; actual key rotation policy `[unverified]` — owner `team:platform-sre`.

## Related concepts
- Charter: [00-engagement.md](/00-engagement.md)
- Next: `ownership-map`, `trace-the-flow`, `feasibility-probe`

[^repo]: `payments-api@a3f9c1` inventory and `git grep` sweep.
[^ci]: `payments-api/.github/workflows/ci.yml` build, test, and merge-gate definition.
```

## Common traps

- **Depth-first drift** (opening one file for an hour) or mapping an entire 50,000-file monorepo instead of scoping.
- **Trusting READMEs over CI config**, or skipping non-HTTP entry points (batch, queues, GraphQL, gRPC, data pipelines).
- **Silent omissions** — every unreachable component must appear in `## Gaps and unknowns`.
