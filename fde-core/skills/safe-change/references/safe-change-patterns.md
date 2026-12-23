# Safe Change Patterns

Reference patterns for Step 4–7 of `safe-change` when modifying live enterprise systems without downtime, version-skew outages, or unreviewable diffs.

## 1. Expand–Contract (Zero-Downtime Schema & Contract Changes)

Never rename, drop, or tighten a column or published API/event field in a single release while old application nodes are still running. Split into three independent deploys:

1. **Expand (Deploy 1):** Add the new nullable column / optional JSON field / new topic alongside the old one. Application writes **both** old and new shapes (dual-write) and still reads the old shape (or falls back when new is null). Completely reversible — rolling back Deploy 1 leaves the additive column harmless.
2. **Migrate & Switch Reads (Deploy 2):** Backfill historical rows in throttled batches (avoid long table locks — use `CREATE INDEX CONCURRENTLY`, `pt-online-schema-change`, or batched `UPDATE` with sleep). Switch reads to prefer the new field with fallback to old. Verify parity.
3. **Contract (Deploy 3, after rollback window closes):** Stop writing the old field and drop the legacy column/field in a later release once no running version or downstream consumer references it.

> **Lock check:** On large tables (>1M rows), verify whether `ALTER TABLE ... ADD COLUMN ... DEFAULT` or `NOT NULL` takes an `ACCESS EXCLUSIVE` / metadata lock in your exact DB engine version (`db-change-management` *(fde-data)*).

## 2. Rolling-Deploy Version Skew

During a Kubernetes rolling update, canary, or blue/green overlap, **Version N and Version N+1 run simultaneously** against the same database, Redis cache, and message broker.

Before merging, check all four skew directions:
- **N+1 writes → N reads:** Can the older binary safely deserialize rows, cache keys, or Kafka/SQS messages written by the new binary? (Check strict JSON deserializers, enum switches without default cases, and positional parsers.)
- **N writes → N+1 reads:** Does the new binary gracefully handle records lacking the new field (nulls, pre-migration rows)?
- **Shared caches:** Version cache keys (`v2:refund:<id>`) whenever the cached payload structure changes so old and new pods do not corrupt each other's reads.
- **Session / sticky state:** Confirm rollback mid-rollout leaves no half-migrated state that breaks Version N.

## 3. Lockfile & Formatter Hygiene

Reviewers trust diffs where every single changed line exists for the ticket's acceptance criteria.

- **No drive-by reformatting:** Disable format-on-save for untouched lines or run formatters strictly on changed hunks (`git clang-format`, targeted lint scopes). Reformatting whole files destroys `git blame` and hides bugs.
- **No accidental lockfile churn:** Do not run `npm install`, `poetry update`, or `go mod tidy` broadly unless adding an ADR-approved dependency. Verify `git diff --stat` contains zero unexpected `package-lock.json`, `pnpm-lock.yaml`, `Cargo.lock`, or `go.sum` diffs.
- **Separate pure refactors from behavior changes:** Keep mechanical extractions in Commit/PR 1 (zero behavior change, verifiable by reading) and new behavior in Commit/PR 2 (verifiable by tests and `git bisect`).

## 4. Dual-State Feature-Flag Testing

A feature flag doubles the production surface until removed: **flag OFF** is your instant rollback path and initial deploy state; **flag ON** is the new feature.

- **Test both states in CI:** Every flagged behavior must have automated tests asserting legacy behavior when `flag=false` **and** new behavior when `flag=true`.
- **Test mid-flight toggle off:** Confirm that disabling the flag after partial traffic leaves no orphaned records, broken reads, or poisoned caches.
- **Prevent permanent flags:** Record flag name, default state, **removal owner (role)**, and **target cleanup date** in `06b-change-log.md`. Never introduce a new flag library inside a feature diff — use the repo's existing mechanism.
