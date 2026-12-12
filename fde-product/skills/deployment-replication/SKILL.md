---
name: deployment-replication
description: "Adapt a proven deployment for another site, customer or business unit. Compare source and target constraints, validate portability and design a target-specific rollout with fresh acceptance evidence."
---

# Deployment replication

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use when there is a working source installation and a new destination. Replacing the existing system belongs to `cutover-plan` in fde-migration. Packaging common code for future consumers belongs to `reusable-pattern-extraction`.

## Prerequisites

Obtain permitted source deployment evidence, target process, environment, operators, constraints and acceptance authority. Keep customer material in its own approved location. No permission or sign-off transfers implicitly.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Freeze the reference.** Identify the exact version, dependencies, configuration categories, measured population, successful operating conditions and known exceptions. Distinguish reusable behavior from source-specific settings and data.

2. **Build a difference register.** Compare data definitions, volumes, integrations, locale and time, review authority, support coverage, environment, retention and recovery. For each target assumption record evidence, a test and an accountable local owner.

3. **Plan portability tests.** Use clean configuration, synthetic cases and permitted shared assets. Exercise equivalent examples plus at least one target-only edge, dependency mismatch and failed handoff. Record what cannot be compared.

4. **Design the local pilot.** Choose a bounded group, local success criteria, fallback, operator, halt threshold and review point. Keep source and destination effects separate. Confirm that support and recovery actually cover the proposed hours.

5. **Request a target decision.** Describe reuse, adaptations and unresolved prerequisites individually. A successful reference deployment is evidence for planning. Only a target decision owner can accept remaining local risk.

**Stop** with a target-specific proceed, adapt or hold recommendation and a named test for every material unknown. Do not provision or deploy under planning authority.

## Worked example

Synthetic case — An office with continuous support can hand off exceptions immediately. A new site closes at night. Replay a late order, verify the approved hold path and test the morning queue before widening access.

## Output template

Write `<workspace>/product/replication-<target>.md`.

```markdown
# Deployment replication — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Reference and destination:** <permitted version, population, scope, authority>
| Dimension | Source evidence | Target evidence or gap | Adaptation and test | Local owner |
|---|---|---|---|---|
| | | | | |

**Pilot and recovery:** <population, stop signals, fallback, monitoring and hours>
**Decision:** <reuse, adapt or hold, remaining approvals and review date>
```

## Common traps

Copying source configuration can carry tenant-specific endpoints or assumptions. Matching average throughput can obscure a different daily peak.
