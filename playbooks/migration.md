# Migration and modernization

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **integration**

A service must move stores within a short change window.

## Human preparation

Agree maximum downtime and acceptable loss, identify the source of truth during transition and obtain the rollback decision owner.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`data-archaeology`** — Identify hidden readers, changing keys, deletions and update rate. Compare sample key multiplicities and totals on approved snapshots.

2. **`cutover-plan`** — After design and rehearsal planning, specify freeze, last delta, reconciliation, irreversible step, timed abort conditions and rollback owner.

3. **`post-deploy-watch`** — Prepare watch criteria before cutover. Record observations only after authorized execution. Separate late writes from expected lag.

## Review together

Review the rehearsal duration and reconciliation against the allowed window. Retain evidence for restoring writes to the prior system.

## Decide and continue

Stop if the measured final delta exceeds the window or restore is unproven. Require stable observations and owner sign-off before decommission-plan.

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
