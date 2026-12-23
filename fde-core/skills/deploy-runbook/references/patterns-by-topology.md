# Deployment & rollback patterns by topology

Load only the sections matching the target environment detected from `01-environment.md` and `../_shared/stack-detection.md`. Fold exact commands into `<workspace>/runbooks/deploy-<service-or-change>.md`.

---

## 1. IaC / Terraform (`tfplan` & non-reversible destroys)

- **Pin the exact plan artifact:** Generate a saved binary plan (`terraform plan -out=release.tfplan`) tied to the exact commit SHA and reviewed in CI/CAB. Apply **only** that saved file (`terraform apply release.tfplan`) — never run bare `terraform apply` against live drift.
- **Inspect force-replacements (`-/+`) before crossing:** Treat any `-/+` (destroy-and-recreate) or `-` (destroy) on stateful resources (RDS, S3, KMS keys, IAM roles, VPC peering, DNS zones) as a **one-way door**. Require `lifecycle { prevent_destroy = true }` and a verified snapshot/backup before approval.
- **Rollback is forward-fix, never `terraform destroy`:** To roll back an IaC release, revert the git commit, generate a fresh `rollback.tfplan`, inspect diff for unintended state destruction, and apply.
- **State-lock recovery (`If rollback fails`):** If an interrupted run leaves the remote state lock stuck, first confirm zero CI/CLI processes are actively running `terraform apply` (check CI runners and lock metadata `Who`/`Created`). Only then run `terraform force-unlock <LOCK_ID>`, followed by `terraform plan` to audit partial drift before touching state.

---

## 2. GitOps (ArgoCD / Flux) — `git revert` discipline

- **Never mutate the live cluster imperatively:** `kubectl edit` or `kubectl set image` creates silent drift that the GitOps controller immediately overwrites (or leaves out-of-sync when auto-sync is disabled).
- **Pin immutable digests in the config repo:** Commit the full image digest (`@sha256:...`) and chart version into the environment overlay.
- **Clean rollback = `git revert`:** Roll back by reverting the promotion commit in the GitOps repository and waiting for controller reconciliation (`argocd app wait <app> --sync --health --timeout 300` or `flux reconcile kustomization <kustomization> --with-source`).
- **Auto-sync pause guardrail:** If an emergency requires pausing auto-sync (`argocd app set <app> --sync-policy none`), log it in the execution table with an explicit **re-enable step** before closing the change ticket so drift does not persist for months.
- **Sync Waves / PreSync hooks:** Verify DB migration `PreSync` jobs have explicit `backoffLimit` and `activeDeadlineSeconds` so a failing migration halts rollout before app pods replace healthy replicas.

---

## 3. Kubernetes & Helm (`@sha256` digests & CRDs)

- **Immutable digests only:** Reference `registry/app:v2.4.0@sha256:<digest>` so rollbacks cannot pull a retagged image.
- **Check `PodDisruptionBudget` (PDB) and rollout stalls:** Verify `kubectl rollout status` timeout and confirm `maxUnavailable` / PDB does not deadlock pod eviction during deploy or rollback.
- **`helm upgrade --atomic` trap:** `--atomic` auto-rolls back on timeout, which can conflict with external DB migrations or leave half-applied hooks. Prefer explicit `--wait --timeout` + documented `helm rollback <release> <prev-rev>` so the operator controls migration state.
- **CRD upgrade & rollback trap:** Helm does **not** upgrade or roll back CustomResourceDefinitions in `crds/` automatically. Apply additive CRD schema versions in a separate prior step. **Never `kubectl delete crd` during rollback** — deleting a CRD cascades and wipes every Custom Resource instance across the cluster.

---

## 4. Database migration lock-table recovery

- **Expand-and-contract default:** Deploy additive backward-compatible DDL first (nullable columns, `CREATE INDEX CONCURRENTLY`), deploy code writing both shapes if needed, and defer drops/renames to a later release after rollback window closes.
- **Mandatory lock and statement timeouts:** Wrap every production DDL session with a short `lock_timeout` (e.g., `2s–5s` in PostgreSQL: `SET lock_timeout = '3s'; SET statement_timeout = '30s';`). A migration waiting on an `ACCESS EXCLUSIVE` lock queues every subsequent `SELECT`/`UPDATE` behind it and causes a site-wide outage; failing fast lets you retry cleanly.
- **Dirty lock-table recovery (`If rollback fails`):** If a migration crashes mid-run and leaves a lock row (`flyway_schema_history` failed state, Liquibase `DATABASECHANGELOGLOCK.LOCKED = true`, or Alembic version mismatch):
  1. **Verify no migration process is still running** (query `pg_stat_activity` / `SHOW PROCESSLIST` and CI runner status).
  2. **Inspect actual schema state** (`\d+ <table>`) to confirm whether the DDL partially applied (note: MySQL DDL auto-commits; PostgreSQL transactional DDL rolls back unless `CONCURRENTLY`).
  3. **Clear lock / repair only after confirming zero active PIDs** (`flyway repair`, Liquibase `releaseLocks`, or DBA-approved lock row update) and record exact SQL executed in the runbook execution log.

---

## 5. Dual-key secret & credential rotation (zero-downtime)

Never rotate an API key, signing secret, JWT key, or DB password in a single cutover step — in-flight tokens and rolling pods will fail immediately. Use the four-phase dual-key sequence:

1. **Generate & stage Key B:** Provision Key B in the vault/secret manager while Key A remains active.
2. **Deploy dual-accept readers/verifiers:** Update services to accept **both** Key A and Key B (e.g., JWKS key set with `kid`, or primary + secondary HMAC secret). Verify rollout across 100% of replicas.
3. **Flip issuers/writers to Key B & observe:** Switch credential issuers/clients to Key B. Watch auth error metrics and confirm Key A usage drops to zero over at least one full token/cache TTL plus rollback dwell window.
4. **Revoke Key A (one-way door):** Disable/revoke Key A only after zero Key A traffic is `[confirmed]` in telemetry; keep Key B rollback instructions pointing to re-enabling Key A only while it remains in soft-delete/grace period.
