# Data and analytics

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **integration**

Finance and operations report different monthly active account counts.

## Human preparation

Ask both teams for the same period, cutoff and approved aggregate counts. Identify who decides whether a merged account counts once or twice.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`semantic-modeling`** — Define grain, identifiers, time zones, effective dates and exclusions. Walk a merged-account example through both definitions.

2. **`data-archaeology`** — Trace the chosen measure back through joins and filters. Show the first divergence using permitted aggregates only.

3. **`data-readiness`** — Measure missing keys, delayed records and coverage by relevant group. Record exclusions and the limits of the sample.

## Review together

Review the semantic definition, discrepancy breakdown and fitness decision. Reconcile both totals with each owner before changing a pipeline.

## Decide and continue

If the definition is disputed, schedule an owner decision. With approval use data-pipeline-work for a bounded correction, reconcile a closed period and retain a rollback path.

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
