# Customer VPC and air-gapped deployment

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **integration**

A product or AI service must deploy inside a customer VPC with private egress, corporate SSO and InfoSec sign-off.

## Human preparation

Confirm the target cloud account, network owner, InfoSec/ARB contact and identity administrator. Agree on permitted documentation storage and whether artifacts use a non-dot OKF bundle path.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`customer-environment-audit`** — Map VPC ingress/egress proxies, air-gapped registries, compute/GPU quotas, KMS boundaries, DNS/mTLS chains and firewall change lead times before writing deployment code.

2. **`security-architecture-review`** — Produce the pre-build trust-boundary diagram, sub-processor/data-retention disclosures and STRIDE/OWASP threat-to-control pack required for InfoSec and ARB approval.

3. **`auth-and-identity-integration`** — Specify SAML/OIDC claims, SCIM provisioning and offboarding lag, break-glass access and multi-persona authorization tests before exposing user endpoints.

## Review together

Review `02c-environment-topology.md`, `03d-security-architecture.md` and the identity ADR with InfoSec and platform owners. Confirm long-lead firewall, registry mirror and IdP requests are in `00b-access.md`.

## Decide and continue

Do not schedule a go-live date until firewall allowlists, image mirroring and ARB conditions have named owners and dates. Continue to `deploy-runbook` and [delivery checkpoints](README.md#delivery-checkpoints).

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
