# Choose an engagement workflow

[Setup tracks](../docs/agent-setup.md) · [First call](../templates/customer-kickoff.md) · [Find a single skill](../docs/skill-selector.md)

| Start here | Track | Typical opening |
|---|---|---|
| [New customer engagement](new-engagement.md) | engagement | The sponsor wants to reduce manual order corrections. You have interviews and a diagram, with no code access. |
| [Existing application enhancement](application-enhancement.md) | core | Support asks for multi-currency refunds. Operations exports a settlement file. |
| [AI support workflow](ai-solution-delivery.md) | ai | Support requests automated replies. Wrong return deadlines create escalations. |
| [Enterprise integration](enterprise-integration.md) | integration | A warehouse receives duplicate orders when the sender retries after a timeout. |
| [Data and analytics](data-and-analytics.md) | integration | Finance and operations report different monthly active account counts. |
| [Rapid prototype and demo](rapid-prototype.md) | engagement | The customer wants a demo of duplicate invoice detection before investing in integration. |
| [Production rescue](production-rescue.md) | integration | Users report delayed order confirmations during a release. |
| [Migration and modernization](migration.md) | integration | A service must move stores within a short change window. |
| [Adoption and business outcomes](adoption.md) | core | A deployed tool passes technical checks while operators continue using a spreadsheet. |
| [Customer VPC and air-gapped deployment](vpc-deployment.md) | integration | A product or AI service must deploy inside a customer VPC with private egress, SSO and InfoSec review. |
| [Customer pilot to production expansion](pilot-to-production.md) | engagement | A customer agrees to a bounded 30- to 90-day pilot with clear exit criteria before funding production hardening. |
| [Post-incident review and hardening](post-incident-hardening.md) | integration | A customer-facing outage is mitigated and needs a blameless postmortem, redacted RFO and owned preventive fixes. |
| [Engagement closure](engagement-closure.md) | core | Delivery is ending and another engineer will own the service. |

## How to work through a playbook

Open the actual project and read team instructions. Except during an active incident, use `fde-orient` to confirm the charter, permitted actions and workspace. Bring the specific owner question to each review. A playbook highlights important decisions. Read the selected skill's prerequisites and add required inputs before proceeding. Skip unrelated work. Stop at the contracted deliverable.

## Delivery checkpoints

| Decision | Agent evidence | Human review |
|---|---|---|
| Investigate | Charter, access register and actual workflow | Sponsor confirms the problem and boundaries |
| Agree scope | Map, testable requirements, feasibility and impact | Owners confirm exceptions and constraints |
| Plan | Design, non-functional targets, dependencies, range and fallback | Engineering lead accepts approach and uncertainty |
| Change | Approved scope, baseline, uncovered behavior tests, change record | Authorized maintainer confirms permissible edits |
| Release | Candidate-specific verification, runbook, recovery drill, change controls and readiness | Release authority decides. Missing evidence stays visible |
| Continue | Dated observations, adoption measures, support and handover | Receiving team demonstrates operation and accepts residual work |

Use [the detailed sequences](../USAGE.md#workflows-by-engagement-type) for other cases. Record decisions in a [decision log](../templates/decision-log.md) and link the latest status to source evidence.
