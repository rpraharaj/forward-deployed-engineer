---
name: customization-boundary
description: "Decide where a customer-specific feature belongs across shared product behavior, configuration, supported extension points and isolated custom code. Use when a tenant requests a fork or special behavior."
---

# Customization boundary

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use for a shared product's variation policy. A vendor platform capability review belongs to `cots-configuration` in fde-platform. A proposal to fix a recurring product gap belongs to `field-to-product`.

## Prerequisites

Identify the request, invariant product guarantees, current extension contract, permitted configuration, tenant boundaries, release cadence and maintenance authority. Verify claims against current docs or implementation where available.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Split the request.** Classify each behavior separately. Identify who else needs it, who can turn it on and what must remain true for every tenant. Flag contradictory guarantees for the product owner.

2. **Check existing mechanisms first.** Demonstrate a configuration path when available. Evaluate a supported hook for behavior requiring code. Consider changing core when the invariant is genuinely shared. Document when a local adapter or declining the request is preferable.

3. **Compare lifecycle cost.** For each viable option consider backward compatibility, tenant isolation, support burden, upgrade frequency and exit cost. Reserve a fork for an explicit ownership and lifecycle decision with funded maintenance and an exit path.

4. **Make the boundary observable.** Define tests for the requesting tenant, a default tenant, unsupported settings, extension failure and upgrade. Specify who may change the configuration, what evidence records it and how to remove the customization.

5. **Record the recommendation.** Separate a proposed exception from an approved change. Escalate any request that would weaken a mandatory guarantee. Leave implementation to the authorized delivery path.

**Stop** when each requested behavior has a justified placement or a documented blocker with an owner, test and exit path.

## Worked example

Synthetic case — One site wants translated emails and a custom escalation order. Use an existing locale setting for text, a supported routing extension for ordering, and preserve the required recipient list in core.

## Output template

Write `<workspace>/product/boundary-<name>.md`.

```markdown
# Customization boundary — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Request and invariants:** <affected populations, current guarantees, evidence>
| Behavior | Options and trade-offs | Recommended placement | Authority and support owner |
|---|---|---|---|
| | | | |

**Isolation and upgrade checks:** <default, custom, failure and compatibility outcomes>
**Exit plan:** <disable, remove, migrate or revisit, trigger and owner>
```

## Common traps

A single vocal customer does not establish a universal need. A feature flag alone cannot define who supports a divergent implementation.
