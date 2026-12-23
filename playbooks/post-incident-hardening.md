# Post-incident review and systemic hardening

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **integration**

A customer-facing Sev1 or Sev2 outage has been mitigated. The sponsor expects a Reason for Outage and proof the failure mode will not recur silently.

## Human preparation

Collect the incident record, alert timestamps, deploy history and impact counts. Confirm who approves any external customer RFO before sharing outside the engineering team.

## Agent requests

Verify the existing incident note and charter first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep external communications in draft.

1. **`post-incident-review`** — Reconstruct the verified UTC timeline, quantify customer impact, separate detection/mitigation/prevention factors and draft both the internal blameless postmortem and a redacted customer RFO.

2. **`observability-gap`** — Identify why detection or isolation was slow and ship targeted telemetry, absence checks or SLO burn-rate alerts without introducing high-cardinality metric labels.

3. **`safe-change`** — Implement the highest-leverage preventive fix with characterization coverage and a verified rollback path, referencing the postmortem CAPA ID.

## Review together

Review the timeline, customer RFO draft and owned CAPA list with the incident owner and delivery lead. Confirm every corrective action has an owner role, due date and verification check.

## Decide and continue

Send the customer RFO only after explicit owner authorization. Close the postmortem only when preventive telemetry and high-priority CAPAs are verified in [STATUS.md](../templates/engagement-status.md).
