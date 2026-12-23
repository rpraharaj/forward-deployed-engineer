# NFR Validation Methods

Use this reference alongside `nfr-validation` when standard short load tests or basic failure checks do not cover the declared requirements in `03b-nfrs.md`. Every check below runs in an approved non-production environment unless a separately authorized production experiment exists.

## 1. Soak & Memory-Leak Validation

Short 5-minute load bursts miss connection leaks, unbounded caches, goroutine/thread growth, and GC fragmentation.

- **When required:** Stateful services, long-running workers, stream consumers, or changes introducing in-memory caches or native handles.
- **Method:** Run sustained realistic traffic (typically 40–60% of peak RPS) for **2–6 hours** (or >= 3× the longest cache TTL / batch cycle).
- **What to record:** Heap/RSS slope after warm-up (must plateau, not trend linearly upward), open FD/DB-connection counts, GC pause p99, and p95 latency at `t=15m` vs `t=end`.
- **Pass rule:** Flat memory and handle trajectory after warm-up; zero OOM restarts.

## 2. Database `EXPLAIN` Plans at Production Scale

A query returning in 4ms on 12k staging rows can trigger a full sequential scan on 40M production rows.

- **When required:** Any new query, modified `WHERE`/`JOIN`/`ORDER BY`, schema migration, or cardinality change when staging volume is < 10% of production (check `03c-test-data.md`).
- **Method:**
  1. Run `EXPLAIN (ANALYZE, BUFFERS)` (PostgreSQL) or engine equivalent on staging **and** check planner estimates against production table statistics (row counts, histograms, index selectivity) via an approved read-only replica or DBA-run `EXPLAIN` (no `ANALYZE` on live primary if write/lock risky).
  2. Flag sequential scans on multi-million-row tables, external disk sorts (`Sort Method: external merge`), or row-estimate errors > 10×.
  3. Confirm composite index column order matches equality-then-range predicates.
- **Record:** Query identifier, engine version, row count tested vs prod row count, plan summary, and `[inferred]` tag whenever staging scale is below production.

## 3. Disaster Recovery & Backup-Restore Rehearsal

"Backups are enabled" is not validation of RPO or RTO.

- **When required:** Stateful changes altering backup scope (new database, bucket, encryption key, replication slot) or whenever `03b-nfrs.md` lists an explicit RPO/RTO requirement.
- **Method:**
  1. Restore the latest snapshot or point-in-time backup into an isolated clean environment.
  2. Time the full restore + application boot + smoke query (measured **RTO**).
  3. Verify the newest committed test marker present in the restored store against backup timestamp (measured **RPO**).
  4. Verify decryption works with documented KMS/vault roles without ad-hoc manual credentials.
- **Record:** Restore duration, data lag, schema/integrity verification output, and date. If blocked on environment access, record an `[unverified]` gap for `release-readiness`.

## 4. Observability Alert Firing Verification

An alert rule defined in Terraform or Prometheus YAML that has never fired often has a wrong label, metric name, or routing key.

- **When required:** Every new or modified `Observability` NFR in `03b-nfrs.md` and every silent-failure detector.
- **Method:**
  1. Trigger the actual failure condition in staging (e.g., inject invalid currency, stop dependency stub, or cross error threshold).
  2. Measure **time-to-alert** from fault start to notification arrival in the real target channel (`#payments-oncall` or staging-routed receiver).
  3. Confirm the alert payload includes actionable fields (service, environment, metric value, runbook link) and auto-resolves when the fault clears.
- **Record:** Metric name, threshold, measured detection latency (e.g., `90s` vs `< 5 min` target), and notification proof.

## 5. Dual-State Feature-Flag Validation

A gated release ships **two** production behaviors: flag OFF (pre-enablement / instant rollback state) and flag ON (target behavior).

- **When required:** Any NFR-bearing change shipped behind a runtime feature flag.
- **Method:**
  1. Execute latency, failure-boundary, and log/audit checks with the flag **OFF** (confirm zero regression and no unintended overhead).
  2. Toggle the flag **ON** dynamically (without redeploy if supported) and verify transition latency, cache consistency, and target NFRs.
  3. Toggle the flag back **OFF** mid-traffic and confirm clean fallback with no stuck state or orphaned records.
- **Record:** Both flag states, toggle propagation time, and rollback behavior.
