# Existing application enhancement

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **core**

Support asks for multi-currency refunds. Operations exports a settlement file.

## Human preparation

Obtain a redacted example and identify the receiver's owner. Agree whether the assignment ends at assessment.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`repo-recon`** — Use the charter to locate the refund entry, state, downstream consumer and tests. Record what you ran.

2. **`requirements-to-spec`** — Draft supported currency behavior, partial and failure cases. Mark conversion and settlement policy pending until confirmed.

3. **`feasibility-probe`** — Trace each criterion to the map. Reproduce the smallest counterexample locally when permitted. Assess dependencies with blast-radius before estimating.

## Review together

Review 02-system-map.md, 03-requirements.md, 04-feasibility.md and the impact report. Ask the receiving team whether the contract can change.

## Decide and continue

Hold estimates that depend on missing policy. Use stakeholder-brief to request one decision. After confirmation follow the [delivery checkpoints](README.md#delivery-checkpoints). [Try billing](../examples/billing-refunds/README.md).

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
