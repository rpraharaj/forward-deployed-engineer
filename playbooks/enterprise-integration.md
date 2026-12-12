# Enterprise integration

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **integration**

A warehouse receives duplicate orders when the sender retries after a timeout.

## Human preparation

Get both owners, sample messages and the approved sandbox boundary. Confirm what acknowledgment means and who reconciles mismatches.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`contract-design`** — After mapping both sides and checking feasibility, specify keys, retry semantics, error responses, version compatibility and ownership.

2. **`integration-adapter`** — With change approval, build one bounded adapter against local fakes. Include a replay after an accepted write whose response was lost.

3. **`verification-plan`** — Reconcile by business key across both sides. Exercise malformed messages, stale events and conflicting repeats. Identify untested receiver behavior.

## Review together

Review the contract, adapter change record and verification evidence with operations. Require a recovery owner and a way to identify partial completion.

## Decide and continue

Hold release if duplicates or loss cannot be detected and corrected. Continue to [delivery checkpoints](README.md#delivery-checkpoints). [Try order replay](../examples/enterprise-integration/README.md).

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
