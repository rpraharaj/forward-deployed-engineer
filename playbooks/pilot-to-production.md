# Customer pilot to production expansion

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **engagement**

A customer agrees to a 30- to 90-day pilot to validate value before funding production hardening and wider rollout.

## Human preparation

Align the sponsor, operational champion and engineering owner on the pilot cohort, data boundaries and who decides graduation. Avoid starting a pilot without a written exit date and fallback owner.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`pilot-design-and-graduation`** — Define the bounded cohort, explicit exclusions, customer commitments, quantitative and qualitative graduation gates, support SLA and pause/abort triggers.

2. **`outcome-measurement`** — Capture the pre-pilot baseline and comparable readouts without inflating waiting time into cash savings. Pair with `adoption-plan` to diagnose real usage barriers.

3. **`prototype-to-production`** — Audit every pilot shortcut across the eight production planes, decide harden vs rewrite per component, and hand scoped work to `delivery-plan` only if graduation passes.

## Review together

Review pilot readouts, adoption barriers and the hardening backlog with the sponsor and engineering owner. Require explicit Go, Expand, Pivot or Retire disposition against the pre-agreed gates.

## Decide and continue

Do not extend an unmeasured pilot indefinitely or promote prototype code directly into production. If approved, continue to [delivery checkpoints](README.md#delivery-checkpoints).

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
